"""Tests of the agy host's parts that need no window: python -m unittest discover -s plugins/speedy-code/agy"""
import json
import os
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import host  # noqa: E402


class Cells(unittest.TestCase):
    def test_emoji_and_selector_take_two(self):
        self.assertEqual(host.cells(' 📋 '), 4)
        self.assertEqual(host.cells(' 🖼️'), 3)
        self.assertEqual(host.cells(' ⚙️ '), 4)
        self.assertEqual(host.cells('▾ '), 2)


class Output(unittest.TestCase):
    def test_win32_input_mode_is_not_asked(self):
        out, _ = host.OutputFilter().feed('\x1b[?9001h\x1b[?1004hhola')
        self.assertEqual(out, '\x1b[?1004hhola')

    def test_agy_mouse_off_keeps_the_hosts(self):
        found = host.OutputFilter()
        found.feed('\x1b[?1002h\x1b[?1006h')
        self.assertTrue(found.wants_mouse())
        out, _ = found.feed('\x1b[?1002l\x1b[?1006l')
        self.assertEqual(out, '\x1b[?1002l')
        self.assertFalse(found.wants_mouse())

    def test_clear_and_alt_screen_ask_for_the_bar(self):
        self.assertTrue(host.OutputFilter().feed('\x1b[H\x1b[2J')[1])
        self.assertTrue(host.OutputFilter().feed('\x1b[?1049h')[1])
        self.assertFalse(host.OutputFilter().feed('\x1b[1;1Hhola\x1b[K')[1])

    def test_region_reset_is_dropped(self):
        out, again = host.OutputFilter().feed('a\x1b[rb\x1b[2;10rc')
        self.assertEqual(out, 'ab\x1b[2;10rc')
        self.assertTrue(again)

    def test_sequence_cut_between_reads_is_held(self):
        found = host.OutputFilter()
        self.assertEqual(found.feed('hola\x1b[?90')[0], 'hola')
        self.assertEqual(found.feed('01hchau')[0], 'chau')


class Input(unittest.TestCase):
    def test_mouse_and_keys_in_order(self):
        parts = list(host.InputSplitter().feed('ab\x1b[<0;5;30Mc'))
        self.assertEqual(parts[0], ('keys', 'ab'))
        self.assertEqual(parts[1][0], 'mouse')
        self.assertEqual(parts[1][1][:4], (0, 5, 30, True))
        self.assertEqual(parts[2], ('keys', 'c'))

    def test_report_cut_in_two(self):
        splitter = host.InputSplitter()
        self.assertEqual(list(splitter.feed('x\x1b[<0;5')), [('keys', 'x')])
        self.assertEqual(list(splitter.feed(';30m'))[0][1][:4], (0, 5, 30, False))


