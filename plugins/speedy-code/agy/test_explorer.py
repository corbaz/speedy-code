import base64
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import explorer  # noqa: E402
import speedy  # noqa: E402

ANSI = re.compile(r'\x1b\[[0-9;]*[A-Za-z]|\x1b[78]')
LEFT, HEIGHT, WIDTH = 101, 20, 44


def b64(text):
    return base64.b64encode(text.encode('utf-8')).decode('ascii')


def visible(drawn):
    """The painted rows: [(row, column, text)] with the escapes stripped."""
    rows = []
    for found in re.finditer(r'\x1b\[(\d+);(\d+)H([^\x1b]*(?:\x1b\[[0-9;]*m[^\x1b]*)*)', drawn):
        rows.append((int(found.group(1)), int(found.group(2)), ANSI.sub('', found.group(3))))
    return rows


class Fake:
    """A process of find_files.py that says canned lines."""

    def __init__(self, lines):
        self.stdout = io.BytesIO(''.join(line + '\n' for line in lines).encode('utf-8'))
        self.pid = 0

    def poll(self):
        return 0


class ExplorerTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='explorer-test-')
        self.cwd = os.path.join(self.root, 'proj')
        for folder in ('proj', 'proj\\sub', 'proj\\empty', 'other'):
            os.makedirs(os.path.join(self.root, folder))
        for name in ('proj\\readme.md', 'proj\\sub\\a.txt', 'proj\\sub\\b.pdf', 'other\\c.txt'):
            with open(os.path.join(self.root, name), 'w', encoding='utf-8') as file:
                file.write(name)
        self.changed = mock.Mock()
        real = explorer.read_folder
        down = explorer.key_of(self.root) + os.sep

        def read_folder(path):
            """The real folders, but the ones above the test's own show only the way down to it."""
            here = explorer.key_of(path).rstrip(os.sep) + os.sep
            if not (down.startswith(here) and down != here):
                return real(path)
            with mock.patch.object(explorer, 'EXPLORER_MOST', 10 ** 9):
                entries, left, error = real(path)
            way = down[len(here):].split(os.sep)[0]
            entries = [one for one in entries if os.path.normcase(one[0]) == way]
            return entries, left, error
        self.patches = [mock.patch.object(speedy, 'sign_env', return_value={}),
                        mock.patch.object(explorer, 'read_folder', read_folder)]
        for patch in self.patches:
            patch.start()
        self.ex = explorer.Explorer(self.cwd, self.changed)
        self.ex.draw(LEFT, HEIGHT, WIDTH)

    def tearDown(self):
        self.ex.close()
        for patch in self.patches:
            patch.stop()
        shutil.rmtree(self.root, ignore_errors=True)

    def path(self, *names):
        return os.path.join(self.root, *names)

    def many(self, count):
        """A folder of `count` files, navigated to."""
        many = os.path.join(self.root, 'many')
        os.makedirs(many)
        for number in range(count):
            open(os.path.join(many, 'f%03d.txt' % number), 'w').close()
        self.ex.forget(self.root)
        self.ex.navigate(many)
        return many

    def row_of(self, path):
        key = explorer.key_of(path)
        for index, row in enumerate(self.ex.rows()):
            if row['kind'] != 'note' and explorer.key_of(row['path']) == key:
                return row, 6 + index - self.ex.scroll
        raise AssertionError('no row for %s' % path)

    def press(self, path, col=8, button=0):
        _, y = self.row_of(path)
        self.ex.draw(LEFT, HEIGHT, WIDTH)
        return self.ex.click(LEFT + col, y, button)

    def texts(self):
        return [text for _, _, text in visible(self.ex.draw(LEFT, HEIGHT, WIDTH))]

    # ---- The tree

    def test_starts_with_the_chain_open_down_to_cwd_selected(self):
        rows = self.ex.rows()
        paths = [explorer.key_of(row['path']) for row in rows]
        self.assertEqual(paths[0], explorer.key_of(explorer.drive_of(self.cwd)))
        for part in explorer.chain_of(self.cwd, self.ex.drive):
            self.assertTrue(next(row for row in rows if explorer.key_of(row['path']) == explorer.key_of(part))['open'])
        self.assertEqual(self.ex.selected, self.cwd)
        text = '\n'.join(self.texts())
        here = next(line for line in text.split('\n') if line.lstrip().startswith('▾ proj'))
        self.assertIn('●', here)
        self.assertIn('⋯', here)
        self.assertIn('▸ sub', text)

    def test_folders_come_first_then_files_ignoring_case(self):
        with open(os.path.join(self.cwd, 'Alpha.txt'), 'w'):
            pass
        os.makedirs(os.path.join(self.cwd, 'Zed'))
        self.ex.forget(self.cwd)
        names = [row['name'] for row in self.ex.rows() if row['depth'] == len(explorer.chain_of(self.cwd, self.ex.drive))]
        self.assertEqual(names, ['empty', 'sub', 'Zed', 'Alpha.txt', 'readme.md'])

    def test_a_folder_shows_at_most_500_entries_and_says_how_many_more(self):
        many = self.many(503)
        notes = [row['name'] for row in self.ex.rows() if row['kind'] == 'note']
        self.assertEqual(notes, ['… 3 más'])
        files = [row for row in self.ex.rows() if row['kind'] == 'file' and os.path.dirname(row['path']) == many]
        self.assertEqual(len(files), explorer.EXPLORER_MOST)

    def test_an_empty_folder_says_so(self):
        self.ex.navigate(self.path('proj', 'empty'))
        self.assertTrue(any(row['kind'] == 'note' and row['name'] == 'vacía' for row in self.ex.rows()))

    def test_draw_paints_every_row_at_the_left_column_within_the_width(self):
        drawn = self.ex.draw(LEFT, HEIGHT, WIDTH)
        self.assertTrue(drawn.startswith('\x1b7') and drawn.endswith('\x1b8'))
        rows = visible(drawn)
        self.assertEqual([row for row, _, _ in rows], list(range(1, HEIGHT + 1)))
        for _, column, text in rows:
            self.assertEqual(column, LEFT)
            self.assertEqual(explorer.cells(text), WIDTH)

    def test_draw_head_has_title_disks_path_field_and_rule(self):
        rows = [text for _, _, text in visible(self.ex.draw(LEFT, HEIGHT, WIDTH))]
        self.assertIn('Explorador', rows[0])
        self.assertTrue(rows[0].rstrip().endswith('✕'))
        self.assertIn(' %s ' % explorer.drive_label(self.ex.drive), rows[1])
        self.assertIn('⊟', rows[1])
        self.assertIn('↗', rows[1])
        self.assertIn('proj', rows[2])
        self.assertIn('›', rows[2])
        self.assertIn('🔍', rows[3])
        self.assertIn('filtrar *.pdf o pegar una ruta', rows[3])
        self.assertTrue(rows[4].startswith('──'))

    def test_long_paths_are_cut_from_the_left_with_an_ellipsis(self):
        deep = self.root
        for name in ('uno-largo', 'dos-largo', 'tres-largo', 'cuatro-largo', 'proyecto-final'):
            deep = os.path.join(deep, name)
        os.makedirs(deep)
        self.ex.navigate(deep)
        row = self.texts()[2]
        self.assertIn('…', row)
        self.assertTrue(row.rstrip().endswith('proyecto-final'))

    def test_draw_in_a_tiny_panel_still_fills_it(self):
        drawn = self.ex.draw(LEFT, 3, WIDTH)
        self.assertEqual(len(visible(drawn)), 3)

    # ---- The mouse

    def test_a_click_on_the_arrow_opens_and_closes_a_folder(self):
        sub = self.path('proj', 'sub')
        depth = self.row_of(sub)[0]['depth']
        self.assertFalse(self.row_of(sub)[0]['open'])
        self.assertIsNone(self.press(sub, col=2 * depth))
        self.assertTrue(self.row_of(sub)[0]['open'])
        self.assertIn('a.txt', '\n'.join(self.texts()))
        self.press(sub, col=2 * depth)
        self.assertFalse(self.row_of(sub)[0]['open'])

    def test_a_click_on_a_name_selects_and_a_double_click_on_a_folder_opens_it(self):
        sub = self.path('proj', 'sub')
        self.assertIsNone(self.press(sub, col=12))
        self.assertEqual(self.ex.selected, sub)
        self.assertFalse(self.row_of(sub)[0]['open'])
        self.assertIsNone(self.press(sub, col=12))
        self.assertTrue(self.row_of(sub)[0]['open'])

    def test_a_double_click_on_a_file_views_it(self):
        readme = self.path('proj', 'readme.md')
        self.assertIsNone(self.press(readme, col=12))
        self.assertEqual(self.press(readme, col=12), ('view', readme, None))

    def test_two_slow_clicks_are_not_a_double_click(self):
        readme = self.path('proj', 'readme.md')
        self.press(readme, col=12)
        self.ex.last_press = (time.monotonic() - 2, explorer.key_of(readme))
        self.assertIsNone(self.press(readme, col=12))

    def test_a_right_click_asks_for_the_row_menu(self):
        readme = self.path('proj', 'readme.md')
        self.assertEqual(self.press(readme, col=12, button=2), ('tools', readme))
        self.assertEqual(self.ex.selected, readme)

    def test_a_click_on_the_dots_of_the_selected_row_asks_for_the_menu(self):
        self.assertEqual(self.press(self.cwd, col=WIDTH - 2), ('tools', self.cwd))
        readme = self.path('proj', 'readme.md')
        self.press(readme, col=12)
        self.ex.last_press = (0.0, None)
        self.assertIsNone(self.press(readme, col=WIDTH - 20))
        self.assertEqual(self.press(readme, col=WIDTH - 1), ('tools', readme))

    def test_the_close_mark_closes(self):
        self.assertEqual(self.ex.click(LEFT + WIDTH - 2, 1, 0), ('close',))
        self.assertIsNone(self.ex.click(LEFT + 3, 1, 0))

    def test_the_open_arrow_reveals_the_folder_shown(self):
        tab = next(one for one in self.ex.tabs(WIDTH) if one[2] == 'reveal')
        self.assertEqual(self.ex.click(LEFT + tab[0] + 1, 2, 0), ('reveal', self.cwd))
        self.ex.selected = self.path('proj', 'readme.md')
        self.assertEqual(self.ex.click(LEFT + tab[0] + 1, 2, 0), ('reveal', self.cwd))

    def test_collapse_all_leaves_the_disk(self):
        tab = next(one for one in self.ex.tabs(WIDTH) if one[2] == 'collapse')
        self.assertIsNone(self.ex.click(LEFT + tab[0] + 1, 2, 0))
        rows = self.ex.rows()
        self.assertEqual(rows[0]['path'], self.ex.drive)
        self.assertNotIn('proj', [row['name'] for row in rows])
        self.assertEqual(self.ex.selected, self.ex.drive)

    def test_a_click_on_a_crumb_goes_to_that_folder(self):
        items, cut = self.ex.crumbs(WIDTH)
        at = 1 + (4 if cut else 0)
        for text, path in items:
            if os.path.basename(self.root) == text:
                break
            at += explorer.cells(text) + 3
        self.assertIsNone(self.ex.click(LEFT + at + 1, 3, 0))
        self.assertEqual(self.ex.selected, self.root)
        self.assertTrue(self.row_of(self.root)[0]['open'])

    def test_the_wheel_scrolls_the_tree(self):
        self.many(60)
        self.ex.draw(LEFT, HEIGHT, WIDTH)
        before = self.ex.scroll
        self.assertIsNone(self.ex.click(LEFT + 5, 10, 65))
        self.assertEqual(self.ex.scroll, before + explorer.WHEEL_STEP)
        self.ex.click(LEFT + 5, 10, 64)
        self.assertEqual(self.ex.scroll, before)
        for _ in range(100):
            self.ex.click(LEFT + 5, 10, 65)
        self.assertEqual(self.ex.scroll, len(self.ex.rows()) - (HEIGHT - explorer.HEAD_ROWS))
        for _ in range(100):
            self.ex.click(LEFT + 5, 10, 64)
        self.assertEqual(self.ex.scroll, 0)

    def test_the_selection_is_scrolled_into_view(self):
        self.many(60)
        self.assertIn('many', ''.join(self.texts()))

    def test_clicks_outside_the_panel_do_nothing(self):
        self.assertIsNone(self.ex.click(LEFT - 1, 10, 0))
        self.assertIsNone(self.ex.click(LEFT, HEIGHT + 1, 0))

    # ---- The field

    def test_a_click_on_the_field_gives_it_the_keyboard_and_another_takes_it_back(self):
        self.assertFalse(self.ex.focused)
        self.assertIsNone(self.ex.click(LEFT + 10, 4, 0))
        self.assertTrue(self.ex.focused)
        self.ex.click(LEFT + 10, 8, 0)
        self.assertFalse(self.ex.focused)

    def test_keys_go_nowhere_when_the_field_is_not_focused(self):
        self.ex.key('x')
        self.assertEqual(self.ex.text, '')

    def test_typing_edits_the_field(self):
        self.ex.focused = True
        for key in ('a', 'b', 'c', '\x7f'):
            self.ex.key(key)
        self.ex.key('d e\r\n')
        self.assertEqual(self.ex.text, 'abd e')
        self.assertIn('abd e', self.texts()[3])
        self.ex.key('\x1b[D')
        self.assertEqual(self.ex.text, 'abd e')

    def test_esc_unfocuses_and_clears_an_empty_field(self):
        self.ex.focused = True
        self.ex.key('\x1b')
        self.assertFalse(self.ex.focused)

    def test_enter_with_a_folder_path_goes_there(self):
        sub = self.path('proj', 'sub')
        self.ex.focused = True
        self.ex.key(sub.replace('\\', '/'))
        self.ex.key('\r')
        self.assertEqual(self.ex.selected, sub)
        self.assertTrue(self.row_of(sub)[0]['open'])
        self.assertIsNone(self.ex.filter)
        self.assertIn('a.txt', '\n'.join(self.texts()))

    def test_enter_with_a_file_path_selects_the_file_in_its_open_folder(self):
        target = self.path('other', 'c.txt')
        self.ex.focused = True
        self.ex.key(target)
        self.ex.key('\r')
        self.assertEqual(self.ex.selected, target)
        self.assertTrue(self.row_of(self.path('other'))[0]['open'])

    # ---- The filter

    def search(self, text, lines):
        spawned = []

        def spawn(argv, env=None, stdin=False):
            spawned.append((argv, env))
            return Fake(lines)
        with mock.patch.object(speedy, 'spawn', spawn):
            self.ex.focused = True
            self.ex.key(text)
            self.ex.key('\r')
            self.ex.thread.join(5)
        return spawned

    def found(self, *paths, done=True, cut=False):
        first = {'paths': [path.replace('\\', '/') for path in paths], 'seen': 99}
        last = {'paths': [], 'seen': 100, 'done': True, 'cut': cut}
        return [json.dumps(first)] + ([json.dumps(last)] if done else [])

    def test_a_filter_shows_only_what_was_found_and_the_folders_down_to_it(self):
        lines = self.found(self.path('proj', 'sub', 'a.txt'), self.path('other', 'c.txt'))
        spawned = self.search('*.txt', lines)
        argv, env = spawned[0]
        self.assertTrue(argv[-1].endswith('find_files.py'))
        self.assertEqual((env['SPEEDY_ROOT'], env['SPEEDY_FIRST'], env['SPEEDY_PATTERN'], env['SPEEDY_MOST']),
                         (self.ex.drive, self.cwd, '*.txt', '50000'))
        names = [row['name'] for row in self.ex.rows()]
        self.assertIn('a.txt', names)
        self.assertIn('c.txt', names)
        self.assertNotIn('b.pdf', names)
        self.assertNotIn('readme.md', names)
        self.assertEqual(names[0], explorer.drive_label(self.ex.drive))
        text = '\n'.join(self.texts())
        self.assertIn('2 encontrados', text)
        self.assertIn('×', self.texts()[3])
        self.changed.assert_called()

    def test_the_rule_says_the_filter_is_searching_and_when_it_was_cut(self):
        self.search('*.txt', self.found(self.path('other', 'c.txt'), done=False))
        self.ex.filter['done'] = False
        self.assertIn('buscando… 1', self.texts()[4])
        self.ex.filter.update(done=True, cut=True)
        self.assertIn('1 encontrados + cortado', self.texts()[4])

    def test_a_double_click_on_a_found_file_views_it_among_the_found(self):
        a = self.path('proj', 'sub', 'a.txt')
        c = self.path('other', 'c.txt')
        self.search('*.txt', self.found(a, c))
        self.assertIsNone(self.press(a, col=12))
        self.assertEqual(self.press(a, col=12), ('view', a, [c, a]))

    def test_a_found_folder_shows_closed_and_opens_with_all_it_holds(self):
        sub = self.path('proj', 'sub')
        self.search('sub/', self.found(sub + '\\'))
        row = self.row_of(sub)[0]
        self.assertFalse(row['open'])
        self.press(sub, col=2 * row['depth'])
        self.assertIn('b.pdf', [one['name'] for one in self.ex.rows()])

    def test_the_cross_clears_the_filter(self):
        self.search('*.txt', self.found(self.path('other', 'c.txt')))
        self.assertIsNone(self.ex.click(LEFT + WIDTH - 2, 4, 0))
        self.assertIsNone(self.ex.filter)
        self.assertEqual(self.ex.text, '')
        self.assertIn('readme.md', [row['name'] for row in self.ex.rows()])

    def test_a_new_filter_and_close_kill_the_previous_search(self):
        killed = []
        with mock.patch.object(speedy, 'kill', killed.append):
            self.search('*.txt', self.found(self.path('other', 'c.txt')))
            first = self.ex.process
            self.search('*.pdf', self.found(self.path('proj', 'sub', 'b.pdf')))
            self.assertIn(first, killed)
            second = self.ex.process
            self.ex.close()
            self.assertIn(second, killed)

    def test_nothing_found_says_so(self):
        self.search('*.zzz', self.found())
        self.assertIn('(nada coincide)', '\n'.join(self.texts()))

    # ---- The row menu

    def test_the_menu_of_a_file(self):
        rows = self.ex.tool_rows(self.path('proj', 'readme.md'))
        self.assertEqual([(tool, label, on) for tool, _, _, label, on in rows], [
            ('open', 'Abrir archivo', True), ('copy', 'Copiar archivo', True), ('path', 'Copiar path', True),
            ('rename', 'Renombrar archivo', True), ('trash', 'Borrar archivo', True),
            ('info', 'Info del archivo', True)])
        self.assertEqual([one[1] for one in rows], ['📂', '📋', '🔗', '✏', '🗑', 'ℹ'])
        self.assertEqual(rows[0][2], '#ffd43b')

    def test_the_menu_of_a_folder_has_paste_grey_until_something_was_copied(self):
        rows = self.ex.tool_rows(self.cwd)
        self.assertEqual([one[0] for one in rows],
                         ['mkdir', 'copy', 'paste', 'path', 'rename', 'trash', 'work', 'info'])
        paste = next(one for one in rows if one[0] == 'paste')
        self.assertFalse(paste[4])
        self.assertEqual(next(one for one in rows if one[0] == 'work')[3], 'Cambiar espacio de trabajo')
        self.assertEqual(next(one for one in rows if one[0] == 'info')[3], 'Info de la carpeta')
        self.ex.clip = (self.path('proj', 'readme.md'), 'file')
        paste = next(one for one in self.ex.tool_rows(self.cwd) if one[0] == 'paste')
        self.assertEqual(paste[3:], ('Pegar archivo', True))

    def test_the_menu_of_a_disk_greys_copy_rename_and_trash(self):
        rows = self.ex.tool_rows(self.ex.drive)
        off = [one[0] for one in rows if not one[4]]
        self.assertEqual(off, ['copy', 'paste', 'rename', 'trash'])
        self.assertEqual(next(one for one in rows if one[0] == 'info')[3], 'Info del disco')

    # ---- The tools

    def dialogs(self, answers, other=None):
        """Patches speedy.run: dialog.ps1 answers by mode; any other script goes to `other`."""
        calls = []

        def run(argv, env=None, data=None, timeout=None):
            if argv[-1].endswith('dialog.ps1'):
                calls.append(dict(env))
                return answers[env['SPEEDY_MODE']] + '\r\n' if env['SPEEDY_MODE'] in answers else 'cancel\r\n'
            calls.append(dict(env or {}, script=argv[-1]))
            return other(argv, env) if other else ''
        patch = mock.patch.object(speedy, 'run', run)
        patch.start()
        self.addCleanup(patch.stop)
        return calls

    def test_simple_tools_come_back_as_actions(self):
        readme = self.path('proj', 'readme.md')
        self.assertEqual(self.ex.run_tool('path', readme), ('path', readme))
        self.assertEqual(self.ex.run_tool('info', readme), ('info', readme))
        self.assertEqual(self.ex.run_tool('open', readme), ('view', readme, None))
        self.assertEqual(self.ex.run_tool('work', self.cwd), ('workspace', self.cwd))
        self.assertIsNone(self.ex.run_tool('work', readme))

    def test_open_on_a_folder_opens_and_selects_it_without_an_action(self):
        sub = self.path('proj', 'sub')
        self.assertIsNone(self.ex.run_tool('open', sub))
        self.assertEqual(self.ex.selected, sub)
        self.assertTrue(self.row_of(sub)[0]['open'])

    def test_the_tools_that_write_refuse_a_disk(self):
        for tool in ('copy', 'rename', 'trash'):
            self.assertEqual(self.ex.run_tool(tool, self.ex.drive), ('say', explorer.DISK_SAID))

    def test_mkdir_asks_and_makes_the_folder(self):
        calls = self.dialogs({'mkdir': 'mkdir ' + b64('Nueva ñ')})
        self.changed.reset_mock()
        self.assertIsNone(self.ex.run_tool('mkdir', self.cwd))
        new = self.path('proj', 'Nueva ñ')
        self.assertTrue(os.path.isdir(new))
        self.assertEqual((calls[0]['SPEEDY_MODE'], calls[0]['SPEEDY_FILE']), ('mkdir', self.cwd))
        self.assertEqual(self.ex.selected, new)
        self.changed.assert_called()
        self.assertIn('Nueva ñ', [row['name'] for row in self.ex.rows()])

    def test_mkdir_cancelled_or_with_a_bad_name_makes_nothing(self):
        self.dialogs({'mkdir': 'cancel'})
        self.assertIsNone(self.ex.run_tool('mkdir', self.cwd))
        self.dialogs({'mkdir': 'mkdir ' + b64('a/b')})
        self.assertIsNone(self.ex.run_tool('mkdir', self.cwd))
        self.assertEqual(sorted(os.listdir(self.cwd)), ['empty', 'readme.md', 'sub'])

    def test_rename_a_file_in_its_folder(self):
        readme = self.path('proj', 'readme.md')
        calls = self.dialogs({'rename': 'rename ' + b64('leeme.md')})
        self.assertIsNone(self.ex.run_tool('rename', readme))
        self.assertEqual((calls[0]['SPEEDY_MODE'], calls[0]['SPEEDY_KIND']), ('rename', 'file'))
        self.assertFalse(os.path.exists(readme))
        self.assertTrue(os.path.exists(self.path('proj', 'leeme.md')))
        self.assertIn('leeme.md', [row['name'] for row in self.ex.rows()])

    def test_rename_a_folder_keeps_it_apart_from_a_name_in_use(self):
        calls = self.dialogs({'rename': 'rename ' + b64('empty')})
        self.assertEqual(self.ex.run_tool('rename', self.path('proj', 'sub')),
                         ('say', 'ya hay un empty en esa carpeta'))
        self.assertEqual(calls[0]['SPEEDY_KIND'], 'dir')
        self.assertTrue(os.path.isdir(self.path('proj', 'sub')))

    def test_trash_sends_to_the_recycle_bin_once_confirmed(self):
        readme = self.path('proj', 'readme.md')
        sent = []

        def bin_it(argv, env):
            sent.append((argv[-1], env['SPEEDY_FILE']))
            os.remove(env['SPEEDY_FILE'])
            return ''
        calls = self.dialogs({'delete': 'delete'}, other=bin_it)
        self.assertIsNone(self.ex.run_tool('trash', readme))
        self.assertEqual(calls[0]['SPEEDY_MODE'], 'delete')
        self.assertIn('DeleteFile', sent[0][0])
        self.assertIn('SendToRecycleBin', sent[0][0])
        self.assertEqual(sent[0][1], readme)
        self.assertNotIn('readme.md', [row['name'] for row in self.ex.rows()])

    def test_trash_cancelled_deletes_nothing_and_a_failed_one_says_so(self):
        readme = self.path('proj', 'readme.md')
        sent = []
        self.dialogs({'delete': 'cancel'}, other=lambda argv, env: sent.append(1))
        self.assertIsNone(self.ex.run_tool('trash', readme))
        self.assertEqual(sent, [])
        self.dialogs({'delete': 'delete'})
        self.assertEqual(self.ex.run_tool('trash', readme), ('say', 'no pude borrar readme.md'))
        self.assertTrue(os.path.exists(readme))

    def test_trash_a_folder_uses_the_directory_call_and_selects_its_parent(self):
        sub = self.path('proj', 'sub')
        scripts = []

        def bin_it(argv, env):
            scripts.append(argv[-1])
            shutil.rmtree(env['SPEEDY_FILE'])
            return ''
        self.dialogs({'delete': 'delete'}, other=bin_it)
        self.ex.selected = sub
        self.assertIsNone(self.ex.run_tool('trash', sub))
        self.assertIn('DeleteDirectory', scripts[0])
        self.assertEqual(self.ex.selected, self.cwd)

    def test_copy_puts_the_file_on_the_clipboard_and_mentions_it(self):
        readme = self.path('proj', 'readme.md')
        calls = self.dialogs({}, other=lambda argv, env: 'copied\r\n')
        self.assertEqual(self.ex.run_tool('copy', readme), ('mention', readme))
        self.assertIn('SetFileDropList', calls[0]['script'])
        self.assertEqual(calls[0]['SPEEDY_FILE'], readme)
        self.assertEqual(self.ex.clip, (readme, 'file'))

    def test_a_copy_the_clipboard_refused_says_so(self):
        self.dialogs({})
        self.assertEqual(self.ex.run_tool('copy', self.path('proj', 'readme.md')), ('say', 'no pude copiar readme.md'))

    def test_paste_copies_what_was_copied_into_the_folder(self):
        source = self.path('proj', 'readme.md')
        other = self.path('other')
        self.dialogs({'paste': 'copy'}, other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', source)
        self.assertIsNone(self.ex.run_tool('paste', other))
        self.assertTrue(os.path.exists(os.path.join(other, 'readme.md')))
        self.assertTrue(os.path.exists(source))
        self.assertEqual(self.ex.selected, os.path.join(other, 'readme.md'))
        self.assertIsNotNone(self.ex.clip)

    def test_paste_moves_and_forgets_what_was_taken(self):
        source = self.path('proj', 'sub')
        other = self.path('other')
        calls = self.dialogs({'paste': 'move'}, other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', source)
        self.assertIsNone(self.ex.run_tool('paste', other))
        self.assertTrue(os.path.exists(os.path.join(other, 'sub', 'a.txt')))
        self.assertFalse(os.path.exists(source))
        self.assertIsNone(self.ex.clip)
        paste = next(call for call in calls if call.get('SPEEDY_MODE') == 'paste')
        self.assertEqual((paste['SPEEDY_FILE'], paste['SPEEDY_TARGET']), (source, other))

    def test_paste_a_folder_copies_all_it_holds(self):
        source = self.path('proj', 'sub')
        self.dialogs({'paste': 'copy'}, other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', source)
        self.ex.run_tool('paste', self.path('other'))
        self.assertTrue(os.path.exists(self.path('other', 'sub', 'b.pdf')))

    def test_paste_where_the_name_is_taken_asks_a_new_one(self):
        source = self.path('proj', 'sub', 'a.txt')
        target = self.path('other')
        open(os.path.join(target, 'a.txt'), 'w').close()
        calls = self.dialogs({'paste': 'copy', 'rename': 'rename ' + b64('a (2).txt')}, other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', source)
        self.assertIsNone(self.ex.run_tool('paste', target))
        rename = next(call for call in calls if call.get('SPEEDY_MODE') == 'rename')
        self.assertEqual((rename['SPEEDY_TARGET'], rename['SPEEDY_NAME']), (target, 'a (2).txt'))
        self.assertTrue(os.path.exists(os.path.join(target, 'a (2).txt')))

    def test_paste_into_the_same_folder_asks_a_name_and_only_copies(self):
        source = self.path('proj', 'readme.md')
        calls = self.dialogs({'paste': 'move', 'rename': 'rename ' + b64('readme (2).md')},
                             other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', source)
        self.assertIsNone(self.ex.run_tool('paste', self.cwd))
        paste = next(call for call in calls if call.get('SPEEDY_MODE') == 'paste')
        self.assertEqual(paste['SPEEDY_ONLY'], 'copy')
        self.assertTrue(os.path.exists(source))
        self.assertFalse(os.path.exists(self.path('proj', 'readme (2).md')))

    def test_paste_a_folder_into_itself_is_refused_and_paste_with_nothing_says_so(self):
        self.assertEqual(self.ex.run_tool('paste', self.cwd)[0], 'say')
        self.dialogs({}, other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', self.cwd)
        self.assertEqual(self.ex.run_tool('paste', self.path('proj', 'sub')),
                         ('say', 'proj no puede ir dentro de sí misma'))

    def test_mark_viewed_turns_the_file_green(self):
        readme = self.path('proj', 'readme.md')
        self.assertNotIn('38;2;81;207;102m', self.ex.draw(LEFT, HEIGHT, WIDTH))
        self.ex.mark_viewed(readme)
        self.assertIn('38;2;81;207;102m', self.ex.draw(LEFT, HEIGHT, WIDTH))
        self.changed.assert_called()

    def test_the_toolkit_helpers(self):
        self.assertEqual(explorer.panel_width(100), 44)
        self.assertEqual(explorer.panel_width(200), 60)
        self.assertEqual(explorer.free_name('informe.txt', False, {'informe (2).txt'}), 'informe (3).txt')
        self.assertEqual(explorer.free_name('fotos', True, set()), 'fotos (2)')
        self.assertEqual(explorer.cells('📂 a'), 4)
        self.assertEqual(explorer.fit('abcdef', 4), 'abc…')


if __name__ == '__main__':
    unittest.main()
