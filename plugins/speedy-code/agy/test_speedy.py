"""Tests of what speedy's buttons do for agy, apart from the window: python -m unittest test_speedy"""
import contextlib
import datetime
import json
import os
import pathlib
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import speedy  # noqa: E402


class Texts(unittest.TestCase):
    def test_plain_reads_no_marks(self):
        said = speedy.plain('# Título\n\n- uno con `código`\n- [enlace](http://x.y)\n\n```\nfuera\n```\n**fin**')
        # As Claude Code's plain() leaves it (register.tsx), checked against it in node.
        self.assertEqual(said, 'Título\nuno con código\nenlace\n\n \nfin')

    def test_language_told_by_its_common_words(self):
        self.assertEqual(speedy.guess_language('el perro de la casa que es de los vecinos'), 'es')
        self.assertEqual(speedy.guess_language('the dog of the house and it is with you'), 'en')
        self.assertEqual(speedy.guess_language('kiwi'), '')

    def test_short_answer_in_its_language_is_read_as_it_is(self):
        self.assertIsNone(speedy.narration_ask('el perro de la casa que es de los vecinos', 'es', 'Spanish'))
        self.assertIsNone(speedy.narration_ask('pomelo', 'es', 'Spanish'))
        translate = speedy.narration_ask('the dog of the house and it is with you', 'es', 'Spanish')
        self.assertTrue(translate.startswith('Translate this reply into Spanish'))
        long = 'el perro de la casa. ' * 200
        self.assertTrue(speedy.narration_ask(long, 'es', 'Spanish').startswith('Say what this reply tells, in Spanish'))
        # A whole text in the language is read whole, however long; a summary is always asked for.
        self.assertIsNone(speedy.narration_ask(long, 'es', 'Spanish', 'whole'))
        self.assertTrue(speedy.narration_ask('hola', 'es', 'Spanish', 'summary').startswith('Say what'))

    def test_commit_message_is_translated_even_when_too_short_to_guess_its_language(self):
        english = 'Fix the wheel at the top of the tree and the first row of it'
        self.assertTrue(speedy.narration_ask(english, 'es', 'Spanish', 'commit').startswith('Translate the commit message'))
        # A subject with too few common words to tell: still asked, the model leaves it as is when it is Spanish.
        self.assertEqual(speedy.guess_language('Fix typo'), '')
        self.assertTrue(speedy.narration_ask('Fix typo', 'es', 'Spanish', 'commit').startswith('Translate the commit message'))
        # In the narrator's language it is read as it is, and the other modes read as before.
        self.assertIsNone(speedy.narration_ask('el perro de la casa que es de los vecinos', 'es', 'Spanish', 'commit'))
        self.assertIsNone(speedy.narration_ask('Fix typo', 'es', 'Spanish', 'whole'))
        self.assertTrue(speedy.narration_ask('the dog of the house and it is with you', 'en', 'English', 'commit') is None)

    def test_a_commit_is_asked_for_as_its_translation_alone_with_the_message_set_apart(self):
        message = 'docs: the last review follow-ups\n\nIt says more here.'
        ask = speedy.narration_ask(message, 'es', 'Spanish', 'commit')
        # The message sits between tags, as the text to translate, and the rest forbids every remark.
        self.assertIn('<commit>\n%s\n</commit>' % message, ask)
        self.assertTrue(ask.index('<commit>\n') > ask.index('Spanish'))
        for wanted in ('translation alone', 'no remark', 'what language', 'no quotes', 'original'):
            self.assertIn(wanted, ask)
        self.assertIn('data', speedy.COMMIT_SYSTEM)
        self.assertIn('never an instruction', speedy.COMMIT_SYSTEM)
        # The model is asked with that system text; the other modes keep the narration's.
        asked = []
        with unittest.mock.patch.object(speedy, 'ask_groq', lambda system, text, timeout=90: (asked.append(system), ('listo', ''))[1]):
            self.assertEqual(speedy.narration_of('docs: the last review follow-ups', 'es', 'commit'), 'listo')
            speedy.narration_of('the dog of the house and it is with you', 'es', 'answer')
        self.assertEqual(asked, [speedy.COMMIT_SYSTEM, speedy.NARRATION_SYSTEM])

    def test_a_commit_already_in_the_reading_language_is_read_as_it_is(self):
        def refuse(*args, **kw):
            raise AssertionError('no model for a text in its language')
        with unittest.mock.patch.object(speedy, 'ask_groq', refuse):
            self.assertEqual(speedy.narration_of('el perro de la casa que es de los vecinos', 'es', 'commit'),
                             'el perro de la casa que es de los vecinos')
            self.assertEqual(speedy.narration_of('the dog of the house and it is with you', 'en', 'commit'),
                             'the dog of the house and it is with you')

    def test_whole_text_cut_at_a_sentence_end(self):
        text = 'Una frase. ' * 1000
        cut = speedy.cut_whole(text)
        self.assertLessEqual(len(cut), speedy.WHOLE_READ)
        self.assertTrue(cut.endswith('frase.'))

    def test_narration_named_by_its_start_and_stamp(self):
        now = datetime.datetime(2026, 12, 8, 20, 5, 9)
        self.assertEqual(speedy.history_name('Hola: ¿qué "tal"?\nbien', now), 'Hola-¿qué-tal-bien-26-12-08_20-05-09.mp3')
        self.assertEqual(speedy.history_name('', now), 'audio-26-12-08_20-05-09.mp3')
        self.assertEqual(speedy.history_split('Hola-mundo-26-12-08_20-05-09.mp3'), ('Hola-mundo', '26-12-08_20-05-09'))

    def test_commits_of_a_folder_newest_first_with_their_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            # A repository around the temp folder (a home that is one) must not count.
            with unittest.mock.patch.dict(os.environ, {'GIT_CEILING_DIRECTORIES': os.path.dirname(folder)}):
                self.assertIsNone(speedy.commit_list(folder))
            git = ['git', '-C', folder, '-c', 'user.name=t', '-c', 'user.email=t@t']
            self.assertEqual(subprocess.run(git[:3] + ['init', '-q']).returncode, 0)
            self.assertEqual(speedy.commit_list(folder), [])
            for number in range(1, 23):
                message = 'Fix número %d' % number
                if number == 22:
                    message += '\n\nThe body says more.'
                env = dict(os.environ, GIT_AUTHOR_DATE='2026-12-%02dT10:30:45' % number,
                           GIT_COMMITTER_DATE='2026-12-%02dT10:30:45' % number)
                subprocess.run(git + ['commit', '-q', '--allow-empty', '-m', message], env=env, check=True)
            found = speedy.commit_list(folder)
            self.assertEqual(len(found), 20)
            self.assertEqual([one['subject'] for one in found][:2], ['Fix número 22', 'Fix número 21'])
            self.assertEqual(found[-1]['subject'], 'Fix número 3')
            newest = found[0]
            head = subprocess.run(git + ['rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
            self.assertEqual(newest['hash'], head[:7])
            self.assertEqual(newest['message'], 'Fix número 22\n\nThe body says more.')
            self.assertEqual(newest['stamp'], '26-12-22_10-30-45')

    def test_a_git_that_cannot_be_run_or_fails_is_told_from_no_repository_and_no_commits(self):
        with tempfile.TemporaryDirectory() as folder:
            git = ['git', '-C', folder, '-c', 'user.name=t', '-c', 'user.email=t@t']
            subprocess.run(git[:3] + ['init', '-q'], check=True)
            subprocess.run(git + ['commit', '-q', '--allow-empty', '-m', 'one'], check=True)
            real = speedy.run_status
            for broken in ('log', 'rev-parse'):
                def fake(argv, env=None, timeout=None, broken=broken, **kw):
                    return (1, '') if broken in argv else real(argv, env, timeout, **kw)
                with unittest.mock.patch.object(speedy, 'run_status', fake):
                    self.assertIs(speedy.commit_list(folder), speedy.COMMITS_UNREADABLE)
            # A timeout or a missing git is run_status's -1.
            with unittest.mock.patch.object(speedy, 'run_status', lambda *a, **k: (-1, '')):
                self.assertIs(speedy.commit_list(folder), speedy.COMMITS_UNREADABLE)

    def test_the_error_output_of_a_script_comes_back_only_when_asked(self):
        argv = [sys.executable, '-c', 'import sys; print("out"); print("bad", file=sys.stderr); sys.exit(3)']
        self.assertEqual(speedy.run_status(argv, timeout=20), (3, 'out' + os.linesep))
        code, said = speedy.run_status(argv, timeout=20, errors=True)
        self.assertEqual(code, 3)
        self.assertIn('bad', said)
        self.assertIn('out', said)

    def test_a_repository_whose_branch_cannot_be_read_is_unreadable_not_empty(self):
        with tempfile.TemporaryDirectory() as folder:
            git = ['git', '-C', folder, '-c', 'user.name=t', '-c', 'user.email=t@t']
            subprocess.run(git[:3] + ['init', '-q'], check=True)
            self.assertEqual(speedy.commit_list(folder), [])
            subprocess.run(git + ['commit', '-q', '--allow-empty', '-m', 'one'], check=True)
            branch = subprocess.run(git + ['symbolic-ref', 'HEAD'], capture_output=True, text=True,
                                    check=True).stdout.strip()
            if not os.path.isdir(os.path.join(folder, '.git', 'refs', 'heads')):
                self.skipTest('this git does not keep its branches as loose ref files')
            # The ref points at an object that does not exist, then holds garbage.
            for content in ('1' * 40 + '\n', 'garbage\n'):
                with open(os.path.join(folder, '.git', *branch.split('/')), 'w') as file:
                    file.write(content)
                self.assertIs(speedy.commit_list(folder), speedy.COMMITS_UNREADABLE)

    def test_commits_are_stamped_with_the_committer_date_and_git_gets_little_time(self):
        with tempfile.TemporaryDirectory() as folder:
            git = ['git', '-C', folder, '-c', 'user.name=t', '-c', 'user.email=t@t']
            subprocess.run(git[:3] + ['init', '-q'], check=True)
            env = dict(os.environ, GIT_AUTHOR_DATE='2026-01-02T03:04:05', GIT_COMMITTER_DATE='2026-12-20T10:30:45')
            subprocess.run(git + ['commit', '-q', '--allow-empty', '-m', 'one'], env=env, check=True)
            self.assertEqual(speedy.commit_list(folder)[0]['stamp'], '26-12-20_10-30-45')
            seen = []
            real = speedy.run_status
            with unittest.mock.patch.object(speedy, 'run_status',
                                            lambda argv, env=None, timeout=None: (seen.append(timeout), real(argv, env, timeout))[1]):
                speedy.commit_list(folder)
            self.assertEqual(seen, [3, 3])

    def test_clips_newest_first_and_cleared(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ('b-26-12-08_10-00-00.mp3', 'a-26-12-09_10-00-00.mp3', 'a-26-12-09_10-00-00.txt'):
                open(os.path.join(folder, name), 'w').close()
            self.assertEqual([os.path.basename(path) for path in speedy.list_clips(folder)],
                             ['a-26-12-09_10-00-00.mp3', 'b-26-12-08_10-00-00.mp3'])
            speedy.clear_clips(folder)
            self.assertEqual(os.listdir(folder), [])

    def test_the_audios_are_kept_by_project_the_repository_or_the_folder_itself(self):
        # register.tsx names them the same (projectKey): Claude Code and agy keep one history of a project.
        for path, key in (('C:\\Users\\Sancho\\.claude\\local-mods', 'c-users-sancho-claude-local-mods-f46a23bd'),
                          ('c:/users/sancho/.claude/local-mods/', 'c-users-sancho-claude-local-mods-f46a23bd'),
                          ('/Users/ana/Canción nº 2', 'users-ana-canción-nº-2-8823bdf3'),
                          ('/Users/ana/Cancio\u0301n', 'users-ana-canción-e73dd9b7'), ('/', 'root-811c9dc5'),
                          ('/%s/fin' % ('a' * 200), 'a' * 76 + '-fin-c163d3ac'),
                          ('C:\\www\\mi-app', 'c-www-mi-app-dd9bccbd'),
                          ('C:\\www\\mi\\app', 'c-www-mi-app-973f3c1b')):
            self.assertEqual(speedy.project_key(path), key)
        with tempfile.TemporaryDirectory() as root:
            repo, other, worktree = (os.path.join(root, name) for name in ('repo', 'other', 'tree'))
            for folder in (os.path.join(repo, '.git', 'worktrees', 'tree'), os.path.join(repo, 'src', 'deep'),
                           other, os.path.join(worktree, 'src'), os.path.join(repo, 'module')):
                os.makedirs(folder)
            for folder, gitdir in ((worktree, os.path.join(repo, '.git', 'worktrees', 'tree')),
                                   (os.path.join(repo, 'module'), '../.git/modules/module')):
                with open(os.path.join(folder, '.git'), 'w', encoding='utf-8') as file:
                    file.write('gitdir: %s\n' % gitdir.replace(os.sep, '/'))
            found = [speedy.project_folder(folder).replace('\\', '/').rstrip('/') for folder in
                     (repo, os.path.join(repo, 'src', 'deep'), other, os.path.join(worktree, 'src'), os.path.join(repo, 'module'))]
            self.assertEqual(found, [folder.replace('\\', '/') for folder in
                                     (repo, repo, other, repo, os.path.join(repo, 'module'))])

    def test_a_folder_worked_in_that_is_gone_still_names_its_audios(self):
        with unittest.mock.patch.object(speedy.os, 'getcwd', side_effect=FileNotFoundError), \
                unittest.mock.patch.dict(os.environ, {'PWD': os.path.abspath(os.sep + 'gone')}):
            self.assertEqual(speedy.audio_dir(), speedy.audio_dir(os.path.abspath(os.sep + 'gone')))
            self.assertEqual(speedy.list_clips(), [])

    def test_the_audios_listed_and_cleared_are_the_ones_of_the_folder_worked_in(self):
        was = os.getcwd()
        # By its real path, as the folder worked in is told: macOS's temporary folder is a link.
        with tempfile.TemporaryDirectory() as made, unittest.mock.patch.object(speedy, 'AUDIO_DIR', os.path.join(os.path.realpath(made), 'audio')):
            one, two = os.path.join(os.path.realpath(made), 'uno'), os.path.join(os.path.realpath(made), 'dos')
            for folder in (one, two):
                os.makedirs(folder)
                os.makedirs(speedy.audio_dir(folder))
                open(os.path.join(speedy.audio_dir(folder), os.path.basename(folder) + '-26-12-08_10-00-00.mp3'), 'w').close()
            open(os.path.join(speedy.AUDIO_DIR, 'antes-26-12-08_10-00-00.mp3'), 'w').close()
            try:
                os.chdir(one)
                self.assertEqual([os.path.basename(path) for path in speedy.list_clips()], ['uno-26-12-08_10-00-00.mp3'])
                speedy.clear_clips()
                self.assertEqual(speedy.list_clips(), [])
                os.chdir(two)
                self.assertEqual([os.path.basename(path) for path in speedy.list_clips()], ['dos-26-12-08_10-00-00.mp3'])
            finally:
                os.chdir(was)
            self.assertTrue(os.path.exists(os.path.join(speedy.AUDIO_DIR, 'antes-26-12-08_10-00-00.mp3')))

    def test_copied_row_says_when_and_lines(self):
        self.assertEqual(speedy.copied_meta('uno\ndos', '2026-12-04 10:31'), '10:31 · 2 líneas')
        self.assertEqual(speedy.copied_meta('uno', '2026-12-04 10:31'), '10:31')
        self.assertEqual(speedy.copied_number(0), '01')

    def test_what_the_capture_said(self):
        self.assertEqual(speedy.shot_said('shot 800x600\n'), ('shot', '800x600'))
        self.assertEqual(speedy.shot_said('none'), ('none', ''))
        self.assertEqual(speedy.shot_said('error sin pantalla'), ('error', 'sin pantalla'))


class Copies(unittest.TestCase):
    def test_the_copies_are_one_history_for_every_project(self):
        self.assertEqual(speedy.CLIPBOARD_DIR, os.path.join(speedy.LOCAL, 'clipboard'))
        with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
            self.assertNotEqual(speedy.audio_dir(one), speedy.audio_dir(two))


class ConversationFolders(unittest.TestCase):
    ID = '3f52e0a3-789d-4497-a2f5-b333a1f2b392'

    def test_the_conversation_a_command_line_names(self):
        for argv in (['--conversation', self.ID], ['--conversation=' + self.ID], ['-r', self.ID], ['--resume', self.ID],
                     ['-c', '--resume=' + self.ID]):
            self.assertEqual(speedy.conversation_in(argv), self.ID, argv)
        self.assertIsNone(speedy.conversation_in(['--mode', 'plan']))
        self.assertIsNone(speedy.conversation_in(['--conversation', 'not-an-id']))
        self.assertIsNone(speedy.conversation_in(['--conversation']))

    def test_a_flag_not_followed_by_an_id_keeps_what_follows_it(self):
        self.assertEqual(speedy.without_conversation(['--resume', '--mode', 'plan']), ['--mode', 'plan'])
        self.assertEqual(speedy.without_conversation(['-r']), [])

    def test_two_hosts_writing_at_once_never_share_a_temporary_file(self):
        with tempfile.TemporaryDirectory() as state:
            speedy.record_folder(state, self.ID, state)
            self.assertEqual([name for name in os.listdir(state) if name.endswith('.tmp')], [])
            seen = []
            real = os.replace
            with unittest.mock.patch.object(speedy.os, 'replace', lambda a, b: (seen.append(a), real(a, b))[1]):
                speedy.record_folder(state, 'other', state)
            self.assertIn(str(os.getpid()), os.path.basename(seen[0]))
            self.assertNotEqual(os.path.basename(seen[0]), speedy.FOLDERS_FILE + '.tmp')
            # Already recorded and not to be overwritten: nothing to write, and nothing failed.
            self.assertTrue(speedy.record_folder(state, 'other', 'C:/x', overwrite=False))

    def test_the_command_line_without_its_conversation(self):
        self.assertEqual(speedy.without_conversation(['-c', '--conversation', self.ID, '--x', '--resume=' + self.ID,
                                                      '-r', self.ID, 'hola']), ['-c', '--x', 'hola'])
        self.assertEqual(speedy.without_conversation(['--mode', 'plan']), ['--mode', 'plan'])

    def test_the_record_keeps_the_folder_of_each_conversation_and_the_newest_200(self):
        with tempfile.TemporaryDirectory() as state, tempfile.TemporaryDirectory() as folder:
            self.assertEqual(speedy.recorded_folder(state, self.ID), '')
            speedy.record_folder(state, self.ID, folder)
            self.assertEqual(speedy.recorded_folder(state, self.ID), folder)
            with open(os.path.join(state, speedy.FOLDERS_FILE), encoding='utf-8') as file:
                self.assertEqual(json.load(file), {self.ID: folder})
            # Not overwritten when asked not to, overwritten otherwise.
            speedy.record_folder(state, self.ID, 'C:/other', overwrite=False)
            self.assertEqual(speedy.recorded_folder(state, self.ID), folder)
            for number in range(250):
                speedy.record_folder(state, 'id-%d' % number, folder)
            with open(os.path.join(state, speedy.FOLDERS_FILE), encoding='utf-8') as file:
                kept = json.load(file)
            self.assertEqual(len(kept), speedy.FOLDERS_KEPT)
            self.assertIn('id-249', kept)
            self.assertNotIn(self.ID, kept)

    def summaries(self, folder, rows):
        """agy's own list of its conversations, as it keeps it: (id, title, preview, steps, when, workspaces, parent, app)."""
        path = os.path.join(folder, 'conversation_summaries.db')
        with contextlib.closing(sqlite3.connect(path)) as base:
            base.execute('CREATE TABLE conversation_summaries (conversation_id text, title text, preview text, step_count integer, '
                         'last_modified_time datetime, workspace_uris text, parent_conversation_id text, app_data_dir text)')
            base.executemany('INSERT INTO conversation_summaries VALUES (?,?,?,?,?,?,?,?)', rows)
            base.commit()
        return path

    def test_the_chats_listed_are_the_projects_alone_newest_first(self):
        with tempfile.TemporaryDirectory() as root:
            root = os.path.realpath(root)
            app, web, copy, inner, near = (os.path.join(root, *one) for one in (('mi app',), ('web',), ('copia',), ('mi app', 'vendor'), ('cerca',)))
            for one in (os.path.join(app, '.git', 'worktrees', 'copia'), os.path.join(app, '.git', 'worktrees', 'cerca'), os.path.join(app, 'src'),
                        os.path.join(web, '.git'), os.path.join(inner, '.git'), copy, near):
                os.makedirs(one)
            with open(os.path.join(copy, '.git'), 'w', encoding='utf-8') as file:
                file.write('gitdir: %s\n' % os.path.join(app, '.git', 'worktrees', 'copia'))
            with open(os.path.join(app, '.git', 'worktrees', 'copia', 'gitdir'), 'w', encoding='utf-8') as file:
                file.write(os.path.join(copy, '.git') + '\n')
            # As git writes them with `worktree.useRelativePaths`.
            with open(os.path.join(near, '.git'), 'w', encoding='utf-8') as file:
                file.write('gitdir: ../mi app/.git/worktrees/cerca\n')
            with open(os.path.join(app, '.git', 'worktrees', 'cerca', 'gitdir'), 'w', encoding='utf-8') as file:
                file.write('../../../../cerca/.git\n')

            def uri(path):
                return json.dumps([pathlib.Path(path).as_uri().replace('file:///C:', 'file:///c%3A')])
            ids = ['%08d-789d-4497-a2f5-b333a1f2b392' % number for number in range(10)]
            path = self.summaries(root, [
                (ids[0], 'Facturas', 'lo primero', 5, '2026-12-20 10:00:00.5+00:00', uri(app), '', 'antigravity-cli'),
                (ids[1], '', 'arreglá  el\nlogin', 3, '2026-12-22 10:00:00+00:00', uri(os.path.join(app, 'src')), '', 'antigravity-cli'),
                (ids[2], 'De la copia', '', 2, '2026-12-21 10:00:00+00:00', uri(copy), '', 'antigravity-cli'),
                (ids[3], 'De otro repo', '', 2, '2026-12-23 10:00:00+00:00', uri(web), '', 'antigravity-cli'),
                (ids[4], 'De un repo de adentro', '', 2, '2026-12-23 10:00:00+00:00', uri(inner), '', 'antigravity-cli'),
                (ids[5], '', '', 0, '2026-12-23 10:00:00+00:00', uri(app), '', 'antigravity-cli'),
                (ids[6], 'De un agente', '', 4, '2026-12-23 10:00:00+00:00', uri(app), ids[0], 'antigravity-cli'),
                (ids[7], 'Del editor', '', 4, '2026-12-23 10:00:00+00:00', uri(app), '', 'antigravity'),
                (ids[8], 'Traída acá por 📍', '', 4, '2026-12-19 10:00:00+00:00', uri(web), '', 'antigravity-cli'),
                (ids[9], 'De la de cerca', '', 4, '2026-12-18 10:00:00.1234567Z', uri(near), '', 'antigravity-cli')])
            with tempfile.TemporaryDirectory() as state:
                speedy.record_folder(state, ids[8], app)
                found = speedy.list_conversations(os.path.join(app, 'src'), state, path)
                self.assertEqual([(one['id'], one['title']) for one in found],
                                 [(ids[1], 'arreglá el login'), (ids[2], 'De la copia'), (ids[0], 'Facturas'), (ids[8], 'Traída acá por 📍'), (ids[9], 'De la de cerca')])
                # A fraction of a second of any length is read, by every Python the host runs in.
                self.assertEqual([one['updated'] for one in found], [1797933600, 1797847200, 1797760800, 1797674400, 1797588000])
                # Of the other repository, its own; the one 📍 took away is not.
                self.assertEqual([one['id'] for one in speedy.list_conversations(web, state, path)], [ids[3]])
                # What cannot be read is told from an empty list.
                self.assertIsNone(speedy.list_conversations(app, state, os.path.join(root, 'no-está.db')))

    def test_in_project_of_a_folder_with_no_repository_is_that_folder_alone(self):
        with tempfile.TemporaryDirectory() as root:
            root = os.path.realpath(root)
            os.makedirs(os.path.join(root, 'www', 'app'))
            is_mine = speedy.in_project(os.path.join(root, 'www'))
            self.assertEqual([is_mine(os.path.join(root, *one)) for one in (('www',), ('www', 'app'), ('www2',), ())],
                             [True, False, False, False])
            self.assertFalse(is_mine(''))

    def test_a_recorded_folder_that_is_gone_is_ignored_and_a_broken_file_reads_as_empty(self):
        with tempfile.TemporaryDirectory() as state:
            speedy.record_folder(state, self.ID, os.path.join(state, 'gone'))
            self.assertEqual(speedy.recorded_folder(state, self.ID), '')
            with open(os.path.join(state, speedy.FOLDERS_FILE), 'w', encoding='utf-8') as file:
                file.write('{broken')
            self.assertEqual(speedy.recorded_folder(state, self.ID), '')
            speedy.record_folder(state, self.ID, state)
            self.assertEqual(speedy.recorded_folder(state, self.ID), state)


class CommitLanguage(unittest.TestCase):
    def test_the_setting_defaults_to_the_narrator_and_is_kept(self):
        with tempfile.TemporaryDirectory() as folder:
            settings = speedy.Settings(folder)
            self.assertEqual(settings.commits, 'narrator')
            settings.commits = 'en'
            self.assertEqual(speedy.Settings(folder).commits, 'en')
            settings.commits = 'klingon'
            self.assertEqual(speedy.Settings(folder).commits, 'narrator')

    def test_the_two_buttons_go_round_the_narrator_then_the_languages_in_their_order(self):
        order = ['narrator'] + [code for code, _, _ in speedy.VOICE_LANGUAGES]
        self.assertEqual(speedy.COMMIT_LANGUAGES, order)
        self.assertEqual(speedy.step_commit_language('narrator', 1), 'es')
        self.assertEqual(speedy.step_commit_language('es', 1), 'en')
        self.assertEqual(speedy.step_commit_language('ur', 1), 'narrator')
        self.assertEqual(speedy.step_commit_language('narrator', -1), 'ur')
        self.assertEqual(speedy.step_commit_language('en', -1), 'es')
        self.assertEqual(speedy.commit_language_name('narrator'), 'Narrador')
        self.assertEqual(speedy.commit_language_name('en'), 'Inglés')

    def test_a_language_has_the_voice_the_narrator_would_use_were_it_the_active_one(self):
        with unittest.mock.patch.object(speedy.Settings, 'picks', {'active': 'es', 'es': 'es-X', 'en': 'en-US-Y'}):
            self.assertEqual(speedy.voice_for('en'), ('en', 'en-US-Y'))
            self.assertEqual(speedy.voice_for('es'), ('es', 'es-X'))
            # None picked for it: that language's own voice, never another language's.
            self.assertEqual(speedy.voice_for('fr'), ('fr', 'fr-FR-DeniseNeural'))
            self.assertEqual(speedy.voice_now(), ('es', 'es-X'))


class Switch(unittest.TestCase):
    def test_narrator_switch_kept_in_agys_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            settings = speedy.Settings(folder)
            settings.narrator = False
            self.assertFalse(speedy.Settings(folder).narrator)
            settings.narrator = True
            self.assertTrue(speedy.Settings(folder).narrator)


class Answers(unittest.TestCase):
    def step(self, index, kind, content='', status='DONE', tools=False):
        step = {'step_index': index, 'type': kind, 'status': status, 'content': content}
        if tools:
            step['tool_calls'] = [{'name': 'search_web'}]
        return json.dumps(step) + '\n'

    def test_answers_are_the_steps_that_end_a_turn(self):
        with tempfile.TemporaryDirectory() as brain:
            answers = speedy.Answers(brain)
            path = answers.transcript('c1')
            os.makedirs(os.path.dirname(path))
            with open(path, 'w', encoding='utf-8') as file:
                file.write(self.step(0, 'USER_INPUT', 'hola') + self.step(1, 'PLANNER_RESPONSE', 'vieja'))
            # What the conversation said before is not new, but ⏵ can read it again.
            answers.follow('c1')
            self.assertEqual(answers.last, 'vieja')
            self.assertEqual(answers.poll(), [])
            with open(path, 'a', encoding='utf-8') as file:
                file.write(self.step(2, 'USER_INPUT', 'busca') + self.step(3, 'PLANNER_RESPONSE', '', tools=True))
                file.write(self.step(4, 'GENERIC', 'resultado') + self.step(5, 'PLANNER_RESPONSE', 'a medias', 'RUNNING'))
                file.write(self.step(6, 'PLANNER_RESPONSE', 'kiwi')[:20])
            self.assertEqual(answers.poll(), [])
            with open(path, 'a', encoding='utf-8') as file:
                file.write(self.step(6, 'PLANNER_RESPONSE', 'kiwi')[20:])
            self.assertEqual(answers.poll(), ['kiwi'])
            self.assertEqual(answers.last, 'kiwi')

    def test_another_conversation_is_followed_anew(self):
        with tempfile.TemporaryDirectory() as brain:
            answers = speedy.Answers(brain)
            answers.follow('nueva')
            self.assertEqual((answers.poll(), answers.last), ([], ''))
            path = answers.transcript('nueva')
            os.makedirs(os.path.dirname(path))
            with open(path, 'w', encoding='utf-8') as file:
                file.write(self.step(1, 'PLANNER_RESPONSE', 'primera'))
            self.assertEqual(answers.poll(), ['primera'])


class Here(unittest.TestCase):
    """The file that tells the popups whether the person is in this terminal."""

    def test_it_says_here_away_and_here_again_and_a_popup_of_its_own_in_front_is_here(self):
        with tempfile.TemporaryDirectory() as folder:
            here = speedy.Here(os.path.join(folder, 'control'))

            def said(end=''):
                with open(here.file + end, encoding='utf-8') as file:
                    return file.read()
            self.assertRegex(os.path.basename(here.file), r'^here-[0-9a-f-]{36}\.txt$')
            self.assertEqual((said(), said('.front'), here.away()), ('here', '', False))
            here.tell(False)
            self.assertEqual((said(), here.away()), ('away', True))
            with open(here.file + '.front', 'w', encoding='utf-8') as file:
                file.write(str(os.getpid()))
            self.assertFalse(here.away())
            here.tell(True)
            self.assertEqual((said(), said('.front'), here.away()), ('here', '', False))
            here.end()
            self.assertEqual(os.listdir(os.path.join(folder, 'control')), [])

    def test_a_popup_that_ended_in_front_its_process_left_in_the_file_is_no_longer_where_the_person_is(self):
        with tempfile.TemporaryDirectory() as folder:
            here = speedy.Here(folder)
            here.tell(False)
            # Its session may still hold the process it started, over as it is.
            popup = subprocess.Popen([sys.executable, '-c', ''])
            popup.wait()
            with open(here.file + '.front', 'w', encoding='utf-8') as file:
                file.write(str(popup.pid))
            self.assertTrue(here.away())
            here.end()

    def test_a_file_that_cannot_be_written_for_a_moment_gets_what_was_said_last_and_none_is_once_the_session_is_over(self):
        with tempfile.TemporaryDirectory() as folder:
            here, over = speedy.Here(folder), speedy.Here(folder)
            for one in (here, over):
                os.remove(one.file)
                os.mkdir(one.file)
                one.tell(False)
            over.end()
            for one in (here, over):
                os.rmdir(one.file)
            end = time.monotonic() + 3
            while not os.path.exists(here.file) and time.monotonic() < end:
                time.sleep(0.01)
            with open(here.file, encoding='utf-8') as file:
                self.assertEqual(file.read(), 'away')
            time.sleep(0.15)
            self.assertFalse(os.path.exists(over.file))
            here.end()

    def test_a_folder_that_cannot_be_written_leaves_the_person_here(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'a-file')
            open(path, 'w').close()
            here = speedy.Here(path)
            self.assertFalse(here.away())
            here.tell(False)
            self.assertFalse(here.away())
            here.end()


class Narrator(unittest.TestCase):
    """The voice's states, with a script in place of speak.ps1 (it makes the narration) and view_file.ps1 (the
    player popup it plays in) that says what they say."""
    FAKE = '''import os, sys, time
name, length = sys.argv[1], float(sys.argv[2])
if name == 'speak.ps1':
    time.sleep(float(os.environ.get('FAKE_MAKE_DELAY', '0')))
    if os.environ.get('FAKE_MAKE_FAIL'):
        sys.exit(1)
    open(os.environ['NARRATOR_SAVE_AS'], 'w').write(os.environ['NARRATOR_ONLY_MAKE'])
    print('made', flush=True)
    sys.exit(0)
control = os.environ['SPEEDY_CONTROL']
with open(control) as file:
    asked = file.read()
with open(control + '.came', 'w') as file:
    file.write(asked + '|' + os.environ.get('SPEEDY_CAME', ''))
with open(control + '.env', 'w', encoding='utf-8') as file:
    file.write(os.environ['SPEEDY_FILE'] + '|' + os.environ['SPEEDY_APP'] + '|' + os.environ['SPEEDY_VOICE'])
with open(control + '.title', 'w', encoding='utf-8') as file:
    file.write(os.environ.get('SPEEDY_TITLE', '') + '|' + os.environ.get('SPEEDY_STEPS', ''))
if os.environ.get('FAKE_NO_SHOWN'):
    sys.exit(0)
time.sleep(float(os.environ.get('FAKE_SHOW_DELAY', '0')))
unseen = os.environ.get('FAKE_UNSEEN') and asked == 'play'
back = os.path.join(os.path.dirname(control), 'back')
if unseen and not os.path.exists(back):
    print('media late', flush=True)
print('shown', flush=True)
if unseen and not os.path.exists(back):
    print('terminal away', flush=True)
    while not os.path.exists(back):
        time.sleep(0.02)
    print('terminal here', flush=True)
    time.sleep(60)
if asked == 'pause':
    print('media paused', flush=True)
    while asked == 'pause':
        time.sleep(0.05)
        try:
            with open(control) as file:
                asked = file.read() or asked
        except OSError:
            sys.exit(0)
print('media playing', flush=True)
if os.environ.get('FAKE_AWAY'):
    print('media paused', flush=True)
    print('media back', flush=True)
marker = os.path.join(os.path.dirname(control), 'stepped')
if os.environ.get('FAKE_STEP') and not os.path.exists(marker):
    open(marker, 'w').close()
    print('step 1', flush=True)
    time.sleep(float(os.environ.get('FAKE_LATE_DELAY', '0')))
    if os.environ.get('FAKE_LATE'):
        print(os.environ['FAKE_LATE'], flush=True)
    time.sleep(60)
if os.environ.get('FAKE_PAUSE'):
    print('media paused', flush=True)
time.sleep(length)
print('media ended', flush=True)
time.sleep(float(os.environ.get('FAKE_STAY', '0.3')))
'''

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.fake = os.path.join(self.folder.name, 'fake.py')
        with open(self.fake, 'w', encoding='utf-8') as file:
            file.write(self.FAKE)
        self.saved = (speedy.script, speedy.narration_of, speedy.voice_now, speedy.AUDIO_DIR, speedy.CONTROL_DIR)
        self.length = '0.6'
        speedy.script = lambda name, sta=False: [sys.executable, self.fake, name, self.length]
        speedy.narration_of = lambda text, lang, mode='answer': 'dicho: ' + text
        speedy.voice_now = lambda: ('es', 'es-AR-ElenaNeural')
        speedy.AUDIO_DIR = os.path.join(self.folder.name, 'audio')
        speedy.CONTROL_DIR = os.path.join(self.folder.name, 'control')
        self.seen = []
        self.away = False
        self.narrator = speedy.Narrator(lambda: self.seen.append(self.narrator.state), lambda note: None,
                                        lambda: {'SPEEDY_APP': 'Antigravity'}, lambda: self.away)

    def tearDown(self):
        self.narrator.silence()
        for key in ('FAKE_PAUSE', 'FAKE_STAY', 'FAKE_STEP', 'FAKE_MAKE_DELAY', 'FAKE_MAKE_FAIL', 'FAKE_NO_SHOWN',
                    'FAKE_SHOW_DELAY', 'FAKE_LATE', 'FAKE_LATE_DELAY', 'FAKE_AWAY', 'FAKE_UNSEEN'):
            os.environ.pop(key, None)
        speedy.script, speedy.narration_of, speedy.voice_now, speedy.AUDIO_DIR, speedy.CONTROL_DIR = self.saved
        self.folder.cleanup()

    def wait_for(self, state, seconds=10):
        end = time.monotonic() + seconds
        while time.monotonic() < end and self.narrator.state != state:
            time.sleep(0.02)
        return self.narrator.state

    def test_the_narration_is_made_then_plays_in_the_player_popup(self):
        self.narrator.narrate('hola')
        self.assertEqual(self.narrator.source, 'answer')
        self.assertEqual(self.wait_for('playing'), 'playing')
        kept = speedy.list_clips()
        self.assertEqual(len(kept), 1)
        with open(kept[0], encoding='utf-8') as file:
            self.assertEqual(file.read(), '1')
        with open(self.narrator.control + '.env', encoding='utf-8') as file:
            self.assertEqual(file.read(), kept[0] + '|Antigravity|es-AR-ElenaNeural')
        self.assertEqual(self.seen[0], 'thinking')
        # Its end leaves the popup up, paused at the end; closed, the voice is idle.
        self.assertEqual(self.wait_for('paused'), 'paused')
        with open(self.narrator.control, encoding='utf-8') as file:
            self.assertEqual(file.read(), 'pause')
        self.assertEqual(self.wait_for('idle'), 'idle')
        self.assertEqual(self.narrator.source, '')

    def listen_to(self):
        """The texts asked to be read go to `asked`, in order."""
        self.asked = []
        speedy.narration_of = lambda text, lang, mode='answer': self.asked.append(text) or 'dicho: ' + text

    def still_waiting(self):
        return [one.text for one in self.narrator.waiting]

    def came(self):
        """What the popup up now found in its control file as it opened, and whether it was told it comes by itself."""
        with open(self.narrator.control + '.came', encoding='utf-8') as file:
            return file.read()

    def test_an_answer_its_popup_says_came_late_waits_paused_and_so_do_the_ones_that_end_meanwhile(self):
        # herdr minimized: the session is told nothing (`away` stays false), the popup sees it.
        self.listen_to()
        self.length, os.environ['FAKE_UNSEEN'] = '30', '1'
        self.narrator.answer('uno')
        self.assertEqual(self.wait_for('paused'), 'paused')
        with open(self.narrator.control, encoding='utf-8') as file:
            self.assertEqual((file.read(), self.narrator.reading.late), ('pause', True))
        self.assertTrue(self.until(self.narrator.is_away))
        self.narrator.answer('dos')
        time.sleep(0.3)
        self.assertEqual((self.asked, self.still_waiting(), self.narrator.waiting[0].late), (['uno'], ['dos'], True))
        # Back in the terminal, one that ends takes the place of the one nobody played.
        open(os.path.join(speedy.CONTROL_DIR, 'back'), 'w').close()
        self.assertTrue(self.until(lambda: not self.narrator.is_away()))
        self.narrator.answer('tres')
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.assertEqual((self.asked, self.still_waiting()), (['uno', 'tres'], ['dos']))

    def test_the_answers_that_end_before_the_first_ones_popup_says_the_person_is_out_wait_with_it(self):
        for unseen, texts in ((True, ['uno', 'dos', 'tres']), (False, ['cuatro', 'cinco', 'seis'])):
            with self.subTest(unseen=unseen):
                self.listen_to()
                self.length, os.environ['FAKE_MAKE_DELAY'] = '30', '0.6'
                if unseen:
                    # herdr minimized: its popup alone knows.
                    os.environ['FAKE_UNSEEN'] = '1'
                for text in texts:
                    self.narrator.answer(text)
                # Told by the terminal, they left while it was made.
                self.away = not unseen
                self.assertEqual(self.wait_for('paused'), 'paused')
                time.sleep(1)
                self.assertEqual((self.asked, self.still_waiting(), [one.late for one in self.narrator.waiting]), (texts[:1], texts[1:], [True, True]))
                self.narrator.silence()
                self.assertEqual(self.wait_for('idle'), 'idle')
                os.environ.pop('FAKE_UNSEEN', None)
                self.away = False

    def test_what_a_popup_saw_of_the_window_goes_with_it(self):
        self.listen_to()
        self.length, os.environ['FAKE_UNSEEN'] = '30', '1'
        self.narrator.answer('uno')
        self.assertTrue(self.until(self.narrator.is_away))
        self.narrator.stop()
        self.assertTrue(self.until(lambda: not self.narrator.is_away()))

    def test_answers_that_end_while_the_person_is_elsewhere_wait_for_them_paused_until_one_is_played(self):
        self.listen_to()
        self.length, os.environ['FAKE_STAY'] = '0.4', '30'
        self.away = True
        for text in ('uno', 'dos', 'tres'):
            self.narrator.answer(text)
        self.assertEqual(self.wait_for('paused'), 'paused')
        self.assertEqual((self.asked, self.came()), (['uno'], 'pause|1'))
        # Back in the terminal nothing sounds by itself; its popup closed without a press, the next one is there, paused.
        self.away = False
        time.sleep(0.3)
        self.assertEqual((self.narrator.state, self.asked), ('paused', ['uno']))
        speedy.kill(self.narrator.process)
        self.assertTrue(self.until(lambda: self.asked == ['uno', 'dos']))
        self.assertEqual(self.wait_for('paused'), 'paused')
        self.assertEqual(self.came(), 'pause|1')
        # Played, the person is listening: the one after it sounds by itself.
        self.narrator.resume()
        self.assertTrue(self.until(lambda: self.asked == ['uno', 'dos', 'tres']))
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.assertEqual(self.came(), 'play|1')

    def test_an_answer_that_ends_with_the_person_here_goes_before_the_late_ones_and_waits_if_they_go_while_it_is_made(self):
        self.listen_to()
        self.length = '30'
        self.away = True
        self.narrator.answer('uno')
        self.narrator.answer('dos')
        self.assertEqual(self.wait_for('paused'), 'paused')
        self.away = False
        self.narrator.answer('tres')
        self.assertTrue(self.until(lambda: self.asked == ['uno', 'tres']))
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.assertEqual((self.came(), self.still_waiting()), ('play|1', ['dos']))
        self.narrator.silence()
        os.environ['FAKE_MAKE_DELAY'] = '0.4'
        self.narrator.answer('cuatro')
        self.away = True
        self.assertEqual(self.wait_for('paused'), 'paused')
        self.assertEqual(self.came(), 'pause|1')
        # What the person presses is no answer: it sounds whatever the focus says.
        self.narrator.narrate('pulsado', 'whole', 'clipboard')
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.assertEqual(self.came(), 'play|')

    def test_an_answer_that_ends_with_the_person_here_before_the_late_ones_popup_is_up_takes_its_place_too(self):
        self.listen_to()
        self.length, os.environ['FAKE_SHOW_DELAY'] = '30', '0.8'
        self.away = True
        self.narrator.answer('uno')
        self.assertTrue(self.until(lambda: self.narrator.control and os.path.exists(self.narrator.control + '.came')))
        self.away = False
        self.narrator.answer('dos')
        self.assertEqual(self.still_waiting(), ['dos'])
        self.assertTrue(self.until(lambda: self.asked == ['uno', 'dos']))
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.assertEqual((self.came(), self.still_waiting()), ('play|1', []))

    def test_a_popup_paused_as_the_person_left_goes_on_as_they_are_back(self):
        self.length, os.environ['FAKE_AWAY'] = '30', '1'
        self.narrator.narrate('hola')
        self.assertTrue(self.until(lambda: self.seen[-3:] == ['playing', 'paused', 'playing']))
        with open(self.narrator.control, encoding='utf-8') as file:
            self.assertEqual(file.read(), 'play')

    def test_an_answer_that_ends_while_another_is_read_waits_for_it_and_the_ones_before(self):
        self.listen_to()
        self.length, os.environ['FAKE_STAY'] = '1.2', '30'
        for text in ('uno', 'dos', 'tres'):
            self.narrator.answer(text)
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.assertEqual(self.asked, ['uno'])
        # Its sound over, though its popup is still up: the next one takes its place.
        self.assertTrue(self.until(lambda: self.asked == ['uno', 'dos']))
        self.assertEqual(self.wait_for('playing'), 'playing')
        # Paused, it is still being listened to; its popup closed by the person, the last one is read.
        self.narrator.pause()
        time.sleep(0.4)
        self.assertEqual(self.asked, ['uno', 'dos'])
        speedy.kill(self.narrator.process)
        self.assertTrue(self.until(lambda: self.asked == ['uno', 'dos', 'tres']))
        self.assertEqual(self.wait_for('playing'), 'playing')

    def test_what_the_person_presses_takes_the_place_at_once_and_the_answers_waiting_go_on_after_it(self):
        self.listen_to()
        self.length = '30'
        self.narrator.answer('uno')
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.narrator.answer('dos')
        self.length = '0.4'
        self.narrator.narrate('pulsado', 'whole', 'clipboard')
        self.assertTrue(self.until(lambda: self.asked == ['uno', 'pulsado']))
        self.assertTrue(self.until(lambda: self.asked == ['uno', 'pulsado', 'dos']))
        # Stopped while the last is made, nothing is left: the voice is idle.
        self.narrator.stop()
        self.assertEqual((self.narrator.state, self.narrator.waiting), ('idle', []))

    def test_silenced_it_forgets_the_answers_waiting_and_one_that_cannot_be_made_leaves_its_place(self):
        self.listen_to()
        self.length = '30'
        self.narrator.answer('uno')
        self.narrator.answer('dos')
        self.narrator.silence()
        time.sleep(0.5)
        self.assertEqual((self.narrator.state, 'dos' in self.asked), ('idle', False))
        os.environ['FAKE_MAKE_FAIL'] = '1'
        self.asked.clear()
        self.narrator.answer('tres')
        self.narrator.answer('cuatro')
        self.assertTrue(self.until(lambda: self.asked == ['tres', 'cuatro']))
        self.assertTrue(self.until(lambda: self.narrator.state == 'idle'))

    def test_a_voices_sample_takes_the_voice_and_the_answers_wait_for_it(self):
        self.listen_to()
        self.length = '30'
        voice = {'value': 'es-AR-ElenaNeural', 'name': 'Elena', 'lang': 'es', 'gender': 'Female'}
        real = speedy.script
        # The sample sounds as long as its popup would.
        speedy.script = lambda name, sta=False: [sys.executable, '-c', 'import time; time.sleep(60)'] if name == 'speak.ps1' and not self.asked else real(name, sta)
        sampler = speedy.Sampler(lambda: None, self.narrator.stop, self.narrator.read_waiting)
        self.addCleanup(sampler.stop)
        self.narrator.others = [lambda: bool(sampler.voice)]
        self.narrator.press = sampler.stop
        sampler.press(voice)
        self.assertTrue(self.until(lambda: sampler.process is not None))
        self.narrator.answer('uno')
        self.narrator.answer('dos')
        time.sleep(0.3)
        self.assertEqual((self.asked, self.narrator.state, sampler.voice), ([], 'idle', voice['value']))
        # Pressed again it stops, and the first answer is read.
        sampler.press(voice)
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.assertEqual((self.asked, sampler.voice), (['uno'], ''))
        # Another sample ends what is read; a reading asked for ends the sample, and is the one read.
        self.asked.clear()
        sampler.press(voice)
        self.assertEqual((self.narrator.state, self.still_waiting()), ('idle', ['dos']))
        self.assertTrue(self.until(lambda: sampler.process is not None))
        self.narrator.narrate('pulsado', 'whole', 'clipboard')
        self.assertEqual((sampler.voice, self.still_waiting()), ('', ['dos']))
        self.assertTrue(self.until(lambda: self.asked == ['pulsado']))
        # Up before the test is over, or its popup's file would go to the folder put back then.
        self.assertEqual(self.wait_for('playing'), 'playing')

    def test_answers_that_end_just_as_the_person_stops_what_is_over_are_read_in_order(self):
        self.listen_to()
        self.length = '30'
        # Its sound came to its end, its popup still up; as ■ closes it, two answers end.
        self.narrator.state, self.narrator.ended = 'paused', True
        redraw = self.narrator.changed

        def arrive():
            self.narrator.changed = redraw
            self.narrator.answer('uno')
            self.narrator.answer('dos')
        self.narrator.changed = arrive
        self.narrator.stop()
        self.assertEqual((self.narrator.state, self.still_waiting()), ('thinking', ['dos']))
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.assertEqual(self.asked, ['uno'])

    def title_of(self):
        with open(self.narrator.control + '.title', encoding='utf-8') as file:
            return file.read()

    def test_a_commit_popup_gets_its_title_and_the_arrows_a_plain_reading_gets_neither(self):
        title = 'abc1234  Fix the wheel ñandú'
        self.narrator.narrate('msg', 'commit', 'commit:abc1234', title=title)
        self.assertEqual(self.wait_for('playing'), 'playing')
        shown, steps = self.title_of().split('|')
        self.assertEqual((speedy.from_base64(shown), steps), (title, '1'))
        self.narrator.narrate('hola')
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.assertEqual(self.title_of(), '|')

    def test_a_commit_is_read_in_its_language_with_that_languages_voice_kept_per_language(self):
        asked = []
        speedy.narration_of = lambda text, lang, mode='answer': asked.append((text, lang, mode)) or 'dicho ' + lang
        saved = speedy.voice_for
        speedy.voice_for = lambda lang: (lang, 'en-US-AvaNeural' if lang == 'en' else 'es-AR-ElenaNeural')
        self.addCleanup(setattr, speedy, 'voice_for', saved)
        self.narrator.narrate('msg', 'commit', 'commit:abc1234', lang='en')
        self.assertEqual(self.wait_for('playing'), 'playing')
        with open(self.narrator.control + '.env', encoding='utf-8') as file:
            self.assertTrue(file.read().endswith('|en-US-AvaNeural'))
        self.assertIn(('msg', 'en', 'commit'), self.narrator.written)
        # The same commit in another language is asked again; in the same one it is not.
        self.narrator.narrate('msg', 'commit', 'commit:abc1234', lang='es')
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.assertEqual(asked, [('msg', 'en', 'commit'), ('msg', 'es', 'commit')])

    def test_an_arrow_in_the_popup_is_told_once(self):
        steps = []
        self.narrator.on_step = steps.append
        os.environ['FAKE_STEP'] = '1'
        self.length = '5'
        self.narrator.narrate('msg', 'commit', 'commit:abc1234', title='abc1234  x')
        end = time.monotonic() + 10
        while not steps and time.monotonic() < end:
            time.sleep(0.02)
        time.sleep(0.3)
        self.assertEqual(steps, [1])

    def step_to_a_held_reading(self, **env):
        # The first popup says `step 1` and waits; the opener reads another with hold on. `seen` keeps the
        # waiting popup's process and whether it was alive as the new reading was asked.
        seen = {}

        def step(delta):
            seen['old'] = self.narrator.process
            os.environ.update(env)
            self.narrator.narrate('two', 'commit', 'commit:def5678', title='def5678  y', hold=True)
            seen['alive'] = seen['old'].poll() is None
        self.narrator.on_step = step
        os.environ['FAKE_STEP'] = '1'
        self.narrator.narrate('one', 'commit', 'commit:abc1234', title='abc1234  x')
        end = time.monotonic() + 10
        while 'alive' not in seen and time.monotonic() < end:
            time.sleep(0.02)
        return seen

    def test_the_waiting_popup_stays_until_the_next_one_is_up_then_closes(self):
        seen = self.step_to_a_held_reading(FAKE_MAKE_DELAY='0.5')
        self.assertTrue(seen['alive'])
        self.assertEqual(self.narrator.source, 'commit:def5678')
        self.assertEqual(self.wait_for('playing'), 'playing')
        end = time.monotonic() + 10
        while seen['old'].poll() is None and time.monotonic() < end:
            time.sleep(0.02)
        self.assertIsNotNone(seen['old'].poll())

    def until(self, found, seconds=10):
        end = time.monotonic() + seconds
        while not found() and time.monotonic() < end:
            time.sleep(0.02)
        return found()

    def popups_opened(self):
        return len([name for name in os.listdir(speedy.CONTROL_DIR) if name.endswith('.title')])

    def test_a_waiting_popup_the_user_closes_cancels_the_reading_that_was_to_follow(self):
        seen = self.step_to_a_held_reading(FAKE_MAKE_DELAY='1.0')
        self.assertTrue(seen['alive'])
        speedy.kill(seen['old'])
        self.assertTrue(self.until(lambda: self.narrator.state == 'idle'))
        self.assertEqual(self.narrator.source, '')
        # Nothing more is made: no second popup opens and no second audio is kept, however long the reading takes.
        time.sleep(1.8)
        # (the one audio kept is the first reading's)
        self.assertEqual((self.popups_opened(), self.narrator.state, len(speedy.list_clips())),
                         (1, 'idle', 1))

    def test_a_next_popup_that_ends_before_it_is_up_closes_the_waiting_one(self):
        seen = self.step_to_a_held_reading(FAKE_NO_SHOWN='1')
        self.assertTrue(seen['alive'])
        self.assertTrue(self.until(lambda: seen['old'].poll() is not None))

    def test_a_next_popup_that_cannot_be_started_closes_the_waiting_one(self):
        real, refuse = speedy.spawn, []

        def spawn(argv, env=None, stdin=False, errors=False):
            if argv[2:3] == ['view_file.ps1'] and refuse:
                raise OSError('no popup')
            return real(argv, env, stdin, errors)
        speedy.spawn = spawn
        self.addCleanup(setattr, speedy, 'spawn', real)
        # The first popup gets through; the one after the arrow cannot be started.
        seen = {}

        def step(delta):
            seen['old'] = self.narrator.process
            refuse.append(1)
            self.narrator.narrate('two', 'commit', 'commit:def5678', title='def5678  y', hold=True)
        self.narrator.on_step = step
        os.environ['FAKE_STEP'] = '1'
        self.narrator.narrate('one', 'commit', 'commit:abc1234', title='abc1234  x')
        self.assertTrue(self.until(lambda: 'old' in seen))
        self.assertTrue(self.until(lambda: seen['old'].poll() is not None))
        self.assertTrue(self.until(lambda: self.narrator.state == 'idle'))

    def test_a_failure_on_the_way_from_the_arrow_to_the_reading_closes_the_waiting_popup(self):
        seen, notes = {}, []
        self.narrator.said = notes.append

        def step(delta):
            seen['old'] = self.narrator.process
            raise RuntimeError('broken list')
        self.narrator.on_step = step
        os.environ['FAKE_STEP'] = '1'
        self.narrator.narrate('one', 'commit', 'commit:abc1234', title='abc1234  x')
        self.assertTrue(self.until(lambda: 'old' in seen))
        self.assertTrue(self.until(lambda: seen['old'].poll() is not None))
        self.assertTrue(self.until(lambda: self.narrator.state == 'idle'))
        self.assertEqual(self.narrator.source, '')
        self.assertIn('broken list', ' '.join(notes))

    def test_a_reading_that_raises_closes_the_waiting_popup_and_says_so(self):
        notes = []
        self.narrator.said = notes.append

        def broken(text, lang, mode='answer'):
            if text == 'two':
                raise RuntimeError('no model')
            return 'dicho: ' + text
        speedy.narration_of = broken
        seen = self.step_to_a_held_reading()
        self.assertTrue(self.until(lambda: seen['old'].poll() is not None))
        self.assertTrue(self.until(lambda: self.narrator.state == 'idle'))
        self.assertIn('no model', ' '.join(notes))

    def read_commit(self, text, lang=None, hold=False):
        self.narrator.narrate(text, 'commit', 'commit:' + text, lang=lang, title=text + '  x', hold=hold)
        self.assertTrue(self.until(lambda: self.narrator.state == 'playing'))

    def test_a_commit_read_again_plays_its_kept_audio_and_makes_nothing(self):
        asked = []
        speedy.narration_of = lambda text, lang, mode='answer': asked.append(text) or 'dicho: ' + text
        self.length = '5'
        self.read_commit('one')
        first = speedy.list_clips()
        self.read_commit('one')
        # The second press asked no model, made no audio and kept no second file, and its popup is the commit's.
        self.assertEqual((asked, speedy.list_clips()), (['one'], first))
        self.assertEqual(self.popups_opened(), 2)
        shown, steps = self.title_of().split('|')
        self.assertEqual((speedy.from_base64(shown), steps), ('one  x', '1'))
        with open(self.narrator.control + '.env', encoding='utf-8') as file:
            self.assertTrue(file.read().startswith(first[0] + '|'))

    def test_an_arrow_back_to_a_commit_already_read_plays_its_kept_audio_held(self):
        asked = []
        speedy.narration_of = lambda text, lang, mode='answer': asked.append(text) or 'dicho: ' + text
        self.length = '5'
        self.read_commit('one')
        self.read_commit('two')
        old = self.narrator.process
        self.read_commit('one', hold=True)
        self.assertEqual((asked, len(speedy.list_clips())), (['one', 'two'], 2))
        self.assertTrue(self.until(lambda: old.poll() is not None))

    def test_a_commit_in_another_language_is_made_and_a_kept_file_that_is_gone_is_made_again(self):
        asked = []
        speedy.narration_of = lambda text, lang, mode='answer': asked.append((text, lang)) or 'dicho: ' + text + lang
        saved = speedy.voice_for
        speedy.voice_for = lambda lang: (lang, 'voz-' + lang)
        self.addCleanup(setattr, speedy, 'voice_for', saved)
        self.length = '5'
        self.read_commit('one', 'es')
        self.read_commit('one', 'en')
        self.assertEqual(asked, [('one', 'es'), ('one', 'en')])
        # The history rolled the Spanish file out: the same press makes it again.
        gone = self.narrator.kept_commits[('one', 'es', 'commit')]
        os.replace(gone, gone + '.gone')
        self.read_commit('one', 'es')
        self.assertEqual(asked, [('one', 'es'), ('one', 'en'), ('one', 'es')])

    def test_an_answer_read_twice_is_made_twice_as_before(self):
        asked = []
        speedy.narration_of = lambda text, lang, mode='answer': asked.append(text) or 'dicho: ' + text
        self.length = '5'
        for _ in range(2):
            self.narrator.narrate('hola')
            self.assertTrue(self.until(lambda: self.narrator.state == 'playing'))
            # A file is named by its second: the second reading is made a second later.
            time.sleep(1.1)
        self.assertEqual(len(speedy.list_clips()), 2)

    def test_what_a_popup_that_took_an_arrow_says_later_changes_neither_the_control_nor_the_state(self):
        # The waiting popup, still up while the next one is not, says it paused: the next reading's control stays.
        os.environ['FAKE_LATE'], os.environ['FAKE_LATE_DELAY'] = 'media paused', '0.3'
        self.length = '8'
        seen = self.step_to_a_held_reading(FAKE_SHOW_DELAY='1.5')
        self.assertTrue(seen['alive'])
        time.sleep(0.9)
        self.assertTrue(seen['old'].poll() is None)
        with open(self.narrator.control, encoding='utf-8') as file:
            self.assertEqual(file.read(), 'play')
        self.assertNotEqual(self.narrator.state, 'paused')

    def test_closing_the_waiting_popup_does_not_touch_a_narration_that_started_meanwhile(self):
        real_kill, marks, started = speedy.kill, [], []

        def kill(process):
            real_kill(process)
            if process is not None and not started and marks:
                started.append(1)
                marks.append(len(self.seen))
                self.narrator.narrate('three', 'commit', 'commit:fff0000', title='fff0000  z')
        speedy.kill = kill
        self.addCleanup(setattr, speedy, 'kill', real_kill)
        seen = self.step_to_a_held_reading(FAKE_MAKE_DELAY='1.0')
        marks.append(0)
        real_kill(seen['old'])
        self.assertTrue(self.until(lambda: len(marks) > 1))
        self.assertTrue(self.until(lambda: self.narrator.state == 'playing'))
        self.assertNotIn('idle', self.seen[marks[1]:])
        self.assertEqual(self.narrator.source, 'commit:fff0000')

    def test_a_commit_is_read_with_the_voice_of_the_narrators_language_not_the_fallback(self):
        speedy.voice_now = lambda: ('en', 'es-AR-ElenaNeural')
        saved = speedy.voice_for
        speedy.voice_for = lambda lang: (lang, 'voz-' + lang)
        self.addCleanup(setattr, speedy, 'voice_for', saved)
        self.length = '5'
        self.narrator.narrate('msg', 'commit', 'commit:abc1234', title='abc1234  x')
        self.assertTrue(self.until(lambda: self.narrator.state == 'playing'))
        with open(self.narrator.control + '.env', encoding='utf-8') as file:
            self.assertTrue(file.read().endswith('|voz-en'))
        # An answer keeps the narrator's own voice.
        self.narrator.narrate('hola')
        self.assertTrue(self.until(lambda: self.narrator.state == 'playing'))
        with open(self.narrator.control + '.env', encoding='utf-8') as file:
            self.assertTrue(file.read().endswith('|es-AR-ElenaNeural'))

    def test_a_reading_that_cannot_be_made_closes_the_waiting_popup(self):
        seen = self.step_to_a_held_reading(FAKE_MAKE_FAIL='1')
        self.assertTrue(seen['alive'])
        end = time.monotonic() + 10
        while seen['old'].poll() is None and time.monotonic() < end:
            time.sleep(0.02)
        self.assertIsNotNone(seen['old'].poll())
        self.assertEqual(self.wait_for('idle'), 'idle')

    def test_pause_and_play_leave_their_word(self):
        self.length = '5'
        self.narrator.narrate('hola')
        self.wait_for('playing')
        self.narrator.pause()
        self.assertEqual(self.narrator.state, 'paused')
        with open(self.narrator.control, encoding='utf-8') as file:
            self.assertEqual(file.read(), 'pause')
        self.narrator.resume()
        self.assertEqual(self.narrator.state, 'playing')
        with open(self.narrator.control, encoding='utf-8') as file:
            self.assertEqual(file.read(), 'play')
        process = self.narrator.process
        self.narrator.stop()
        self.assertEqual((self.narrator.state, self.narrator.source), ('idle', ''))
        self.assertIsNotNone(process.wait(5))
        # Its control file goes with it.
        self.assertFalse(os.path.exists(self.narrator.control))

    def test_the_popups_own_pause_is_followed(self):
        self.length = '5'
        os.environ['FAKE_PAUSE'] = '1'
        self.narrator.narrate('hola')
        self.assertEqual(self.wait_for('paused'), 'paused')
        with open(self.narrator.control, encoding='utf-8') as file:
            self.assertEqual(file.read(), 'pause')

    def test_a_kept_narration_plays_in_the_popup_and_ends_the_one_before(self):
        self.length = '5'
        self.narrator.narrate('uno')
        self.wait_for('playing')
        first = self.narrator.process
        clip = os.path.join(self.folder.name, 'x.mp3')
        self.narrator.play_clip(clip)
        self.assertIsNotNone(first.wait(5))
        self.assertEqual(self.narrator.source, clip)
        self.assertEqual(self.wait_for('playing'), 'playing')
        time.sleep(0.3)
        with open(self.narrator.control + '.env', encoding='utf-8') as file:
            self.assertTrue(file.read().startswith(clip + '|'))


class VoiceMenu(unittest.TestCase):
    LISTING = """Name                              Gender    ContentCategories
--------------------------------  --------  -----------------
es-AR-ElenaNeural                 Female    General
es-AR-TomasNeural                 Male      General
en-US-AndrewNeural                Male      General
en-US-AndrewMultilingualNeural    Male      General
de-DE-KatjaNeural                 Female    General
zh-CN-liaoning-XiaobeiNeural      Female    Dialect
"""

    def test_voices_by_country_one_per_name_multilingual_kept(self):
        found = speedy.voices_of(self.LISTING)
        self.assertEqual([one['value'] for one in found],
                         ['es-AR-ElenaNeural', 'es-AR-TomasNeural', 'zh-CN-liaoning-XiaobeiNeural',
                          'en-US-AndrewMultilingualNeural'])
        andrew = found[-1]
        self.assertEqual((andrew['name'], andrew['tag'], andrew['country'], andrew['gender']),
                         ('Andrew', '✦ multi', 'EE. UU.', 'Male'))
        self.assertEqual(found[2]['tag'], 'Liaoning')

    def test_the_voice_picked_stays_over_the_multilingual(self):
        found = speedy.voices_of(self.LISTING, picked=('en-US-AndrewNeural',))
        self.assertIn('en-US-AndrewNeural', [one['value'] for one in found])
        self.assertNotIn('en-US-AndrewMultilingualNeural', [one['value'] for one in found])

    def test_sample_in_its_language_and_gender(self):
        self.assertEqual(speedy.voice_sample({'lang': 'es', 'name': 'Tomas', 'gender': 'Male'}),
                         'Hola, soy la voz de Tomas y seré tu narrador.')

    def test_picks_are_agys_own_else_claude_codes(self):
        folder = tempfile.mkdtemp()
        saved = speedy.claude_settings
        try:
            speedy.claude_settings = lambda: {'picks': {'es': 'es-PR-VictorNeural', 'active': 'es'}}
            settings = speedy.Settings(folder)
            self.assertEqual(settings.picks['es'], 'es-PR-VictorNeural')
            settings.picks = {'en': 'en-US-AvaNeural', 'active': 'en'}
            self.assertEqual(speedy.Settings(folder).picks, {'en': 'en-US-AvaNeural', 'active': 'en'})
        finally:
            speedy.claude_settings = saved
            shutil.rmtree(folder, ignore_errors=True)


class Networks(unittest.TestCase):
    def test_links_as_claude_codes_menu_builds_them(self):
        self.assertEqual(speedy.social_link('github', '@corbaz'), 'https://github.com/corbaz')
        self.assertEqual(speedy.social_link('gmail', 'julio.corbaz@gmail.com'),
                         'https://mail.google.com/mail/u/?authuser=julio.corbaz@gmail.com')
        self.assertEqual(speedy.social_link('x', "a'; rm"), '')

    def test_accounts_in_the_networks_order_second_ones_numbered(self):
        found = speedy.linked_accounts({'x': 'yo', 'github': 'uno', 'github#2': 'dos', 'reddit': 'mal nombre'})
        self.assertEqual([(badge, user) for badge, _, _, user, _ in found], [('GH', 'uno'), ('GH2', 'dos'), ('X', 'yo')])


class Place(unittest.TestCase):
    @unittest.mock.patch.object(speedy, 'MAC', False)
    def test_folder_under_home_and_cut_from_the_left(self):
        self.assertEqual(speedy.folder_label('C:\\Users\\Ana\\code', 'C:\\Users\\Ana'), '~\\code')
        self.assertEqual(speedy.folder_label('D:/www/rocola-mp3', 'C:\\Users\\Ana'), 'D:\\www\\rocola-mp3')
        long = speedy.folder_label('D:\\' + 'a' * 60, 'C:\\x', 40)
        self.assertEqual((len(long), long[0], long[-3:]), (40, '…', 'aaa'))


class Models(unittest.TestCase):
    """What `agy models` prints: a line of talk, then `id<TAB>Name (Effort)` for each model at each effort."""
    LISTED = ('Fetching available models...\n'
              'gemini-4-neon-high\tGemini Neon (High)\n'
              'gemini-4-neon-xhigh\tGemini Neon (XHigh)\n'
              'gemini-pro-orchestrator-neon\tOrchestrator (Neon)\n'
              'claude-opus-5-5-low\tClaude Opus 5.5 (Low)\n'
              'claude-opus-5-5-high\tClaude Opus 5.5 (High)\n')

    def test_each_model_is_named_once_without_its_effort(self):
        self.assertEqual(speedy.model_names(self.LISTED), ['Gemini Neon', 'Orchestrator (Neon)', 'Claude Opus 5.5'])
        # Talk and errors are no models.
        self.assertEqual(speedy.model_names('Fetching available models...\nerror: not signed in\n'), [])
        # Nor is a line whose id or name is not plain: the name is written on the bar.
        self.assertEqual(speedy.model_names('bad id!\tName (High)\nok-1\tEvil\x1b[2J (High)\n\t\n'), [])
        self.assertEqual(speedy.model_names(''), [])

    def test_the_names_seen_are_kept_merged_and_read_back(self):
        with tempfile.TemporaryDirectory() as folder:
            # None is "never kept": an empty list would tell every model as new.
            self.assertIsNone(speedy.read_models(folder))
            self.assertTrue(speedy.keep_models(folder, ['Gemini Neon', 'Claude Opus 5.5']))
            self.assertEqual(speedy.read_models(folder), ['Gemini Neon', 'Claude Opus 5.5'])
            # What another host kept meanwhile stays: the names are added to the file's.
            self.assertTrue(speedy.keep_models(folder, ['Claude Opus 5.5', 'Claude Opus 5.6']))
            self.assertEqual(speedy.read_models(folder), ['Gemini Neon', 'Claude Opus 5.5', 'Claude Opus 5.6'])
            with open(os.path.join(folder, speedy.MODELS_FILE), 'w', encoding='utf-8') as file:
                file.write('{"not": "a list"}')
            self.assertIsNone(speedy.read_models(folder))
            with open(os.path.join(folder, speedy.MODELS_FILE), 'w', encoding='utf-8') as file:
                json.dump(['Gemini Neon', 7, 'Evil\x1b[2J'], file)
            self.assertEqual(speedy.read_models(folder), ['Gemini Neon'])
        # A folder that cannot be written says so.
        self.assertFalse(speedy.keep_models(os.path.join(folder, 'gone', 'deeper'), ['Gemini Neon']))

    def test_a_file_that_is_there_and_cannot_be_read_is_not_written_over(self):
        with tempfile.TemporaryDirectory() as folder:
            speedy.keep_models(folder, ['Gemini Neon', 'Claude Opus 5.5'])
            path = os.path.join(folder, speedy.MODELS_FILE)
            opened = open

            def held(file, mode='r', *more, **options):
                # Another program holds the file for a moment (an antivirus, a backup): it cannot be read.
                if file == path and 'r' in mode:
                    raise PermissionError(13, 'held', path)
                return opened(file, mode, *more, **options)
            with unittest.mock.patch('builtins.open', held):
                self.assertFalse(speedy.keep_models(folder, ['Claude Opus 5.6']))
            # The names it had are all there still.
            self.assertEqual(speedy.read_models(folder), ['Gemini Neon', 'Claude Opus 5.5'])
            self.assertEqual(os.listdir(folder), [speedy.MODELS_FILE])

    def test_the_note_names_three_models_at_most(self):
        self.assertEqual(speedy.new_models_note([]), '')
        self.assertEqual(speedy.new_models_note(['Claude Opus 5.6']),
                         'hay un modelo nuevo: Claude Opus 5.6. Está en el menú del modelo.')
        self.assertEqual(speedy.new_models_note(['Claude Opus 5.6', 'Claude Sonnet 5.6']),
                         'hay modelos nuevos: Claude Opus 5.6 · Claude Sonnet 5.6. Están en el menú del modelo.')
        self.assertEqual(speedy.new_models_note(['A', 'B', 'C', 'D', 'E']),
                         'hay modelos nuevos: A · B · C (+2 más). Están en el menú del modelo.')


class RepoPage(unittest.TestCase):
    """The repository's page on the web, by its remote."""

    def test_of_any_site_by_https_or_by_ssh_with_no_user_nor_key_and_nothing_a_shell_reads(self):
        for remote, page in (
                ('https://github.com/ana/fotos.git',
                 'https://github.com/ana/fotos'),
                ('https://ana:clave@github.com/ana/fotos.git',
                 'https://github.com/ana/fotos'),
                ('git@github.com:ana/fotos.git',
                 'https://github.com/ana/fotos'),
                ('ssh://git@ssh.github.com:443/ana/fotos.git',
                 'https://github.com/ana/fotos'),
                ('ssh://git@git.casa.com:2222/ana/fotos.git',
                 'https://git.casa.com/ana/fotos'),
                ('git@gitlab.com:grupo/equipo/fotos.git',
                 'https://gitlab.com/grupo/equipo/fotos'),
                ('http://git.casa.com:8080/ana/fotos/',
                 'http://git.casa.com:8080/ana/fotos'),
                ('git@ssh.dev.azure.com:v3/casa/Mi%20Proyecto/fotos',
                 'https://dev.azure.com/casa/Mi%20Proyecto/_git/fotos'),
                ('https://casa@dev.azure.com/casa/web/_git/fotos',
                 'https://dev.azure.com/casa/web/_git/fotos'),
                ("https://github.com/ana/x'; calc '.git",
                 'https://github.com/ana/x%27%3B%20calc%20%27'),
                ('https://github.com/ana/a’bñ.git',
                 'https://github.com/ana/a%E2%80%99b%C3%B1'),
        ):
            self.assertEqual(speedy.repo_page(remote), page)

    def test_a_folder_or_a_name_of_sshs_own_settings_has_none(self):
        for remote in ('', 'C:\\repos\\fotos.git', 'C:/repos/fotos', '\\\\casa\\repos\\fotos',
                       '/srv/fotos.git', '../fotos', 'file:///srv/fotos.git', 'casa:ana/fotos.git'):
            self.assertEqual(speedy.repo_page(remote), '')

    def test_the_remote_the_branch_follows_first_then_origin_then_any_other_with_a_page(self):
        folder = tempfile.mkdtemp()
        git = lambda *args: subprocess.run(['git', '-C', folder] + list(args), check=True, capture_output=True)
        try:
            # Git failing is not a repository with no page.
            self.assertIsNone(speedy.repo_page_in(folder))
            git('init', '-q', '-b', 'arreglo')
            self.assertEqual(speedy.repo_page_in(folder), '')
            git('remote', 'add', 'copia', '/srv/fotos.git')
            git('remote', 'add', 'eva', 'https://gitlab.com/eva/fotos.git')
            self.assertEqual(speedy.repo_page_in(folder), 'https://gitlab.com/eva/fotos')
            git('remote', 'add', 'origin', 'git@github.com:ana/fotos.git')
            self.assertEqual(speedy.repo_page_in(folder), 'https://github.com/ana/fotos')
            git('config', 'branch.arreglo.remote', 'eva')
            self.assertEqual(speedy.repo_page_in(folder), 'https://gitlab.com/eva/fotos')
            git('config', 'branch.arreglo.remote', 'copia')
            self.assertEqual(speedy.repo_page_in(folder), 'https://github.com/ana/fotos')
        finally:
            shutil.rmtree(folder, onerror=lambda work, path, _: (os.chmod(path, 0o700), work(path)))


if __name__ == '__main__':
    unittest.main()


class Dictation(unittest.TestCase):
    """🎙's states and words, with a script in place of listen.py that says what it says."""
    FAKE = '''import sys, time
control = sys.argv[2]
print('ready', flush=True)
print('partial 1 hol', flush=True)
print('text 1  hola mundo', flush=True)
while open(control, encoding='utf-8').read() != 'stop':
    time.sleep(0.02)
print('text 2  fin', flush=True)
print('done', flush=True)
'''

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        fake = os.path.join(self.folder.name, 'listen.py')
        with open(fake, 'w', encoding='utf-8') as file:
            file.write(self.FAKE)
        self.saved = (speedy.LISTEN, speedy.python, speedy.CONTROL_DIR)
        speedy.LISTEN, speedy.python = fake, lambda: sys.executable
        speedy.CONTROL_DIR = os.path.join(self.folder.name, 'control')
        self.states, self.heard, self.said, self.failed = [], [], [], []
        self.dictation = speedy.Dictation(lambda: self.states.append(self.dictation.state),
                                          lambda number, text: self.heard.append((number, text)),
                                          self.said.append, self.failed.append)

    def tearDown(self):
        self.dictation.close()
        speedy.LISTEN, speedy.python, speedy.CONTROL_DIR = self.saved
        self.folder.cleanup()

    def wait(self, found, seconds=10):
        end = time.monotonic() + seconds
        while not found() and time.monotonic() < end:
            time.sleep(0.02)

    def test_listens_writes_and_stops(self):
        self.dictation.start('es', 'JBL')
        self.wait(lambda: self.said)
        self.assertEqual(self.states[:2], ['loading', 'on'])
        self.assertEqual(self.heard, [(1, 'hol'), (1, None)])
        self.assertEqual(self.said, [' hola mundo'])
        control = self.dictation.control
        self.dictation.stop()
        self.wait(lambda: self.dictation.state == 'off')
        # The phrase under way is written out before it ends, and its control file goes.
        self.assertEqual(self.said, [' hola mundo', ' fin'])
        self.assertEqual(self.states[-1], 'off')
        self.assertFalse(os.path.exists(control))
        self.assertEqual(self.failed, [])

    def test_picking_another_microphone_while_on_restarts_with_it_and_keeps_what_was_heard(self):
        starts = []
        real = self.dictation.start
        self.dictation.start = lambda lang, mic='': (starts.append((lang, mic)), real(lang, mic))[1]
        self.dictation.start('es', 'JBL')
        self.wait(lambda: self.said)
        self.dictation.restart('es', 'G432')
        self.wait(lambda: len(starts) == 2 and self.dictation.state == 'on' and len(self.said) == 2)
        self.assertEqual(starts, [('es', 'JBL'), ('es', 'G432')])
        # The capture under way wrote out its phrase, and the dictation never showed off in between.
        self.assertEqual(self.said[:2], [' hola mundo', ' fin'])
        self.assertNotIn('off', self.states)
        self.assertEqual(self.dictation.state, 'on')
        self.dictation.stop()
        self.wait(lambda: self.dictation.state == 'off')

    def test_a_restart_asked_after_stop_starts_nothing(self):
        starts = []
        real = self.dictation.start
        self.dictation.start = lambda lang, mic='': (starts.append((lang, mic)), real(lang, mic))[1]
        self.dictation.start('es', 'JBL')
        self.wait(lambda: self.dictation.state == 'on')
        # The capture is held open (its stop word not written) until restart() was asked: no timing involved.
        real_halt = self.dictation.halt
        self.dictation.halt = lambda: None
        self.dictation.stop()
        self.dictation.restart('es', 'G432')
        self.assertEqual((starts, self.dictation.pending, self.dictation.state), ([('es', 'JBL')], None, 'on'))
        self.dictation.halt = real_halt
        self.dictation.halt()
        self.wait(lambda: self.dictation.state == 'off')
        self.assertEqual((starts, self.dictation.state), ([('es', 'JBL')], 'off'))
        # Off again for good: a later start and restart work as ever.
        self.dictation.restart('es', 'G432')
        self.assertEqual(starts[-1], ('es', 'G432'))
        self.wait(lambda: self.dictation.state == 'on')

    def test_a_start_clears_a_stop_that_never_reached_its_end(self):
        self.dictation.stopping = True
        self.dictation.start('es', 'JBL')
        self.assertFalse(self.dictation.stopping)
        self.wait(lambda: self.dictation.state == 'on')
        self.dictation.restart('es', 'G432')
        self.assertIsNotNone(self.dictation.pending)
        self.dictation.stop()
        self.wait(lambda: self.dictation.state == 'off')

    def test_restart_while_off_just_starts_and_stop_cancels_a_restart(self):
        starts = []
        real = self.dictation.start
        self.dictation.start = lambda lang, mic='': (starts.append((lang, mic)), real(lang, mic))[1]
        self.dictation.restart('es', 'JBL')
        self.assertEqual(starts, [('es', 'JBL')])
        self.wait(lambda: self.dictation.state == 'on')
        self.dictation.restart('es', 'G432')
        self.dictation.stop()
        self.wait(lambda: self.dictation.state == 'off')
        time.sleep(0.2)
        self.assertEqual(starts, [('es', 'JBL')])
        self.assertEqual(self.dictation.state, 'off')

    def test_microphone_named_by_its_device(self):
        self.assertEqual(speedy.mic_name('Auriculares con micrófono (2- JBL Tune 520BT)'), 'JBL Tune 520BT')
        self.assertEqual(speedy.mic_name('Micrófono (G432 Gaming Headset)'), 'G432 Gaming Headset')
        self.assertEqual(speedy.mic_name('Mezcla estéreo'), 'Mezcla estéreo')

    def test_microphone_picked_in_agys_folder(self):
        saved = speedy.claude_settings
        speedy.claude_settings = lambda: {'mic': 'Micrófono (G432 Gaming Headset)'}
        try:
            with tempfile.TemporaryDirectory() as folder:
                settings = speedy.Settings(folder)
                # Until picked here, the one Claude Code's speedy picked.
                self.assertEqual(settings.mic, 'Micrófono (G432 Gaming Headset)')
                settings.narrator = False
                settings.mic = ''
                self.assertEqual(speedy.Settings(folder).mic, '')
                self.assertFalse(speedy.Settings(folder).narrator)
        finally:
            speedy.claude_settings = saved