class Bar(unittest.TestCase):
    def test_centered_and_hit(self):
        placed, bars = host.lay_out(host.buttons({'model': {'display_name': 'Gemini'}}), 200)
        first, last = placed[0], placed[-1]
        self.assertEqual(last.key, 'exit')
        # As many cells free before it as after it.
        self.assertLessEqual(abs((first.start - 1) - (200 - (last.start + last.width - 1))), 1)
        self.assertIs(host.hit(placed, last.start), last)
        self.assertIsNone(host.hit(placed, 1))
        self.assertTrue(all(column < last.start for column in bars))

    def test_nerd_icons_as_in_claude_code(self):
        labels = {one.key: (one.label, one.color) for group in host.buttons({}, 'nerd') for one in group if one != '|'}
        self.assertEqual(labels['copy'], ('   ', '#74c0fc'))
        self.assertEqual(labels['texts'][0], ' ')
        self.assertEqual(labels['exit'][0], '  ')
        self.assertEqual(labels['shot'], (' \uf030\u00a0 ', '#ffa8a8'))
        self.assertEqual(host.cells(labels['copy'][0]), host.cells(' 📋 '))

    def test_narrator_buttons_follow_the_voice(self):
        def labels(**live):
            return {one.key: (one.label, one.color) for group in host.buttons({}, 'emoji', live)
                    for one in group if one != '|'}
        idle = labels(narrator=True, speech='idle', playable=False)
        self.assertEqual(idle['switch'], (' 🔊 ', '#51cf66'))
        # Nothing to read again yet: ⏵ in gray, as Claude Code's bar draws it.
        self.assertEqual(idle['play'], (' ⏵ ', host.UNPLAYABLE))
        self.assertEqual(labels(narrator=False, playable=True)['switch'], (' 🔇 ', '#868e96'))
        self.assertEqual(labels(playable=True)['play'], (' ⏵ ', '#51cf66'))
        self.assertEqual(labels(speech='thinking')['play'], (' ⧗ ', '#748ffc'))
        self.assertEqual(labels(speech='playing')['play'], (' ⏸\ufe0e ', '#ffd43b'))
        self.assertEqual(labels(speech='paused')['play'], (' ⏵ ', '#51cf66'))

    def test_shot_and_pen_wait_with_the_hourglass(self):
        waiting = {one.key: one.label for group in host.buttons({}, 'emoji', {'shooting': True, 'polishing': True})
                   for one in group if one != '|'}
        self.assertEqual((waiting['shot'], waiting['polish']), (' ⏳ ', ' ⏳ '))
        resting = {one.key: one.label for group in host.buttons({}) for one in group if one != '|'}
        self.assertEqual((resting['shot'], resting['polish']), (' 📸 ', ' 🖋\ufe0f '))
        # No button is left dim: every one does its work.
        self.assertFalse([one.key for group in host.buttons({}) for one in group
                          if one != '|' and one.color == host.DIM])

    def test_narrow_window_drops_groups(self):
        placed, _ = host.lay_out(host.buttons({}), 60)
        keys = {one.key for one in placed}
        self.assertIn('send', keys)
        self.assertNotIn('reload', keys)
        self.assertLessEqual(max(one.start + one.width for one in placed), 60)

    def test_model_effort_and_mode_from_state(self):
        state = {'model': {'display_name': 'Gemini 4 Neon (Medium)', 'effort': 'medium'}, 'cycle_mode': 'auto'}
        labels = {one.key: one.label for group in host.buttons(state) for one in group if one != '|'}
        self.assertEqual(labels['model'], ' Gemini 4 Neon ')
        self.assertEqual(labels['effort'], '· medium ▾ ')
        self.assertEqual(labels['mode'], ' auto ▾ ')

    def test_effort_read_from_the_models_name(self):
        labels = {one.key: one.label for group in host.buttons({'model': {'display_name': 'Gemini 4 Neon (High)'}})
                  for one in group if one != '|'}
        self.assertEqual(labels['model'], ' Gemini 4 Neon ')
        self.assertEqual(labels['effort'], '· high ▾ ')

    def test_draw_keeps_agys_cursor(self):
        placed, bars = host.lay_out(host.buttons({}), 120)
        text = host.draw(placed, bars, 30)
        self.assertTrue(text.startswith('\x1b7\x1b[30;1H'))
        self.assertTrue(text.endswith('\x1b8'))


class State(unittest.TestCase):
    LOG = ('I1208 16:17:11.980306     536 model_config_manager.go:379] Propagating selected model override to '
           'backend: label="Gemini 4 Neon (Medium)"\n'
           'I1208 16:17:13.438017     222 manager.go:1889] SetCycleMode called: auto\n')

    def test_model_and_mode_read_from_agys_log(self):
        reader = host.LogReader('')
        self.assertTrue(reader.feed(self.LOG))
        self.assertEqual(reader.state, {'model': {'display_name': 'Gemini 4 Neon (Medium)'}, 'cycle_mode': 'auto'})
        self.assertFalse(reader.feed('I1208 16:17:14.0 1 server.go:1] nothing of the bar\n'))
        # agy's default mode has no name in its log.
        self.assertTrue(reader.feed('I1208 16:17:18.511296       1 manager.go:1889] SetCycleMode called: \n'))
        self.assertEqual(reader.state['cycle_mode'], 'default')
        # The conversation agy shows, as it starts, opens a new one or resumes another.
        reader.feed('I1208 19:51:00.649566 385 conversation_manager.go:1604] Streaming conversation '
                    'b305c8d6-c81c-44e2-98f0-3c181dfd5a38\n')
        self.assertEqual(reader.state['conversation'], 'b305c8d6-c81c-44e2-98f0-3c181dfd5a38')

    def test_line_cut_between_reads_waits_for_its_end(self):
        reader = host.LogReader('')
        self.assertFalse(reader.feed(self.LOG[:60]))
        self.assertTrue(reader.feed(self.LOG[60:]))
        self.assertEqual(reader.state['model']['display_name'], 'Gemini 4 Neon (Medium)')

    def test_poll_follows_the_file_and_its_rewrite(self):
        with tempfile.TemporaryDirectory() as folder:
            reader = host.LogReader(os.path.join(folder, 'agy.log'))
            self.assertFalse(reader.poll())
            with open(reader.path, 'w', encoding='utf-8') as file:
                file.write(self.LOG)
            self.assertTrue(reader.poll())
            self.assertFalse(reader.poll())
            # Started again by 🔄: the file is written anew, shorter.
            with open(reader.path, 'w', encoding='utf-8') as file:
                file.write('I1208 1 manager.go:1889] SetCycleMode called: plan\n')
            self.assertTrue(reader.poll())
            self.assertEqual(reader.state['cycle_mode'], 'plan')

    def test_settings_start_agy_in_the_alternate_screen(self):
        self.assertEqual(json.loads(host.agy_settings()), {'altScreenMode': 'always'})


