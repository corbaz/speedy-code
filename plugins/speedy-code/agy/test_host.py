"""Tests of the agy host's parts that need no window: python -m unittest discover -s plugins/speedy-code/agy"""
import json
import os
import sys
import tempfile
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
        # A pending button stays dim whatever its glyph.
        self.assertEqual(labels['shot'], ('   ', host.DIM))
        self.assertEqual(host.cells(labels['copy'][0]), host.cells(' 📋 '))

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


class Answers(unittest.TestCase):
    def test_mode_queries_answered_by_the_host_at_once(self):
        found = host.OutputFilter()
        out, _ = found.feed('a\x1b[?2026$p\x1b[?2027$p\x1b[?1004$pb')
        self.assertEqual(out, 'a\x1b[?1004$pb')
        self.assertEqual(''.join(found.answers), '\x1b[?2026;2$y\x1b[?2027;3$y')


if __name__ == '__main__':
    unittest.main()
