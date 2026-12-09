"""Tests of what speedy's buttons do for agy, apart from the window: python -m unittest test_speedy"""
import datetime
import json
import os
import sys
import tempfile
import time
import unittest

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

    def test_clips_newest_first_and_cleared(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ('b-26-12-08_10-00-00.mp3', 'a-26-12-09_10-00-00.mp3', 'a-26-12-09_10-00-00.txt'):
                open(os.path.join(folder, name), 'w').close()
            self.assertEqual([os.path.basename(path) for path in speedy.list_clips(folder)],
                             ['a-26-12-09_10-00-00.mp3', 'b-26-12-08_10-00-00.mp3'])
            speedy.clear_clips(folder)
            self.assertEqual(os.listdir(folder), [])

    def test_copied_row_says_when_and_lines(self):
        self.assertEqual(speedy.copied_meta('uno\ndos', '2026-12-04 10:31'), '10:31 · 2 líneas')
        self.assertEqual(speedy.copied_meta('uno', '2026-12-04 10:31'), '10:31')
        self.assertEqual(speedy.copied_number(0), '01')

    def test_what_the_capture_said(self):
        self.assertEqual(speedy.shot_said('shot 800x600\n'), ('shot', '800x600'))
        self.assertEqual(speedy.shot_said('none'), ('none', ''))
        self.assertEqual(speedy.shot_said('error sin pantalla'), ('error', 'sin pantalla'))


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


class Narrator(unittest.TestCase):
    """The voice's states, with a script in place of speak.ps1 and play.ps1 that says what they say."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.fake = os.path.join(self.folder.name, 'fake.py')
        with open(self.fake, 'w', encoding='utf-8') as file:
            file.write('import sys, time\nprint("voice x", flush=True)\ntime.sleep(float(sys.argv[1]))\n')
        self.saved = (speedy.script, speedy.narration_of, speedy.voice_now, speedy.AUDIO_DIR, speedy.CONTROL_DIR)
        self.length = '0.6'
        speedy.script = lambda name, sta=False: [sys.executable, self.fake, self.length]
        speedy.narration_of = lambda text, lang, mode='answer': 'dicho: ' + text
        speedy.voice_now = lambda: ('es', 'es-AR-ElenaNeural')
        speedy.AUDIO_DIR = os.path.join(self.folder.name, 'audio')
        speedy.CONTROL_DIR = os.path.join(self.folder.name, 'control')
        self.seen = []
        self.narrator = speedy.Narrator(lambda: self.seen.append(self.narrator.state), lambda note: None)

    def tearDown(self):
        self.narrator.stop()
        speedy.script, speedy.narration_of, speedy.voice_now, speedy.AUDIO_DIR, speedy.CONTROL_DIR = self.saved
        self.folder.cleanup()

    def wait_for(self, state, seconds=10):
        end = time.monotonic() + seconds
        while time.monotonic() < end and self.narrator.state != state:
            time.sleep(0.02)
        return self.narrator.state

    def test_reads_then_plays_then_ends(self):
        self.narrator.narrate('hola')
        self.assertEqual(self.narrator.source, 'answer')
        self.assertEqual(self.wait_for('playing'), 'playing')
        self.assertEqual(self.wait_for('idle'), 'idle')
        self.assertEqual(self.seen[0], 'thinking')
        self.assertIn('playing', self.seen)

    def test_pause_and_play_leave_their_word(self):
        self.length = '5'
        self.narrator.narrate('hola')
        self.wait_for('playing')
        self.narrator.pause()
        self.assertEqual(self.narrator.state, 'paused')
        with open(self.narrator.control, encoding='utf-8') as file:
            self.assertEqual(file.read(), 'pause')
        self.narrator.resume()
        with open(self.narrator.control, encoding='utf-8') as file:
            self.assertEqual(file.read(), 'play')
        self.narrator.stop()
        self.assertEqual((self.narrator.state, self.narrator.source), ('idle', ''))

    def test_a_new_narration_ends_the_one_before(self):
        self.length = '5'
        self.narrator.narrate('uno')
        self.wait_for('playing')
        first = self.narrator.process
        self.narrator.play_clip(os.path.join(self.folder.name, 'x.mp3'))
        self.assertIsNotNone(first.wait(5))
        self.assertEqual(self.narrator.source, os.path.join(self.folder.name, 'x.mp3'))
        self.assertEqual(self.wait_for('playing'), 'playing')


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