class Prompt(unittest.TestCase):
    RULE = '─' * 40

    def screen(self, *rows):
        mirror = host.Mirror(12, 40)
        mirror.feed('\x1b[H' + '\r\n'.join(rows))
        return mirror

    def test_gray_hint_is_an_empty_prompt(self):
        mirror = self.screen('agy', self.RULE, '\x1b[38;2;138;180;248m>\x1b[m \x1b[38;2;154;160;166mAuto mode: '
                             'edits (shift+tab to cycle)\x1b[m', self.RULE)
        self.assertEqual(mirror.draft(), '')

    def test_typed_lines_are_the_draft(self):
        mirror = self.screen(self.RULE, '\x1b[38;2;138;180;248m>\x1b[m linea uno', '  linea dos', self.RULE)
        self.assertEqual(mirror.draft(), 'linea uno\nlinea dos')

    def test_rows_agy_wrapped_are_one_line(self):
        # 40 columns, 38 for the text: agy wrapped at the last space that fit.
        mirror = self.screen(self.RULE, '> uno dos tres cuatro cinco seis siete', '  ocho nueve', '  diez', self.RULE)
        self.assertEqual(mirror.draft(), 'uno dos tres cuatro cinco seis siete ocho nueve\ndiez')
        # A word longer than the row is cut inside it.
        self.assertEqual(host.unwrap(['a' * 38, 'bc'], 38), 'a' * 38 + 'bc')

    def test_list_of_commands_under_the_prompt_is_not_it(self):
        mirror = self.screen(self.RULE, '> /', self.RULE, '> [38;2;138;180;248m/add-dir[m  Add a directory',
                             '  /agents', '', '  [38;2;154;160;166m↑/↓ Navigate[m')
        self.assertEqual(mirror.draft(), '/')
        self.assertTrue(mirror.panel_open())

    def test_list_of_conversations_under_an_empty_prompt_is_a_panel(self):
        mirror = self.screen(self.RULE, '> ', self.RULE, '  Conversations', '> una conversación',
                             'Keyboard: ↑/↓ Navigate  esc Go back')
        self.assertEqual(mirror.draft(), '')
        self.assertTrue(mirror.panel_open())
        self.assertFalse(self.screen(self.RULE, '> ', self.RULE).panel_open())

    def test_colored_command_is_text(self):
        mirror = self.screen(self.RULE, '> [38;2;138;180;248m/resume[m', self.RULE)
        self.assertEqual(mirror.draft(), '/resume')

    def test_no_prompt_shown_is_none(self):
        self.assertIsNone(self.screen('Conversations', '> una conversación', 'Keyboard: esc Go back').draft())

    def test_kitty_keyboard_sequences_leave_no_text(self):
        mirror = self.screen(self.RULE, '\x1b[>5u\x1b[?u\x1b[<1u\x1b[>4;2m\x1b[?2026$p> ', self.RULE)
        self.assertEqual(mirror.draft(), '')


class Menus(unittest.TestCase):
    def menu(self, rows, area=20, cols=120):
        menu = host.Menu('texts', 'Historial De Textos', host.TEXTS_COLOR, lambda width: rows(width))
        menu.lay_out(area, cols)
        return menu

    def test_framed_above_the_bar_and_rows_hit(self):
        picked = []
        menu = self.menu(lambda width: [host.Row([('uno', '#ffffff', False)], lambda: picked.append(1)),
                                        host.Row([]), host.Row([(host.TRASH, '#ff6b6b', True, True)], lambda: None)])
        # Three rows and the frame, ending on agy's last row, right above the bar.
        self.assertEqual((menu.top, menu.bottom), (16, 20))
        self.assertEqual(menu.hit(menu.left + 3, 17), 0)
        self.assertIsNone(menu.hit(menu.left + 3, 18))
        self.assertEqual(menu.hit(menu.left + 3, 19), 2)
        self.assertEqual(menu.hit(menu.left + 3, 15), 'outside')
        self.assertEqual(menu.hit(1, 17), 'outside')
        menu.move(1)
        self.assertEqual(menu.selected, 0)
        menu.move(1)
        self.assertEqual(menu.selected, 2)
        menu.move(1)
        self.assertEqual(menu.selected, 0)

    def test_each_drawn_row_is_as_wide_as_the_menu(self):
        import pyte
        menu = self.menu(lambda width: [host.Row([('01', '#63e6be', True), (' 10:31  ', '#868e96', False),
                                                  (host.text_line('largo ' * 40, width - 12), '#e9ecef', False)],
                                                 lambda: None),
                                        # pyte counts an emoji's cells as no terminal does: a row of text alone.
                                        host.Row([(' Borrar Historial ', '#ff6b6b', True, True)], lambda: None)])
        screen = pyte.Screen(120, 20)
        pyte.Stream(screen).feed(menu.draw())
        drawn = screen.display[menu.top - 1:menu.bottom]
        self.assertTrue(all(line[menu.left - 1] in '╭│╰' for line in drawn))
        self.assertTrue(all(line[menu.left + menu.width - 2] in '╮│╯' for line in drawn))
        self.assertIn('Historial De Textos', drawn[0])

    def test_text_on_one_line_cut_with_an_ellipsis(self):
        self.assertEqual(host.text_line('uno\ndos', 20), 'uno ⏎ dos')
        cut = host.text_line('abcdefghij', 6)
        self.assertEqual((cut, host.cells(cut)), ('abcde…', 6))

    def test_agys_rows_come_back_as_agy_left_them(self):
        import pyte
        mirror = host.Mirror(5, 30)
        mirror.feed('\x1b[H\x1b[1;38;2;138;180;248mazul\x1b[0m normal \x1b[41mfondo\x1b[0m\r\n> escrito')
        screen = pyte.Screen(30, 5)
        stream = pyte.Stream(screen)
        stream.feed('\x1b[H' + 'X' * 30 + '\r\n' + 'Y' * 30)
        stream.feed(mirror.paint(1, 2))
        self.assertEqual(screen.display[:2], mirror.screen.display[:2])
        self.assertEqual((screen.buffer[0][0].fg, screen.buffer[0][0].bold), ('8ab4f8', True))
        self.assertEqual(screen.buffer[0][12].bg, 'red')


class Popups(unittest.TestCase):
    """What the host does with what the popups say, with a script in place of each that says it."""
    FAKE = '''import sys, base64
said = {
    'copies.ps1': ['shown', '.', 'pick 5', 'paste 5', 'unpaste 5', 'delete 6', 'clear', 'info 5'],
    'shot.ps1': ['shot 48x32'],
    'view.ps1': ['shown', '.', 'saved ' + base64.b64encode('C:/fotos/captura.png'.encode()).decode(),
                 'info ' + base64.b64encode('C:/x/captura.png'.encode()).decode()],
}[sys.argv[1]]
for line in said:
    print(line, flush=True)
'''

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.fake = os.path.join(self.folder.name, 'fake.py')
        with open(self.fake, 'w', encoding='utf-8') as file:
            file.write(self.FAKE)
        os.makedirs(os.path.join(self.folder.name, 'images'))
        self.image = os.path.join(self.folder.name, 'images', '5.png')
        open(self.image, 'w').close()
        speedy = host.speedy
        self.saved = (speedy.script, speedy.read_history, speedy.CLIPBOARD_DIR, speedy.put_image,
                      speedy.clipboard_command, speedy.put_text, speedy.file_info, speedy.info_dialog)
        speedy.script = lambda name, sta=False: [sys.executable, self.fake, name]
        speedy.read_history = lambda folder=None: {'texts': [], 'images': [{'id': 5, 'file': 'images/5.png'}]}
        speedy.CLIPBOARD_DIR = self.folder.name
        self.put, self.commands, self.infos = [], [], []
        speedy.put_image = lambda path: self.put.append(path) or True
        speedy.clipboard_command = lambda *args: self.commands.append(args)

    def tearDown(self):
        speedy = host.speedy
        (speedy.script, speedy.read_history, speedy.CLIPBOARD_DIR, speedy.put_image, speedy.clipboard_command,
         speedy.put_text, speedy.file_info, speedy.info_dialog) = self.saved
        self.folder.cleanup()

    def host(self):
        one = object.__new__(host.Host)
        one.sent, one.notes = [], []
        one.send = one.sent.append
        one.say = one.notes.append
        one.flash = lambda key, note='': one.notes.append(note)
        one.refresh = lambda: None
        one.paste = lambda text: one.sent.append(('paste', text))
        one.signed, one.copies, one.previews, one.shooting = {}, None, [], False
        one.mirror = host.Mirror(6, 40)
        one.mirror.feed('\x1b[H' + '\r\n'.join(['─' * 40, '> ', '─' * 40]))
        return one

    def wait(self, found, seconds=5):
        end = time.monotonic() + seconds
        while not found() and time.monotonic() < end:
            time.sleep(0.02)

    def test_images_popup_pastes_forgets_and_shows_info(self):
        one = self.host()
        one.show_info = lambda path, brief=False: self.infos.append((path, brief))
        one.open_images()
        # A card pressed and a box checked: each goes into agy's prompt as 🖼️ pastes it.
        self.assertEqual(self.put, [self.image, self.image])
        self.assertEqual(one.sent, [host.PASTE, host.PASTE])
        self.assertEqual(self.commands, [('forget', 'images', '6'), ('clear', 'images')])
        self.assertIn('agy no deja sacar del prompt una imagen ya adjunta', one.notes)
        self.wait(lambda: self.infos)
        self.assertEqual(self.infos, [(self.image, False)])

    def test_capture_goes_into_the_prompt_and_its_preview_comes_up(self):
        one = self.host()
        one.show_info = lambda path, brief=False: self.infos.append((path, brief))
        one.take_shot()
        self.assertEqual(one.sent, [host.PASTE])
        self.assertIn('captura (48x32) copiada al portapapeles y adjunta al prompt', one.notes)
        self.assertIn('guardé la captura en C:/fotos/captura.png', one.notes)
        self.wait(lambda: self.infos)
        self.assertEqual(self.infos, [('C:/x/captura.png', True)])

    def test_info_copied_goes_into_the_prompt(self):
        speedy = host.speedy
        speedy.file_info = lambda path, brief=False: [('Nombre', '5.png'), ('Tamaño', '1 KB')]
        speedy.info_dialog = lambda path, rows, sign: 'copy'
        texts = []
        speedy.put_text = lambda text: texts.append(text) or True
        one = self.host()
        one.show_info(self.image)
        self.assertEqual(texts, ['Nombre: 5.png\nTamaño: 1 KB'])
        self.assertEqual(one.sent, [('paste', '\nNombre: 5.png\nTamaño: 1 KB\n')])


class Answers(unittest.TestCase):
    def test_mode_queries_answered_by_the_host_at_once(self):
        found = host.OutputFilter()
        out, _ = found.feed('a\x1b[?2026$p\x1b[?2027$p\x1b[?1004$pb')
        self.assertEqual(out, 'a\x1b[?1004$pb')
        self.assertEqual(''.join(found.answers), '\x1b[?2026;2$y\x1b[?2027;3$y')


if __name__ == '__main__':
    unittest.main()
