"""Tests of the agy host's parts that need no window: python -m unittest discover -s plugins/speedy-code/agy"""
import base64
import json
import re
import os
import shutil
import sys
import tempfile
import threading
import time
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import host  # noqa: E402
import speedy  # noqa: E402


def setUpModule():
    """A host run here keeps its control files (the one its popups follow the person by) in a folder of the tests'."""
    folder = tempfile.TemporaryDirectory(prefix='speedy-host-', ignore_cleanup_errors=True)
    unittest.addModuleCleanup(folder.cleanup)
    for patch in (mock.patch.object(speedy, 'CONTROL_DIR', folder.name), mock.patch.dict(os.environ)):
        patch.start()
        unittest.addModuleCleanup(patch.stop)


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

    def test_agy_done_with_the_focus_leaves_it_told_to_the_host(self):
        found = host.OutputFilter()
        self.assertFalse(found.focus)
        self.assertEqual(found.feed('\x1b[?1004;1002h')[0], '\x1b[?1004;1002h')
        self.assertTrue(found.focus)
        self.assertEqual(found.feed('\x1b[?1004l\x1b[?1002;1004l')[0], '\x1b[?1002l')
        self.assertFalse(found.focus)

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

    def test_narrow_window_drops_groups(self):
        placed, _ = host.lay_out(host.buttons({}), 60)
        keys = {one.key for one in placed}
        self.assertIn('send', keys)
        self.assertNotIn('reload', keys)
        self.assertLessEqual(max(one.start + one.width for one in placed), 60)

    def test_groups_are_dropped_by_name(self):
        live = {'socials': True, 'place': '~', 'branch': 'main'}
        groups = host.buttons({}, 'emoji', live)
        # Each name dropped is a group's first button.
        self.assertTrue(set(host.DROP_ORDER) <= {host.group_key(group) for group in groups})
        # A window one cell short of the whole bar moves the voice only, to ⋯ (set before 🧹), as Claude Code's bar.
        whole = sum(1 if one == '|' else one.width for group in groups for one in group)
        placed, _ = host.lay_out(host.buttons({}, 'emoji', live), whole)
        keys = [one.key for one in placed]
        self.assertNotIn('voice', keys)
        self.assertTrue({'switch', 'polish', 'shot', 'send', 'reload'} <= set(keys))
        more = placed[keys.index('more')]
        self.assertEqual(keys[keys.index('more') + 1], 'closeall')
        self.assertEqual([one.key for one in more.dropped], ['voice'])
        # The whole bar fits: no ⋯.
        self.assertNotIn('more', [one.key for one in host.lay_out(host.buttons({}, 'emoji', live), whole + 1)[0]])

    def test_model_effort_and_mode_from_state(self):
        state = {'model': {'display_name': 'Gemini 4 Neon (Medium)', 'effort': 'medium'}, 'cycle_mode': 'auto'}
        labels = {one.key: one.label for group in host.buttons(state) for one in group if one != '|'}
        self.assertEqual(labels['model'], ' Gemini 4 Neon ')
        self.assertEqual(labels['effort'], '· medium ▾ ')
        self.assertEqual(labels['mode'], ' Auto ▾ ')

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


class PermissionModes(unittest.TestCase):
    """The mode's ▾ opens the panel Claude Code's speedy has: the five modes, YOLO among them."""

    def fake(self, mode=None, yolo=False):
        one = object.__new__(host.Host)
        one.yolo, one.start_mode = yolo, ''
        one.log = type('Log', (), {'state': {'cycle_mode': mode} if mode else {}, 'path': 'agy.log'})()
        one.sent, one.commands, one.closed, one.notes = [], [], [], []
        one.close_menu = lambda: one.closed.append(1)
        one.say = one.notes.append
        one.command = lambda key, text: one.commands.append((key, text, one.restart, one.yolo, one.start_mode)) or True
        one.restart = False
        return one

    def test_the_bar_names_the_mode_as_claude_codes_does(self):
        for mode, label, color in (('auto', ' Auto ▾ ', '#ffd43b'), ('accept-edits', ' Ediciones ▾ ', '#b197fc'),
                                   ('plan', ' Plan ▾ ', '#38d9a9'), ('default', ' Manual ▾ ', '#e9ecef'),
                                   ('yolo', ' YOLO ▾ ', '#ff6b6b'), ('', ' modo ▾ ', host.GRAY)):
            found = [one for group in host.buttons({'cycle_mode': mode}) for one in group
                     if one != '|' and one.key == 'mode'][0]
            self.assertEqual((found.label, found.color), (label, color))

    def test_the_bar_says_yolo_while_agy_runs_with_it(self):
        one = self.fake('auto', yolo=True)
        self.assertEqual(one.mode_now(), 'yolo')
        self.assertEqual(one.bar_state()['cycle_mode'], 'yolo')
        self.assertEqual(self.fake('plan').mode_now(), 'plan')
        self.assertEqual(self.fake().mode_now(), 'default')

    def test_the_mode_button_opens_the_panel(self):
        one = self.fake()
        opened = []
        one.open_menu = opened.append
        one.act('mode')
        self.assertEqual(opened, ['mode'])

    def test_the_panel_lists_the_five_modes_in_claudes_order(self):
        one = self.fake('plan')
        rows = one.mode_rows(100)
        names = [row.parts[1][0] for row in rows if row.action]
        self.assertEqual(names, ['Manual', 'Aceptar ediciones', 'Plan', 'YOLO', 'Auto'])
        plan = [row for row in rows if row.action and row.parts[1][0] == 'Plan'][0]
        self.assertEqual(plan.parts[0][0], '● ')
        self.assertIn('(en uso)', plan.parts[2][0])
        self.assertIn('shift+tab', rows[-1].parts[0][0])
        # A click on a mode's description picks it too, and ↑ ↓ step on the names only.
        picked = []
        one.pick_mode = picked.append
        menu = host.Menu('mode', 'Modo de Permisos', host.MODE_COLOR, lambda width: rows, wide=True)
        menu.lay_out(30, 120)
        where = menu.hit(menu.left + 4, menu.top + 2)
        self.assertEqual(where[0], 'part')
        where[1]()
        self.assertEqual(picked, ['default'])

    def test_agy_opens_in_yolo_unless_a_mode_is_asked_for(self):
        self.assertEqual(host.launch_mode([]), ([], True, ''))
        self.assertEqual(host.launch_mode(['-c']), (['-c'], True, ''))
        self.assertEqual(host.launch_mode(['--dangerously-skip-permissions']), ([], True, ''))
        self.assertEqual(host.launch_mode(['--mode', 'plan']), ([], False, 'plan'))

    def test_launch_flags_are_read_and_kept(self):
        self.assertEqual(host.mode_args(['--dangerously-skip-permissions', '-c']), (['-c'], True, ''))
        self.assertEqual(host.mode_args(['--mode', 'plan', '-c']), (['-c'], False, 'plan'))
        self.assertEqual(host.mode_args(['--mode=auto']), ([], False, 'auto'))

    def test_agy_starts_with_yolo_or_the_mode_it_had(self):
        one = self.fake('plan')
        one.argv, one.started, one.status_file = ['-c'], 0, None
        argv = one.agy_argv()
        self.assertEqual(argv[-3:], ['--mode', 'plan', '-c'])
        self.assertNotIn(host.YOLO_FLAG, argv)
        one.yolo = True
        argv = one.agy_argv()
        self.assertEqual(argv[-2:], [host.YOLO_FLAG, '-c'])
        self.assertNotIn('--mode', argv)
        one.yolo, one.log.state = False, {'cycle_mode': 'default'}
        self.assertNotIn('--mode', one.agy_argv())

    def test_yolo_opens_agy_again_with_its_flag_and_back(self):
        one = self.fake('auto')
        one.pick_mode('yolo')
        self.assertEqual(one.commands, [('mode', '/exit', True, True, '')])
        one.commands = []
        one.pick_mode('plan')
        self.assertEqual(one.commands, [('mode', '/exit', True, False, 'plan')])
        self.assertEqual(one.log.state['cycle_mode'], 'plan')
        # agy's prompt busy: nothing changes.
        one = self.fake('auto')
        one.command = lambda key, text: False
        one.pick_mode('yolo')
        self.assertEqual((one.yolo, one.restart), (False, False))

    def test_a_mode_of_agys_cycle_is_reached_with_shift_tab(self):
        one = self.fake('default')
        order = ['accept-edits', 'auto', 'plan', 'default']

        def send(key):
            one.sent.append(key)
            one.log.state['cycle_mode'] = order[(order.index(one.log.state['cycle_mode']) + 1) % len(order)]
        one.send = send
        one.pick_mode('plan')
        self.assertEqual(one.sent, [host.SHIFT_TAB] * 3)
        self.assertEqual(one.commands, [])
        one.sent = []
        one.pick_mode('plan')
        self.assertEqual(one.sent, [])

    def test_a_mode_agy_never_reaches_is_said(self):
        one = self.fake('default')
        one.send = one.sent.append
        saved = host.MODE_WAIT
        host.MODE_WAIT = 0.05
        try:
            one.pick_mode('auto')
        finally:
            host.MODE_WAIT = saved
        self.assertEqual(len(one.sent), 1)
        self.assertTrue(one.notes and 'Auto' in one.notes[0])


class FocusView(unittest.TestCase):
    """Foco, as Claude Code's /focus: agy's verbosity, low (on) or high (off), set through agy's own /config."""

    def test_verbosity_and_focus_as_agys_settings_hold_them(self):
        self.assertEqual(host.verbosity_of('{"verbosity": "high", "model": "x"}'), 'high')
        self.assertEqual(host.verbosity_of('{"verbosity": "low"}'), 'low')
        # agy writes only what differs from its own default, medium.
        self.assertEqual(host.verbosity_of('{"model": "x"}'), 'medium')
        self.assertEqual(host.verbosity_of('{ roto'), 'medium')
        self.assertEqual([host.focus_of(one) for one in ('low', 'high', 'medium')], ['on', 'off', 'medium'])

    def test_the_bar_has_foco_right_of_the_mode_light_blue_with_on_green_off_red_medio_yellow(self):
        def focus(state):
            groups = host.buttons({'cycle_mode': 'auto'}, live={'focus': state})
            keys = [one.key for group in groups for one in group if one != '|']
            found = [one for group in groups for one in group if one != '|' and one.key == 'focus']
            return keys, found[0] if found else None
        keys, off = focus('off')
        self.assertEqual(keys[keys.index('mode') + 1], 'focus')
        self.assertEqual(off.label, ' Foco: off ▾ ')
        self.assertEqual(off.parts, [(' Foco: ', '#74c0fc'), ('off', '#ff6b6b'), (' ▾ ', '#74c0fc')])
        self.assertEqual(focus('on')[1].parts[1], ('on', '#51cf66'))
        self.assertEqual(focus('medium')[1].parts[1], ('medio', '#ffd43b'))
        self.assertIsNone(focus(None)[1])
        # Painted in its colors.
        drawn = host.draw([off], [], 1)
        self.assertIn('\x1b[38;2;255;107;107moff', drawn.replace('\x1b[1m', ''))

    def test_the_menu_lists_off_then_on_each_in_its_color_with_what_it_shows(self):
        one = object.__new__(host.Host)
        one.focus_now = lambda: 'off'
        rows = one.focus_rows(100)
        titles = [(row.parts[1][0], row.parts[1][1]) for row in rows if row.action]
        self.assertEqual(titles, [('Foco desactivado (off)', '#ff6b6b'), ('Foco activado (on)', '#51cf66')])
        used = [row for row in rows if row.action][0]
        self.assertEqual(used.parts[0][0], '● ')
        self.assertIn('(en uso)', used.parts[2][0])

    class Agy:
        """agy's screen as its /config draws Verbosity: the search, the row, the picker of three, Enter saves."""

        def __init__(self, level, path):
            self.level, self.path, self.stage, self.picked = level, path, 'prompt', level
            self.write()

        def write(self):
            with open(self.path, 'w', encoding='utf-8') as file:
                json.dump({} if self.level == 'medium' else {'verbosity': self.level}, file)

        def rows(self):
            if self.stage == 'search':
                return ['Settings', '  Search: verbos', '> Verbosity                %s' % self.level]
            if self.stage == 'picker':
                return ['Settings', '  Verbosity'] + [('  > %s' if one == self.picked else '    %s') % (one + (' (current)' if one == self.level else ''))
                                                      for one in ('high', 'medium', 'low')]
            if self.stage == 'settings':
                return ['Settings', '  Search:', '> Agent Mode    auto']
            return ['> ']

        def keys(self, text):
            order = ['high', 'medium', 'low']
            if text == '/config':
                self.stage = 'settings'
            elif text == 'verbos' and self.stage == 'settings':
                self.stage = 'search'
            elif text == host.ENTER and self.stage == 'search':
                self.stage, self.picked = 'picker', self.level
            elif text == host.UP and self.stage == 'picker':
                self.picked = order[(order.index(self.picked) - 1) % 3]
            elif text == host.ENTER and self.stage == 'picker':
                self.level, self.stage = self.picked, 'search'
                self.write()
            elif text == host.ESC:
                self.stage = 'prompt'

    def drive(self, level, key):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        agy = self.Agy(level, os.path.join(folder, 'settings.json'))
        one = object.__new__(host.Host)
        one.notes, one.closed = [], []
        one.close_menu = lambda: one.closed.append(1)
        one.say = one.notes.append
        one.refresh = lambda: None
        one.settings_file = agy.path
        one.screen_rows = agy.rows
        one.send = agy.keys
        one.type_keys = agy.keys
        one.command = lambda key, text: agy.keys(text) or True
        one.free_prompt = lambda key=None: agy.keys(host.ESC) or True
        one.pick_focus(key)
        return agy, one

    def test_foco_off_picks_high_in_agys_own_settings_and_closes_them(self):
        for level in ('low', 'medium'):
            agy, one = self.drive(level, 'off')
            self.assertEqual((agy.level, agy.stage), ('high', 'prompt'))
            with open(agy.path, encoding='utf-8') as file:
                self.assertEqual(host.verbosity_of(file.read()), 'high')
            self.assertEqual(one.notes, [])

    def test_foco_on_picks_low_and_one_already_there_opens_nothing(self):
        agy, one = self.drive('high', 'on')
        self.assertEqual(agy.level, 'low')
        agy, one = self.drive('low', 'on')
        self.assertEqual((agy.level, agy.stage), ('low', 'prompt'))


class OpenPanels(unittest.TestCase):
    """A button pressed while a panel is open: Esc closes agy's, a click closes the host's, and the button
    does its work after."""

    class Screen:
        """agy's screen as the host's copy reads it: a panel open until `escapes` Esc closed it."""

        def __init__(self, escapes=1, asking=False):
            self.escapes, self.is_asking, self.text = escapes, asking, ''

        def draft(self):
            return None if self.escapes else self.text

        def panel_open(self):
            return self.escapes > 0

        def asking(self):
            return self.is_asking

    def fake(self, screen):
        one = object.__new__(host.Host)
        one.sent, one.notes = [], []
        one.mirror = screen

        def send(text):
            one.sent.append(text)
            if text == host.ESC and screen.escapes and not screen.is_asking:
                screen.escapes -= 1
        one.send = send
        one.flash = lambda key, note='': one.notes.append(note)
        one.hold_lock, one.holding, one.held = threading.Lock(), 0, []
        return one

    def test_exit_closes_agys_panels_then_exits(self):
        one = self.fake(self.Screen(escapes=2))
        typed = []
        one.type_keys = typed.append
        one.wait_draft = lambda wanted, seconds: True
        with mock.patch.object(host.time, 'sleep'):
            one.act('exit')
        self.assertEqual(one.sent, [host.ESC, host.ESC, host.ENTER])
        self.assertEqual(typed, ['/exit'])
        self.assertEqual(one.notes, [])

    def test_every_button_that_needs_the_prompt_closes_the_panel_first(self):
        for key in ('paste', 'copy', 'model', 'sessions', 'new', 'reload', 'clear'):
            one = self.fake(self.Screen())
            calls = []
            one.type_keys = lambda text: calls.append(text)
            one.wait_draft = lambda wanted, seconds: True
            one.clear_prompt = lambda: True
            one.menu = None
            # ☰ with agy's list not to be read: agy's own picker, a command of its prompt.
            with mock.patch.object(host, 'clipboard_text', lambda: 'hola'), mock.patch.object(host.time, 'sleep'), \
                    mock.patch.object(speedy, 'list_conversations', lambda *_: None):
                one.act(key)
            self.assertEqual(one.sent[0], host.ESC, key)
            self.assertFalse(one.mirror.panel_open(), key)

    def test_a_question_of_agys_is_left_for_the_person(self):
        one = self.fake(self.Screen(asking=True))
        one.type_keys = lambda text: self.fail('typed over a question')
        one.act('exit')
        self.assertEqual(one.sent, [])
        self.assertEqual(one.notes, ['speedy: agy espera tu respuesta; contestala y probá de nuevo'])

    def test_agys_permission_question_is_seen(self):
        mirror = host.Mirror(8, 60)
        mirror.feed('\x1b[H' + '\r\n'.join(['Run this command?', '> Yes, proceed', '  No, deny', '  ↑/↓ Navigate']))
        self.assertTrue(mirror.asking())
        mirror = host.Mirror(8, 60)
        mirror.feed('\x1b[H' + '\r\n'.join(['Resume a conversation', '> hola', '  ↑/↓ Navigate']))
        self.assertFalse(mirror.asking())

    def test_a_bar_button_closes_the_hosts_menu_first(self):
        one = object.__new__(host.Host)
        closed, acted = [], []
        one.flash = lambda key, note='': None
        one.close_menu = lambda: closed.append(1)
        one.act = acted.append
        for menu, key, closes in (('mode', 'exit', True), ('settings', 'settings', False), (None, 'exit', False)):
            closed[:] = []
            one.menu = host.Menu(menu, '', '#fff', lambda width: []) if menu else None
            with mock.patch.object(host.threading, 'Thread', lambda target, args, daemon: type(
                    'T', (), {'start': lambda self: target(*args)})()):
                one.press(host.Button(key, ' x ', '#fff', 'x'))
            self.assertEqual(bool(closed), closes, (menu, key))
        self.assertEqual(acted, ['exit', 'settings', 'exit'])

    def test_a_click_away_from_the_hosts_menu_closes_it_and_is_done(self):
        one = object.__new__(host.Host)
        one.explorer, one.took, one.attached = None, False, False
        one.rows, one.cols = 30, 100
        one.agy_rows = lambda: 27
        one.agy_cols = lambda: 100
        one.filter = type('F', (), {'wants_mouse': lambda self: True, 'mouse': set()})()
        one.sent = []
        one.send = one.sent.append
        one.menu = host.Menu('mode', 'Modo', '#fff', lambda width: [host.Row([('a', None, False)], lambda: None)])
        one.menu.lay_out(27, 100)

        def close():
            one.menu = None
        one.close_menu = close
        one.mouse(0, 2, 2, True, '\x1b[<0;2;2M')
        self.assertIsNone(one.menu)
        self.assertEqual(one.sent, ['\x1b[<0;2;2M'])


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

    def test_settings_start_agy_in_the_alternate_screen_with_speedys_status_line(self):
        settings = json.loads(host.agy_settings(1765000000))
        self.assertEqual(settings['altScreenMode'], 'always')
        self.assertEqual(settings['statusLine']['type'], 'command')
        # No quote (agy hands the command to cmd) and when the host started, for the session's time.
        command = settings['statusLine']['command']
        self.assertNotIn('"', command)
        self.assertTrue(command.endswith(' 1765000000'))
        self.assertIn('status.py', command)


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
        # ✕ closes it, on the frame's top near its corner.
        close = drawn[0].index('✕') + 1
        self.assertEqual(close, menu.left + menu.width - 4)
        self.assertEqual(menu.hit(close, menu.top), 'close')
        self.assertIsNone(menu.hit(menu.left + 5, menu.top))

    def chats(self, found, now='', area=20):
        """The host with ☰'s menu open over `found`, the conversations of its project."""
        one = host.Host.__new__(host.Host)
        one.lock, one.menu, one.conversation = threading.RLock(), None, now
        one.agy_rows, one.agy_cols, one.icons = (lambda: area), (lambda: 100), (lambda: 'emoji')
        one.console, one.mirror, one.log = mock.Mock(), mock.Mock(), types.SimpleNamespace(state={})
        one.mirror.paint = one.mirror.screen_state = lambda *_: ''
        one.commands = []
        one.command = lambda key, text: one.commands.append(text) or True
        with mock.patch.object(speedy, 'list_conversations', lambda folder, state: found):
            one.press_sessions()
        return one

    def text_of(self, row):
        return ''.join(part[0] for part in row.parts)

    def test_the_chats_menu_lists_the_projects_marks_the_one_open_and_a_click_goes_back_to_one(self):
        one = self.chats([{'id': 'aaa', 'title': 'Arreglar el login', 'updated': 1798020000},
                          {'id': 'bbb', 'title': 'Facturas', 'updated': 1797933600}], now='bbb')
        self.assertEqual((one.menu.key, one.menu.title), ('sessions', 'Historial de Chats'))
        rows = one.menu.rows
        self.assertRegex(self.text_of(rows[0]), r'^ ○ Arreglar el login +23/12 \d\d:\d\d$')
        self.assertRegex(self.text_of(rows[1]), r'^ ● Facturas +22/12 \d\d:\d\d$')
        # agy's own list, of every folder, stays a click away.
        self.assertIn('todas las carpetas', self.text_of(rows[-1]))
        rows[0].action()
        self.assertIsNone(one.menu)
        self.assertEqual(one.commands, ['/resume aaa'])

    def test_the_chat_open_pressed_only_closes_the_menu_and_the_last_row_opens_agys_list(self):
        found = [{'id': 'bbb', 'title': 'Facturas', 'updated': 1797933600}]
        one = self.chats(found, now='bbb')
        one.menu.rows[0].action()
        self.assertEqual((one.menu, one.commands), (None, []))
        one = self.chats(found)
        one.menu.rows[-1].action()
        self.assertEqual(one.commands, ['/resume'])

    def test_a_project_with_no_chats_says_so_and_a_list_not_read_opens_agys(self):
        one = self.chats([])
        self.assertIn('Todavía no hay chats de este proyecto.', self.text_of(one.menu.rows[0]))
        one = self.chats(None)
        self.assertEqual((one.menu, one.commands), (None, ['/resume']))

    def test_many_chats_leave_room_for_agys_list_at_the_end(self):
        one = self.chats([{'id': 'id-%d' % n, 'title': 'Chat %d' % n, 'updated': 1798020000 - n} for n in range(60)], area=14)
        self.assertEqual(len(one.menu.rows), 12)
        self.assertIn('Chat 0', self.text_of(one.menu.rows[0]))
        self.assertIn('todas las carpetas', self.text_of(one.menu.rows[-1]))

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
        one.attaching = []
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

    def test_image_button_pastes_a_gif_file_from_the_history_and_any_other_image_as_agy_does(self):
        one = self.host()
        saved = host.speedy.keep_gif
        try:
            host.speedy.keep_gif = lambda: '5'
            one.act('image')
            # The file attached is the history's, the one its popup and the viewer show moving.
            self.assertEqual((self.put, one.sent, one.attaching), ([self.image], [host.PASTE], [self.image]))
            host.speedy.keep_gif = lambda: ''
            one.act('image')
            self.assertEqual((self.put, one.sent, one.attaching), ([self.image], [host.PASTE] * 2, [self.image]))
        finally:
            host.speedy.keep_gif = saved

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


class Guards(unittest.TestCase):
    """What keeps the person's prompt, keys and window safe from what a button or agy does."""

    def fake(self):
        one = object.__new__(host.Host)
        one.sent, one.notes = [], []
        one.send = one.sent.append
        one.flash = lambda key, note='': one.notes.append(note)
        one.hold_lock, one.holding, one.held = threading.Lock(), 0, []
        return one

    def test_paste_carries_no_control_signs(self):
        # An ESC would end the paste and type what follows as keys, Enter included.
        self.assertEqual(host.bracketed('a\x1b[201~\rb\x07\r\nc\td\x9b'), '\x1b[200~a[201~\nb\nc\td\x1b[201~')

    def test_paste_button_waits_for_the_prompt(self):
        saved = host.clipboard_text
        host.clipboard_text = lambda: 'hola\x1b[201~\r'
        try:
            one = self.fake()
            one.mirror = host.Mirror(6, 40)
            one.mirror.feed('\x1b[H' + '\r\n'.join(['─' * 40, '> ', '─' * 40, '  ↑/↓ Navigate']))
            one.mirror.panel_open = lambda: True
            saved_wait = host.PANEL_WAIT
            host.PANEL_WAIT = 0.01
            try:
                one.act('paste')
            finally:
                host.PANEL_WAIT = saved_wait
            # A panel Esc does not close: the button gives up, nothing of the paste sent.
            self.assertEqual(one.sent, [host.ESC] * host.PANEL_ESCAPES)
            self.assertEqual(one.notes, ['speedy: agy no cerró su panel con Esc'])
            one.sent[:] = []
            one.mirror = host.Mirror(6, 40)
            one.mirror.feed('\x1b[H' + '\r\n'.join(['─' * 40, '> ', '─' * 40]))
            one.act('paste')
            self.assertEqual(one.sent, ['\x1b[200~hola[201~\n\x1b[201~'])
        finally:
            host.clipboard_text = saved

    def test_keys_typed_while_a_command_goes_wait_for_it(self):
        one = self.fake()
        one.mirror = type('Copy', (), {'draft': lambda self: '', 'panel_open': lambda self: False})()
        one.wait_draft = lambda wanted, seconds: True
        # The person types `z` while the button types /copy.
        one.type_keys = lambda text: (one.sent.append(text), one.forward('z'))
        self.assertTrue(one.command('copy', '/copy'))
        self.assertEqual(one.sent, ['/copy', host.ENTER, 'z'])
        one.forward('y')
        self.assertEqual(one.sent[-1], 'y')

    def test_text_in_the_prompt_is_kept_through_a_command_and_put_back(self):
        one = self.fake()
        one.closing = threading.Event()
        # The prompt read as the button looks for a panel, then for the text to keep.
        drafts = iter(['mi texto', 'mi texto', '/config', None, None, '', '', '', ''])
        one.mirror = type('Copy', (), {'draft': lambda self: next(drafts), 'panel_open': lambda self: False})()
        one.clear_prompt = lambda: one.sent.append('clear') or True
        one.type_keys = one.sent.append
        one.wait_draft = lambda wanted, seconds: True
        one.paste = lambda text: one.sent.append(('paste', text))
        one.say = one.notes.append
        put = []
        saved = threading.Thread
        threading.Thread = lambda target, args, daemon: type('T', (), {'start': lambda self: put.append(args)})()
        try:
            self.assertTrue(one.command('agyconfig', '/config'))
        finally:
            threading.Thread = saved
        self.assertEqual(one.sent, ['clear', '/config', host.ENTER])
        self.assertEqual(put, [('mi texto', '/config')])
        # agy's panel up (no prompt), then the prompt back empty: the text goes back.
        one.put_back('mi texto', '/config', seconds=5, pause=0)
        self.assertEqual(one.sent[-1], ('paste', 'mi texto'))
        # Put back without a word: the text in its place says it.
        self.assertEqual(one.notes, [])

    def test_text_kept_through_a_restart_goes_to_the_agy_that_starts(self):
        one = self.fake()
        one.closing = threading.Event()
        one.generation = 1
        polls = []

        def draft():
            polls.append(one.generation)
            if len(polls) == 1:
                one.generation = 2
            return ''
        one.mirror = type('Copy', (), {'draft': lambda self: draft(), 'panel_open': lambda self: False})()
        one.paste = lambda text: one.sent.append(('paste', text))
        one.say = one.notes.append
        # While the old agy ends its prompt looks empty: nothing is pasted until the next one runs.
        one.generation = 1
        ticks = iter([1, 1, 1, 2])
        saved = time.sleep
        time.sleep = lambda seconds: setattr(one, 'generation', next(ticks, 2))
        try:
            one.put_back('mi texto', '/exit', seconds=5, pause=0)
        finally:
            time.sleep = saved
        self.assertEqual(one.sent, [('paste', 'mi texto')])
        self.assertTrue(all(generation == 2 for generation in polls))

    def test_text_written_meanwhile_sends_the_kept_one_to_the_history(self):
        one = self.fake()
        one.closing = threading.Event()
        drafts = iter([None, 'otra cosa'])
        one.mirror = type('Copy', (), {'draft': lambda self: next(drafts), 'panel_open': lambda self: False})()
        one.paste = lambda text: one.sent.append(('paste', text))
        one.say = one.notes.append
        kept = []
        saved = host.speedy.keep_text
        host.speedy.keep_text = kept.append
        try:
            one.put_back('mi texto', '/config', seconds=5, pause=0)
        finally:
            host.speedy.keep_text = saved
        self.assertEqual((kept, one.sent), (['mi texto'], []))
        self.assertIn('historial de textos', one.notes[0])

    def test_clear_empties_many_lines_at_once_with_the_window_frozen(self):
        one = self.fake()
        one.rows, one.cols, one.explorer, one.menu = 30, 120, None, None
        one.lock = threading.Lock()
        written, frozen = [], []
        one.console = type('Window', (), {'write': lambda self, text: written.append(text)})()
        drafts = iter(['uno\ndos\ntres\ncuatro', ''])
        one.mirror = type('Copy', (), {'draft': lambda self: (frozen.append(one.frozen), next(drafts))[1],
                                       'paint': lambda self, first, last: '[rows %d-%d]' % (first, last),
                                       'cursor_at': lambda self: '[cursor]'})()
        one.wait_draft = lambda wanted, seconds: True
        self.assertTrue(one.clear_prompt())
        # Four lines, four rounds in a single write; frozen all along, then drawn once, as agy left it.
        self.assertEqual(one.sent, [host.CLEAR_ROUND * 4])
        self.assertEqual(frozen, [True, True])
        self.assertFalse(one.frozen)
        self.assertEqual(written, ['[rows 1-29]', '[cursor]', ''])

    def test_clear_gives_up_on_a_prompt_that_stays(self):
        one = self.fake()
        one.thaw = lambda: None
        one.cols, one.explorer = 120, None
        one.type_keys = lambda keys: None
        one.wait_draft = lambda wanted, seconds: False
        one.mirror = type('Copy', (), {'draft': lambda self: 'texto'})()
        self.assertFalse(one.clear_prompt())
        drafts = iter(['dos\nlineas', 'dos', ''])
        one.mirror = type('Copy', (), {'draft': lambda self: next(drafts)})()
        self.assertTrue(one.clear_prompt())
        one.mirror = type('Copy', (), {'draft': lambda self: 'texto', 'panel_open': lambda self: False})()
        # 🗑 says so when agy kept the text.
        one.clear_prompt = lambda: False
        one.act('clear')
        self.assertEqual(one.notes, ['speedy: agy no dejó borrar el prompt'])

    def test_pen_does_not_paste_over_a_prompt_it_could_not_empty(self):
        one = self.fake()
        one.polishing = False
        one.refresh = lambda: None
        one.say = one.notes.append
        one.mirror = type('Copy', (), {'draft': lambda self: 'ola', 'panel_open': lambda self: False})()
        one.clear_prompt = lambda: False
        one.paste = lambda text: one.sent.append(('paste', text))
        saved = host.speedy.ask_groq
        host.speedy.ask_groq = lambda system, text: ('Hola', None)
        try:
            one.polish()
        finally:
            host.speedy.ask_groq = saved
        self.assertEqual(one.sent, [])
        self.assertEqual(one.notes, ['agy no dejó borrar el prompt; no pegué la corrección'])

    def test_escape_keys_are_whole(self):
        self.assertEqual(host.KEY.findall('\x1bOA\x1bx\x1b\x1b[Bq'), ['\x1bOA', '\x1bx', '\x1b', '\x1b[B', 'q'])

    def test_menu_takes_arrows_of_application_mode(self):
        one = self.fake()
        moves = []
        one.menu = type('Menu', (), {'move': lambda self, step: moves.append(step), 'selected': None})()
        one.show_menu = lambda: None
        one.close_menu = lambda: setattr(one, 'menu', None)
        one.menu_keys('\x1bOB\x1bOA')
        self.assertEqual(moves, [1, -1])
        self.assertIsNotNone(one.menu)
        # Alt with a key closes the menu and goes to agy whole.
        one.menu_keys('\x1bx')
        self.assertIsNone(one.menu)
        self.assertEqual(one.sent, ['\x1bx'])

    def test_conversation_named_across_two_reads(self):
        first, second = 'agy --conversation=27baa505-7c02', '-410c-a71d-31b61c60060f\r\n'
        self.assertIsNone(host.resume_id('', first))
        self.assertEqual(host.resume_id(first, second), '27baa505-7c02-410c-a71d-31b61c60060f')

    def test_mirror_follows_after_a_sequence_pyte_fails_on(self):
        mirror = host.Mirror(6, 40)

        def fails(text):
            raise ValueError('pyte')
        mirror.stream.feed = fails
        mirror.feed('x')
        mirror.feed('\x1b[H' + '\r\n'.join(['─' * 40, '> hola', '─' * 40]))
        self.assertEqual(mirror.draft(), 'hola')

    def test_mirror_follows_a_tab_backwards(self):
        """agy's renderer steps back to a tab stop (CSI Z) as it edits a long prompt."""
        mirror = host.Mirror(3, 40)

        def row(y):
            return ''.join(mirror.screen.buffer[y][x].data for x in range(40))
        mirror.feed('\x1b[1;38H\x1b[Zab')
        self.assertEqual(row(0), ' ' * 32 + 'ab' + ' ' * 6)
        # Two stops back, then no further than the row's start.
        mirror.feed('\x1b[2Zcd\x1b[9Ze')
        self.assertEqual(row(0), 'e' + ' ' * 23 + 'cd' + ' ' * 6 + 'ab' + ' ' * 6)
        self.assertEqual(row(1).strip(), '')

    def test_the_prompts_box_is_still_found_after_a_tab_backwards(self):
        """A copy that ignored the step wrote the next words too far right: they wrapped onto the rule under
        the prompt, no box was found any more, and the explorer was drawn over the prompt."""
        mirror = host.Mirror(6, 40)
        rule = '─' * 40
        mirror.feed('\x1b[H' + '\r\n'.join(['', '', rule, '> hola', rule]))
        self.assertEqual(mirror.prompt_box()[0], 3)
        mirror.feed('\x1b[4;38H\x1b[Z' + 'x' * 8)
        box = mirror.prompt_box()
        self.assertIsNotNone(box)
        self.assertEqual((box[0], box[1]), (3, [3, 5]))

    def test_output_error_ends_this_agy(self):
        one = self.fake()
        one.done = threading.Event()

        def fails(size):
            raise RuntimeError('pty')
        one.pty = type('Pty', (), {'read': lambda self, size: fails(size)})()
        with self.assertRaises(RuntimeError):
            one.pump_output()
        self.assertTrue(one.done.is_set())

    def test_keys_keep_coming_through_a_restart(self):
        one = self.fake()
        one.done, one.closing = threading.Event(), threading.Event()
        one.menu, one.splitter = None, host.InputSplitter()
        # The first key comes as agy ends for 🔄; the second reaches the agy started after it.
        reads = iter([('a', one.done), ('b', one.closing)])

        def read():
            text, event = next(reads)
            event.set()
            return text
        one.console = type('Window', (), {'read': lambda self: read()})()
        one.pump_input()
        self.assertEqual(one.sent, ['a', 'b'])

    def test_release_runs_once(self):
        one = self.fake()
        one.cleaned, one.copies, one.watcher, one.previews, one.pty = False, 'copies', 'watcher', ['preview'], None
        one.viewer, one.explorer = 'viewer', type('Explorer', (), {'close': lambda self: stops.append(4)})()
        stops, killed = [], []
        one.sampler = type('Sampler', (), {'stop': lambda self: stops.append(3)})()
        one.narrator = type('Voice', (), {'silence': lambda self: stops.append(1)})()
        one.dictation = type('Dictation', (), {'close': lambda self: stops.append(2)})()
        one.log = type('Log', (), {'path': os.path.join(tempfile.gettempdir(), 'no-such-agy-log')})()
        saved = host.speedy.kill
        host.speedy.kill = killed.append
        try:
            one.release()
            one.release()
        finally:
            host.speedy.kill = saved
        self.assertEqual((stops, killed), ([1, 2, 3, 4], ['copies', 'watcher', 'viewer', 'preview']))

    @unittest.skipUnless(sys.platform == 'win32', 'a job of Windows')
    def test_what_the_host_started_ends_with_it(self):
        import ctypes
        import subprocess
        kernel32 = ctypes.WinDLL('kernel32')
        kernel32.OpenProcess.restype = ctypes.c_void_p

        def child_left(tie):
            """Whether the child of a parent that ended is still running 3 s after (then it is ended here)."""
            script = ('import subprocess, sys, host; %s'
                      'child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], '
                      'stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); '
                      'print(child.pid, flush=True)') % ('host.tie_children(); ' if tie else '')
            # The interpreter itself: a venv's launcher puts what it starts in a job of its own.
            python = getattr(sys, '_base_executable', sys.executable)
            parent = subprocess.run([python, '-c', script], capture_output=True, text=True, timeout=30,
                                    cwd=os.path.dirname(os.path.abspath(host.__file__)))
            pid = int(parent.stdout.split()[0])
            # SYNCHRONIZE | PROCESS_TERMINATE.
            handle = kernel32.OpenProcess(0x00100001, False, pid)
            if not handle:
                return False
            try:
                # WAIT_TIMEOUT: still running.
                left = kernel32.WaitForSingleObject(ctypes.c_void_p(handle), 3000) == 0x102
                kernel32.TerminateProcess(ctypes.c_void_p(handle), 1)
                return left
            finally:
                kernel32.CloseHandle(ctypes.c_void_p(handle))
        self.assertTrue(child_left(False))
        self.assertFalse(child_left(True))


class Dictation(unittest.TestCase):
    def fake(self):
        one = object.__new__(host.Host)
        one.sent, one.notes, one.started_with = [], [], []
        one.paste = lambda text: one.sent.append(text)
        one.say = one.notes.append
        one.refresh = lambda: None
        one.closed = []
        one.close_menu = lambda: one.closed.append(1)
        one.dictation = type('Dictation', (), {'state': 'off'})()
        return one

    def test_mic_button_shows_what_the_dictation_does(self):
        def mic(listen):
            found = {one.key: one for group in host.buttons({}, 'emoji', {'listen': listen})
                     for one in group if one != '|'}
            return found['mic'].label, found['mic'].color, found['mic'].tip
        self.assertEqual(mic('off'), (' 🎙️ ', '#adb5bd', 'dictar'))
        self.assertEqual(mic('loading'), (' 🔵 ', '#748ffc', 'dejar de dictar'))
        self.assertEqual(mic('on'), (' 🔴 ', '#ff6b6b', 'dejar de dictar'))
        keys = [one.key for group in host.buttons({}) for one in group if one != '|']
        self.assertEqual(keys[keys.index('mic') + 1], 'mics')

    def test_mic_starts_in_the_narrated_language_with_the_picked_microphone_and_stops(self):
        one = self.fake()
        calls = []
        one.dictation = type('Dictation', (), {'state': 'off', 'start': lambda self, lang, mic: calls.append((lang, mic)),
                                               'stop': lambda self: calls.append('stop')})()
        one.narrator = type('Voice', (), {'state': 'playing', 'pause': lambda self: calls.append('pause')})()
        one.settings = type('Settings', (), {'mic': 'Micrófono (JBL)'})()
        saved = host.speedy.voice_now
        host.speedy.voice_now = lambda: ('en', 'en-US-AvaNeural')
        try:
            one.act('mic')
            one.dictation.state = 'on'
            one.act('mic')
        finally:
            host.speedy.voice_now = saved
        # The voice is paused first: the microphone would hear it.
        self.assertEqual(calls, ['pause', ('en', 'Micrófono (JBL)'), 'stop'])

    def test_words_go_into_the_prompt_with_their_spaces(self):
        one = self.fake()
        drafts = iter(['', 'hola', 'hola '])
        one.mirror = type('Copy', (), {'draft': lambda self: next(drafts)})()
        one.dictated(' hola')
        one.dictated(' mundo')
        one.dictated(' y')
        self.assertEqual(one.sent, ['hola', ' mundo', 'y'])

    def test_microphone_menu_marks_the_one_in_use(self):
        one = self.fake()
        one.settings = type('Settings', (), {'mic': 'Micrófono (G432 Gaming Headset)'})()
        one.mics = None
        self.assertEqual([row.parts[0][0] for row in one.mic_rows(60)], ['Buscando micrófonos…'])
        one.mics = ['Micrófono (G432 Gaming Headset)', 'Auriculares con micrófono (2- JBL Tune 520BT)']
        rows = one.mic_rows(60)
        self.assertEqual([row.parts[0][0] for row in rows],
                         [' ○ Predeterminado de Windows ', ' ● G432 Gaming Headset ', ' ○ JBL Tune 520BT '])
        picked = []
        one.settings = type('Settings', (), {'mic': '', '__setattr__': lambda self, k, v: picked.append(v)})()
        rows[2].action()
        self.assertEqual(picked, ['Auriculares con micrófono (2- JBL Tune 520BT)'])
        self.assertEqual(one.notes, ['dicto con JBL Tune 520BT'])
        # Picked one not connected: the default is the one marked.
        one.settings = type('Settings', (), {'mic': 'Otro'})()
        self.assertEqual(one.mic_rows(60)[0].parts[0][0], ' ● Predeterminado de Windows ')


    def pick(self, state, current, picked):
        """pick_mic(`picked`) with the dictation `state` and `current` the saved microphone: what it did."""
        one = self.fake()
        calls = []
        one.dictation = type('Dictation', (), {'state': state,
                                               'restart': lambda self, lang, mic: calls.append(('restart', lang, mic)),
                                               'start': lambda self, lang, mic: calls.append(('start', lang, mic))})()
        saved_mic = []
        one.settings = type('Settings', (), {'mic': current, '__setattr__': lambda self, k, v: saved_mic.append(v)})()
        saved = host.speedy.voice_now
        host.speedy.voice_now = lambda: ('es', 'es-AR-TomasNeural')
        try:
            one.pick_mic(picked)
        finally:
            host.speedy.voice_now = saved
        return calls, saved_mic, one.notes

    def test_picking_another_microphone_while_on_restarts_the_capture_with_it(self):
        for state in ('on', 'loading'):
            calls, saved, notes = self.pick(state, 'Micrófono (JBL)', 'Micrófono (G432 Gaming Headset)')
            self.assertEqual(calls, [('restart', 'es', 'Micrófono (G432 Gaming Headset)')])
            self.assertEqual(saved, ['Micrófono (G432 Gaming Headset)'])
            self.assertEqual(notes, ['dicto con G432 Gaming Headset'])

    def test_a_microphone_picked_after_the_dictation_was_turned_off_only_saves_the_device(self):
        one = self.fake()
        started = []
        real = host.speedy.Dictation(lambda: None, lambda *a: None, lambda *a: None, lambda *a: None)
        real.state, real.control = 'on', ''
        real.start = lambda lang, mic='': started.append((lang, mic))
        one.dictation = real
        saved = []
        one.settings = type('Settings', (), {'mic': 'A', '__setattr__': lambda self, k, v: saved.append(v)})()
        real.stop()
        one.pick_mic('B')
        self.assertEqual((saved, started, real.pending), (['B'], [], None))

    def test_picking_a_microphone_while_off_or_the_one_in_use_starts_nothing(self):
        calls, saved, notes = self.pick('off', 'Micrófono (JBL)', 'Micrófono (G432 Gaming Headset)')
        self.assertEqual((calls, saved, notes), ([], ['Micrófono (G432 Gaming Headset)'], ['dicto con G432 Gaming Headset']))
        calls, saved, notes = self.pick('on', 'Micrófono (JBL)', 'Micrófono (JBL)')
        self.assertEqual((calls, saved, notes), ([], ['Micrófono (JBL)'], ['dicto con JBL']))

    def test_words_still_guessed_shown_over_agys_last_row_then_given_back(self):
        one = self.fake()
        written = []
        one.console = type('Window', (), {'write': lambda self, text: written.append(text)})()
        one.lock, one.menu, one.heard, one.rows, one.cols = threading.Lock(), None, {}, 30, 80
        one.mirror = host.Mirror(29, 80)
        one.mirror.feed('\x1b[29;1Hfila de agy')
        one.heard_now(1, 'hola que')
        self.assertIn('\x1b[29;1H', written[-1])
        self.assertIn('🎙️ hola que', written[-1])
        one.heard_now(1, None)
        self.assertIn('fila de agy', written[-1])


class CommitHistory(unittest.TestCase):
    """📎's row that reads the working folder's last commits."""
    COMMITS = [{'hash': 'abc1234', 'stamp': '26-12-14_10-30-45', 'subject': 'Fix the wheel at the top',
                'message': 'Fix the wheel at the top\n\nIt stops at the first row.'},
               {'hash': 'def5678', 'stamp': '26-12-13_09-00-00', 'subject': 'Add the row', 'message': 'Add the row'}]

    def setUp(self):
        self.one = object.__new__(host.Host)
        self.narrated, self.shown = [], []
        self.one.say = lambda text: None
        self.one.show_menu = lambda key=None: self.shown.append(1)
        self.kwargs = []
        self.one.narrator = type('Voice', (), {
            'state': 'idle', 'source': '', 'on_step': None,
            'narrate': lambda me, *args, **kw: (self.narrated.append(args), self.kwargs.append(kw)),
            'stop': lambda me: self.narrated.append('stop'),
            'pause': lambda me: self.narrated.append('pause')})()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.one.settings = host.speedy.Settings(folder.name)
        self.found = self.COMMITS
        patches = (mock.patch.object(host.speedy, 'list_clips', lambda: []),
                   mock.patch.object(host.speedy, 'commit_list', lambda folder: self.found))
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def texts(self, rows):
        return [''.join(part[0] for part in row.parts) for row in rows]

    def test_the_history_has_a_row_for_commits_after_the_rows_that_read(self):
        rows = self.one.clip_rows(96)
        top = self.texts(rows)[:3]
        self.assertEqual(top[0], ' ▶  leer portapapeles')
        self.assertEqual(top[1], ' ✦  resumir portapapeles')
        self.assertTrue(top[2].startswith(' ≡  leer los últimos commits'), top[2])
        self.assertIn('muestra los commits de esta carpeta, del último al primero', top[2])
        parts = rows[2].parts
        self.assertEqual((parts[0][1], parts[0][3], parts[1][1]), (rows[0].parts[0][1], True, rows[0].parts[1][1]))

    def open_commits(self):
        self.one.clip_rows(80)[2].action()

    def test_pressed_it_lists_the_commits_newest_first_with_a_way_back(self):
        self.open_commits()
        self.assertTrue(self.shown)
        rows = self.one.clip_rows(80)
        lines = self.texts(rows)
        self.assertEqual(lines[0], ' ‹ volver al historial')
        self.assertEqual(len(rows), 3)
        self.assertTrue(lines[1].startswith(' ▶ '))
        self.assertIn('Fix the wheel at the top', lines[1])
        self.assertTrue(lines[1].endswith('abc1234 26-12-14_10-30-45'), lines[1])
        self.assertTrue(lines[2].endswith('def5678 26-12-13_09-00-00'), lines[2])
        # The stamp sits in the column the audios' rows give it.
        self.assertEqual(host.cells(lines[1]), host.cells(lines[2]))
        rows[0].action()
        self.assertIn('leer portapapeles', self.texts(self.one.clip_rows(80))[0])

    def test_not_a_repository_and_no_commits_say_so(self):
        for self.found, said in ((None, '  Esta carpeta no es un repositorio git.'), ([], '  Esta carpeta no tiene commits.')):
            self.open_commits()
            self.assertEqual(self.texts(self.one.clip_rows(80))[1], said)
            self.one.clip_rows(80)[0].action()

    def test_a_git_that_failed_says_so_under_the_way_back(self):
        self.found = host.speedy.COMMITS_UNREADABLE
        self.open_commits()
        lines = self.texts(self.one.clip_rows(80))
        self.assertEqual(lines, [' ‹ volver al historial', '  No se pudieron leer los commits de esta carpeta.'])

    def test_play_reads_the_whole_message_through_the_translating_mode_and_shows_its_state(self):
        self.open_commits()
        self.one.clip_rows(80)[1].action()
        self.assertEqual(self.narrated,
                         [('Fix the wheel at the top\n\nIt stops at the first row.', 'commit', 'commit:abc1234')])
        # In the narrator's language (as until now), with the popup's title and arrows.
        self.assertEqual(self.kwargs, [{'lang': None, 'title': 'abc1234  Fix the wheel at the top', 'hold': False}])
        self.one.narrator.state, self.one.narrator.source = 'playing', 'commit:abc1234'
        rows = self.one.clip_rows(80)
        self.assertEqual(rows[1].parts[0][0], ' ⏸︎ ')
        self.assertEqual(rows[2].parts[0][0], ' ▶ ')
        self.one.narrator.state = 'paused'
        self.assertEqual(self.one.clip_rows(80)[1].parts[0][0], ' ⏵ ')

    def test_a_commit_is_read_in_the_language_set_for_commits(self):
        self.one.settings.commits = 'en'
        self.open_commits()
        self.one.clip_rows(80)[2].action()
        self.assertEqual(self.kwargs, [{'lang': 'en', 'title': 'def5678  Add the row', 'hold': False}])

    def arrow(self, source, delta):
        self.one.narrator.source = source
        self.one.step_commit(delta)

    def test_an_arrow_reads_the_next_commit_round_past_the_ends_and_the_row_marked_follows(self):
        self.open_commits()
        self.arrow('commit:abc1234', 1)
        self.arrow('commit:def5678', 1)
        self.arrow('commit:abc1234', -1)
        self.arrow('commit:def5678', -1)
        self.assertEqual([args[2] for args in self.narrated],
                         ['commit:def5678', 'commit:abc1234', 'commit:def5678', 'commit:abc1234'])
        # The waiting popup is held until the next one is up; the language set goes with it.
        self.assertEqual({tuple(kw.items()) for kw in self.kwargs[:1]},
                         {(('lang', None), ('title', 'def5678  Add the row'), ('hold', True))})
        self.one.narrator.state, self.one.narrator.source = 'thinking', 'commit:def5678'
        rows = self.one.clip_rows(80)
        self.assertEqual((rows[1].parts[0][0], rows[2].parts[0][0]), (' ▶ ', ' ⏸︎ '))

    def test_an_arrow_with_no_commit_to_go_to_closes_the_waiting_popup(self):
        self.open_commits()
        self.arrow('commit:0000000', 1)
        self.assertEqual(self.narrated, ['stop'])
        self.found = None
        self.one.commits = None
        self.arrow('commit:abc1234', 1)
        self.assertEqual(self.narrated, ['stop', 'stop'])

    def test_the_audios_still_list_as_before(self):
        with mock.patch.object(host.speedy, 'list_clips', lambda: ['C:/a/Hola-mundo-26-12-08_20-05-09.mp3']):
            lines = self.texts(self.one.clip_rows(80))
        self.assertTrue(lines[3].startswith(' ▶  Hola-mundo'))
        self.assertTrue(lines[3].endswith('26-12-08_20-05-09'))


class ConversationFolder(unittest.TestCase):
    """The folder each conversation works in: kept, moved to at the start, asked at 📍."""
    ID = '3f52e0a3-789d-4497-a2f5-b333a1f2b392'
    OTHER = '0a1b2c3d-1111-4222-8333-444455556666'

    def setUp(self):
        self.state = tempfile.mkdtemp()
        self.here, self.there = tempfile.mkdtemp(), tempfile.mkdtemp()
        self.was = os.getcwd()
        os.chdir(self.here)
        patch = mock.patch.object(host, 'state_dir', lambda: self.state)
        patch.start()
        self.addCleanup(patch.stop)
        self.one = object.__new__(host.Host)
        self.one.argv, self.one.yolo, self.one.start_mode, self.one.started, self.one.status_file = [], False, '', 0, None
        self.one.log = type('Log', (), {'state': {}, 'path': 'x.log'})()
        self.one.conversation, self.one.fresh, self.one.restart, self.one.signed = None, False, False, None
        self.one.explorer, self.one.menu = None, None
        self.one.commands, self.one.notes = [], []
        self.one.command = lambda key, text: self.one.commands.append((key, text)) or True
        self.one.say = self.one.notes.append
        self.one.close_menu = lambda: setattr(self.one, 'menu', None)
        self.one.show_menu = lambda key=None: None

    def tearDown(self):
        os.chdir(self.was)
        for folder in (self.state, self.here, self.there):
            shutil.rmtree(folder, ignore_errors=True)

    def same(self, a, b):
        return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))

    def test_a_conversation_named_at_the_start_opens_in_the_folder_it_was_moved_to(self):
        self.one.argv = ['--conversation', self.ID]
        host.speedy.record_folder(self.state, self.ID, self.there)
        note = self.one.start_folder()
        self.assertTrue(self.same(os.getcwd(), self.there))
        self.assertEqual(note, 'esta conversación sigue en %s' % self.there)

    def test_named_with_no_record_it_stays_and_records_the_folder_it_ends_up_in(self):
        self.one.argv = ['-r', self.ID]
        self.assertEqual(self.one.start_folder(), '')
        self.assertTrue(self.same(os.getcwd(), self.here))
        self.assertTrue(self.same(host.speedy.read_folders(self.state)[self.ID], self.here))

    def test_a_recorded_folder_that_is_gone_is_ignored_and_a_start_with_no_conversation_does_nothing(self):
        self.one.argv = ['--conversation=' + self.ID]
        host.speedy.record_folder(self.state, self.ID, os.path.join(self.there, 'gone'))
        self.assertEqual(self.one.start_folder(), '')
        self.assertTrue(self.same(os.getcwd(), self.here))
        self.one.argv = []
        self.assertEqual(self.one.start_folder(), '')
        self.assertEqual(list(host.speedy.read_folders(self.state)), [self.ID])

    def test_a_conversation_agy_names_that_was_not_known_is_recorded_where_it_is(self):
        self.one.know(self.ID)
        self.assertTrue(self.same(host.speedy.read_folders(self.state)[self.ID], self.here))
        # Known already: its folder stays, whatever folder the host is in now.
        os.chdir(self.there)
        self.one.know(self.ID)
        self.one.know('not an id')
        self.one.know(None)
        self.assertEqual(list(host.speedy.read_folders(self.state)), [self.ID])
        self.assertTrue(self.same(host.speedy.read_folders(self.state)[self.ID], self.here))

    def test_pin_with_a_conversation_under_way_asks_the_two_rows_of_claude_codes_pin(self):
        self.one.conversation = self.ID
        self.one.change_workspace(self.there)
        self.assertEqual((self.one.restart, self.one.commands), (False, []))
        self.assertTrue(self.same(os.getcwd(), self.here))
        rows = self.one.menu.build(80)
        self.assertEqual([''.join(part[0] for part in row.parts).strip() for row in rows if row.action],
                         ['Nuevo Chat', 'Seguir esta'])
        self.assertEqual([row.parts[0][1] for row in rows if row.action], ['#51cf66', '#74c0fc'])

    def test_seguir_esta_goes_on_with_the_conversation_there_and_records_the_folder(self):
        self.one.log.state['conversation'] = self.ID
        self.one.change_workspace(self.there)
        [row for row in self.one.menu.build(80) if row.action][1].action()
        self.assertTrue(self.same(os.getcwd(), self.there))
        self.assertEqual((self.one.fresh, self.one.restart, self.one.commands), (False, True, [('reload', '/exit')]))
        self.assertTrue(self.same(host.speedy.read_folders(self.state)[self.ID], self.there))
        argv = self.one.restart_argv()
        self.assertEqual(argv[-2:], ['--conversation', self.ID])

    def test_nuevo_chat_starts_a_new_conversation_there_and_leaves_the_old_one_where_it_was(self):
        self.one.conversation = self.ID
        host.speedy.record_folder(self.state, self.ID, self.here)
        self.one.change_workspace(self.there)
        [row for row in self.one.menu.build(80) if row.action][0].action()
        self.assertTrue(self.same(os.getcwd(), self.there))
        self.assertEqual((self.one.fresh, self.one.restart), (True, True))
        self.assertTrue(self.same(host.speedy.read_folders(self.state)[self.ID], self.here))
        self.assertNotIn('--conversation', self.one.restart_argv())

    def test_with_no_conversation_to_go_on_with_pin_starts_a_new_one_without_asking(self):
        self.one.change_workspace(self.there)
        self.assertIsNone(self.one.menu)
        self.assertTrue(self.same(os.getcwd(), self.there))
        self.assertEqual((self.one.fresh, self.one.restart, self.one.commands), (True, True, [('reload', '/exit')]))

    def test_first_named_on_the_exit_line_of_a_pin_move_it_is_recorded_where_it_worked(self):
        self.one.change_workspace(self.there)
        # No conversation was known, so a new one started there: the exit line names the old one, still in `here`.
        self.assertTrue(self.same(os.getcwd(), self.there))
        self.one.know(self.ID)
        self.assertTrue(self.same(host.speedy.read_folders(self.state)[self.ID], self.here))
        # After the restart the conversation agy names next is in the new folder.
        self.one.restart_argv()
        self.one.know(self.OTHER)
        self.assertTrue(self.same(host.speedy.read_folders(self.state)[self.OTHER], self.there))

    def test_going_on_with_it_records_the_new_folder_and_a_failed_write_is_tried_again(self):
        self.one.conversation = self.ID
        self.one.change_workspace(self.there, True)
        self.one.know(self.ID)
        self.assertTrue(self.same(host.speedy.read_folders(self.state)[self.ID], self.there))
        tries = []
        with mock.patch.object(host.speedy, 'record_folder', lambda *args, **kw: tries.append(args) or False):
            self.one.know(self.OTHER)
            self.one.know(self.OTHER)
        self.assertEqual(len(tries), 2)
        self.one.know(self.OTHER)
        self.assertIn(self.OTHER, host.speedy.read_folders(self.state))

    def test_followed_conversation_belongs_to_the_new_folder_even_if_the_write_failed(self):
        self.one.conversation = self.ID
        with mock.patch.object(host.speedy, 'record_folder', lambda *args, **kw: False):
            self.one.change_workspace(self.there, True)
        self.one.know(self.ID)
        self.assertTrue(self.same(host.speedy.read_folders(self.state)[self.ID], self.there))

    def test_the_restart_never_names_the_conversation_twice(self):
        self.one.argv = ['--conversation', self.ID, '-c']
        self.one.conversation = self.OTHER
        argv = self.one.restart_argv()
        self.assertEqual(argv[-3:], ['-c', '--conversation', self.OTHER])
        self.assertEqual(argv.count('--conversation'), 1)
        self.assertNotIn(self.ID, argv)
        # A new conversation drops the one the command line named.
        self.one.fresh = True
        argv = self.one.restart_argv()
        self.assertNotIn('--conversation', argv)
        self.assertFalse(self.one.fresh)
        self.assertEqual(argv[-1], '-c')

    def test_reload_still_opens_the_same_conversation_in_the_same_folder(self):
        self.one.argv = ['-c']
        self.one.log.state['conversation'] = self.ID
        argv = self.one.restart_argv()
        self.assertEqual(argv[-3:], ['-c', '--conversation', self.ID])
        self.assertTrue(self.same(os.getcwd(), self.here))
        # And with nothing known, agy starts as it first did.
        self.one.log.state.clear()
        self.assertEqual(self.one.restart_argv()[-1], '-c')


class Places(unittest.TestCase):
    LIVE = {'socials': True, 'voice': ('es', 'es-AR-TomasNeural'), 'place': '~\\cli', 'branch': 'main'}

    def test_redes_voice_closer_and_the_place_as_claude_codes_bar_has_them(self):
        groups = host.buttons({}, 'emoji', self.LIVE)
        keys = [one.key for group in groups for one in group if one != '|']
        found = {one.key: one for group in groups for one in group if one != '|'}
        self.assertEqual(keys[0], 'socials')
        self.assertEqual((found['socials'].label, found['socials'].color), (' Redes ▾ ', '#f783ac'))
        self.assertEqual((found['voice'].label, found['voice'].color, found['voice'].tip),
                         (' 🗣  Tomas · ES ▾ ', '#ff6b6b', 'voz del narrador'))
        self.assertEqual(keys[-4:], ['closeall', 'exit', 'place', 'branch'])
        self.assertEqual((found['closeall'].label, found['closeall'].color, found['closeall'].tip),
                         (' 🧹 ', '#ffa94d', 'cerrar ventanas'))
        self.assertEqual((found['place'].label, found['place'].color, found['place'].tip),
                         (' ~\\cli', '#5fd7ff', 'abrir explorador'))
        open_too = host.buttons({}, 'emoji', dict(self.LIVE, exploring=True))
        self.assertEqual([one.tip for one in open_too[-1] if one != '|'], ['cerrar explorador', 'abrir repo'])
        self.assertEqual((found['branch'].label, found['branch'].color, found['branch'].tip),
                         (' ⎇ main ', '#d787ff', 'abrir repo'))
        # No accounts: no Redes; no branch: the folder ends the bar with a space.
        bare = {one.key: one for group in host.buttons({}, 'emoji', dict(self.LIVE, socials=False, branch=''))
                for one in group if one != '|'}
        self.assertNotIn('socials', bare)
        self.assertNotIn('branch', bare)
        self.assertEqual(bare['place'].label, ' ~\\cli ')

    def test_the_commits_row_sign_is_as_wide_as_the_play_signs_with_glyphs(self):
        self.assertEqual(host.nerd_text(' ≡ '), ' \uf03a' + host.GLYPH_GAP + ' ')
        for sign in (' ▶ ', ' ✦ '):
            self.assertEqual(len(host.nerd_text(' ≡ ')), len(host.nerd_text(sign)))

    def test_nerd_glyphs_for_the_voice_closer_and_branch(self):
        found = {one.key: one.label for group in host.buttons({}, 'nerd', self.LIVE) for one in group if one != '|'}
        self.assertTrue(found['voice'].startswith(' \uf075'))
        self.assertTrue(found['closeall'].startswith(' \uede4'))
        self.assertTrue(found['branch'].startswith(' \uf126'))


class MoreMenus(unittest.TestCase):
    def fake(self):
        one = object.__new__(host.Host)
        one.notes, one.acted, one.closed = [], [], []
        one.say = one.notes.append
        one.close_menu = lambda: one.closed.append(1)
        one.act = one.acted.append
        return one

    def test_more_lists_what_did_not_fit_and_presses_it(self):
        one = self.fake()
        one.dropped = [host.Button('voice', ' 🗣  Tomas · ES ▾ ', '#ff6b6b', 'voz del narrador', True)]
        rows = one.more_rows(80)
        self.assertEqual([part[0] for part in rows[0].parts], [' 🗣  Tomas · ES ▾', '  voz del narrador'])
        rows[0].action()
        self.assertEqual((one.closed, one.acted), ([1], ['voice']))

    def test_a_click_on_the_branch_opens_the_repositorys_page_once_for_a_double_click_or_the_bar_says_there_is_none(self):
        one, said, opened, page, clock = self.fake(), [], [], ['https://github.com/ana/fotos'], [100.0]
        one.rows, one.cols, one.menu, one.explorer = 30, 120, None, None
        one.placed = [host.Button('branch', ' ⎇ main ', '#d787ff', 'abrir repo')]
        one.placed[0].start = 5
        one.flash = lambda key, note='': said.append(note or key)
        del one.act
        saved = (host.speedy.open_link, host.speedy.repo_page_in, host.time.monotonic, host.threading.Thread,
                 host.os.getcwd)
        host.speedy.open_link, host.speedy.repo_page_in = opened.append, lambda cwd: page[0] if cwd == os.getcwd() else None
        host.time.monotonic = lambda: clock[0]
        # Done at once: the real one is another thread's.
        host.threading.Thread = lambda target, args=(), daemon=None: types.SimpleNamespace(start=lambda: target(*args))

        def click(later):
            clock[0] += later
            one.mouse(0, 8, one.bar_row(), True, 'press')
            one.mouse(0, 8, one.bar_row(), False, 'release')
        try:
            click(0)
            click(0.15)
            self.assertEqual((opened, said), (['https://github.com/ana/fotos'], ['branch', 'branch']))
            click(3)
            self.assertEqual(len(opened), 2)
            page[0] = ''
            click(3)
            self.assertEqual((len(opened), said[-1]), (2, 'speedy: este repo no tiene una página web'))
            # Nothing opened: the next click asks again at once.
            page[0] = None
            click(1)
            self.assertEqual((len(opened), said[-1]), (2, 'speedy: no pude leer los remotos de este repo'))
            page[0] = 'https://github.com/ana/fotos'
            click(1)
            self.assertEqual(len(opened), 3)
            # Another folder's page is another one: the pause is not its own.
            host.os.getcwd = lambda: 'C:/otra'
            host.speedy.repo_page_in = lambda cwd: 'https://github.com/ana/' + cwd
            click(1)
            self.assertEqual(opened[3:], ['https://github.com/ana/C:/otra'])
            # One that fails late leaves the pause of the folder clicked after it alone.
            def late(cwd):
                one.repo_asked = 'C:/nueva', clock[0]
                return None
            host.speedy.repo_page_in = late
            click(3)
            self.assertEqual(one.repo_asked, ('C:/nueva', clock[0]))
        finally:
            host.speedy.open_link, host.speedy.repo_page_in, host.time.monotonic, host.threading.Thread, host.os.getcwd = saved

    def test_redes_rows_open_the_profile(self):
        one = self.fake()
        one.socials = host.speedy.linked_accounts({'github': 'corbaz', 'x': 'yo', 'reddit': 'r1'})
        rows = one.social_rows(96)
        menu = host.Menu('socials', 'Redes', '#f783ac', lambda width: rows)
        menu.lay_out(28, 100)
        opened = []
        saved = host.speedy.open_link
        host.speedy.open_link = opened.append
        try:
            where = menu.hit(menu.left + 3, menu.top + 1)
            self.assertEqual(where[0], 'part')
            where[1]()
        finally:
            host.speedy.open_link = saved
        self.assertEqual(opened, ['https://github.com/corbaz'])
        self.assertIn('GH', rows[0].parts[0][0])
        one.socials = []
        self.assertIn('Todavía no hay redes', one.social_rows(96)[0].parts[0][0])

    def test_voice_menu_tabs_gender_and_pick(self):
        one = self.fake()
        folder = tempfile.mkdtemp()
        try:
            one.settings = host.speedy.Settings(folder)
            one.settings.picks = {'es': 'es-AR-ElenaNeural', 'active': 'es'}
            one.voice = ('es', 'es-AR-ElenaNeural')
            one.voice_tab, one.voice_gender, one.voice_page = 'es', 'Female', 0
            one.sampler = host.speedy.Sampler(lambda: None)
            one.show_menu = lambda key=None: None
            one.voices = host.speedy.voices_of('es-AR-ElenaNeural Female\nes-AR-TomasNeural Male\n'
                                               'es-MX-DaliaNeural Female\nen-US-AvaNeural Female\n')
            rows = one.voice_rows(96)
            tabs = ''.join(part[0] for part in rows[0].parts)
            self.assertIn(' Español ▶ ', tabs)
            self.assertIn(' Inglés ', tabs)
            switch = ''.join(part[0] for part in rows[1].parts if part[0].strip())
            self.assertIn('♀\ufe0e Mujeres  2', switch)
            self.assertIn('♂\ufe0e Hombres  1', switch)
            cells_text = [part[0] for part in rows[3].parts]
            self.assertTrue(cells_text[1].startswith(' ● Elena  Argentina'))
            self.assertTrue(cells_text[3].startswith(' ♪ Dalia  México'))
            # The name picks it: its language narrated in, kept in agy's settings.
            rows[3].actions[3]()
            self.assertEqual(one.settings.picks, {'es': 'es-MX-DaliaNeural', 'active': 'es'})
            self.assertEqual(one.voice, ('es', 'es-MX-DaliaNeural'))
            self.assertEqual(one.notes, ['el narrador ahora habla en Español, con Dalia · México'])
            # Another tab shows its voices.
            one.voice_view(tab='en')
            self.assertIn(' ♪ Ava', one.voice_rows(96)[3].parts[1][0])
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_closer_ends_every_popup_but_the_explorer(self):
        one = self.fake()
        stopped, killed = [], []
        one.narrator = type('Voice', (), {'silence': lambda self: stopped.append('voice')})()
        one.sampler = type('Sampler', (), {'stop': lambda self: stopped.append('sample')})()
        one.copies, one.previews, one.viewer = 'copies', ['preview'], 'viewer'
        one.explorer = 'explorer'
        saved = host.speedy.kill
        host.speedy.kill = killed.append
        try:
            one.close_all()
        finally:
            host.speedy.kill = saved
        self.assertEqual((one.closed, stopped, killed), ([1], ['voice', 'sample'], ['copies', 'preview', 'viewer']))
        self.assertEqual((one.copies, one.previews, one.viewer, one.explorer), (None, [], None, 'explorer'))


class ExplorerPanel(unittest.TestCase):
    def fake(self):
        """A host with a window that writes into a list, a pty that remembers its sizes and no menu."""
        one = object.__new__(host.Host)
        one.viewer_sounds, one.narrator = False, host.speedy.Narrator(lambda: None, lambda note: None, lambda: {})
        one.sampler = host.speedy.Sampler(lambda: None)
        one.written, one.sizes, one.notes = [], [], []
        one.console = type('Window', (), {'write': lambda self, text: one.written.append(text)})()
        one.pty = type('Pty', (), {'setwinsize': lambda self, rows, cols: one.sizes.append((rows, cols))})()
        one.lock, one.menu, one.explorer, one.rows, one.cols = threading.Lock(), None, None, 30, 160
        one.mirror = host.Mirror(29, 160)
        one.redraw = lambda: None
        one.close_menu = lambda: None
        one.say = one.notes.append
        one.settings = type('Settings', (), {'icons': 'emoji'})()
        patch = mock.patch.object(host.explorer_module(), 'known_hosts', return_value=[])
        patch.start()
        self.addCleanup(patch.stop)
        return one

    def test_the_panel_ends_over_agys_prompt_and_its_rules_go_on_under_it(self):
        """As Claude Code's explorer: down to the prompt's first line, the prompt's box as wide as the window."""
        one = self.fake()
        one.notices_on = one.status_on = False
        drawn = []
        one.explorer = type('Explorer', (), {
            'draw': lambda self, left, height, width: drawn.append((left, height, width)) or '<panel>'})()
        width = host.explorer_module().panel_width(160)
        agy = 160 - width
        one.mirror = host.Mirror(29, agy)
        rule = '\x1b[38;2;60;64;67m' + '─' * agy + '\x1b[0m'
        one.mirror.feed('\x1b[H' + '\r\n'.join(['hola'] + [''] * 23 + [rule, '> escribo', 'acá', rule, '? ayuda']))
        text = one.panel()
        # Rows 25..28 hold the prompt: the panel takes 24, its rules go on to the window's edge.
        self.assertEqual(drawn, [(agy + 1, 24, width)])
        self.assertIn('\x1b[25;%dH' % (agy + 1), text)
        self.assertIn('─' * width, text)
        self.assertEqual(text.count('─' * width), 2)
        self.assertIn('\x1b[38;2;60;64;67m' + '─' * width, text)
        # Without agy's prompt (a panel of agy's), all its rows.
        one.mirror = host.Mirror(29, agy)
        one.mirror.feed('\x1b[Hlista\r\n  ↑/↓ Navigate')
        drawn[:] = []
        one.panel()
        self.assertEqual(drawn, [(agy + 1, 29, width)])

    def reads(self, one, chunks):
        """agy's output read as its pty gives it: each of `chunks`, then its end."""
        chunks = list(chunks)

        def read(size):
            if not chunks:
                raise EOFError
            return chunks.pop(0)
        one.pty = type('Pty', (), {'read': lambda self, size: read(size), 'isalive': lambda self: False})()
        one.filter, one.tail, one.conversation, one.heard = host.OutputFilter(), '', None, {}
        one.notices_on = one.status_on = False
        one.copy_output()

    def window(self):
        """A window's row 30 cells wide: agy's 20 columns, then 10 of the explorer's panel."""
        import pyte
        screen = pyte.Screen(30, 2)
        stream = pyte.Stream(screen)
        stream.feed('abcdefghijklmnopqrst' + 'PANEL-ROW!')
        return stream, lambda: ''.join(screen.buffer[0][x].data for x in range(30)), screen

    def test_agy_deleting_characters_does_not_pull_the_panel_into_its_columns(self):
        """Unfenced, the delete moved the whole row left: the panel's first cells came into agy's columns,
        where agy takes them for empty, and a file's name stayed there, left of the panel."""
        stream, row, screen = self.window()
        stream.feed(host.fenced('\x1b[1;3H\x1b[4P', 21))
        # agy's columns as it has them, and the panel from its own first column still.
        self.assertEqual((row()[:20], row()[20:26]), ('abghijklmnopqrst    ', 'PANEL-'))
        self.assertEqual((screen.cursor.y, screen.cursor.x), (0, 2))
        # One with no count, and one of more cells than agy has left: its row empties, the panel stays out.
        stream, row, _ = self.window()
        stream.feed(host.fenced('\x1b[1;3H\x1b[P', 21))
        self.assertEqual((row()[:20], row()[20:29]), ('abdefghijklmnopqrst ', 'PANEL-ROW'))
        stream, row, _ = self.window()
        stream.feed(host.fenced('\x1b[1;3H\x1b[50P', 21))
        self.assertEqual(row()[:20], 'ab' + ' ' * 18)

    def test_agy_inserting_characters_does_not_push_its_own_into_the_panel(self):
        stream, row, screen = self.window()
        stream.feed(host.fenced('\x1b[1;3H\x1b[4@', 21))
        self.assertEqual((row()[:20], row()[20:26]), ('ab    cdefghijklmnop', 'PANEL-'))
        self.assertEqual((screen.cursor.y, screen.cursor.x), (0, 2))

    def test_only_deletes_and_inserts_of_characters_are_fenced(self):
        text = 'hola\x1b[4X\x1b[2K\x1b[3M\x1b[2L\x1bPq\x1b\\\x1b[1;2H'
        self.assertEqual(host.fenced(text, 21), text)

    def test_agys_deletes_reach_the_window_fenced_and_its_copy_as_they_came(self):
        one = self.fake()
        one.explorer = type('Explorer', (), {'draw': lambda self, left, height, width: '<panel>'})()
        agy = one.agy_cols()
        one.mirror = host.Mirror(29, agy)
        self.reads(one, ['\x1b[1;1Habcdef\x1b[1;3H\x1b[2P'])
        self.assertIn('\x1b7\x1b[%dG\x1b[2@\x1b8\x1b[2P' % (agy + 1), ''.join(one.written))
        self.assertEqual(''.join(one.mirror.screen.buffer[0][x].data for x in range(6)), 'abef  ')
        # With the explorer closed agy has the whole row: its delete goes as it came.
        one.explorer, one.mirror = None, host.Mirror(29, 160)
        one.written[:] = []
        self.reads(one, ['\x1b[2P'])
        self.assertEqual(''.join(one.written), '\x1b[2P')

    def test_the_panel_follows_agys_prompt_in_the_read_that_moved_it(self):
        """Drawn only before the copy had the read, the panel kept the box of the read before: a prompt
        grown by two rows had the tree's last names beside it until agy wrote again."""
        one = self.fake()
        heights = []
        one.explorer = type('Explorer', (), {
            'draw': lambda self, left, height, width: heights.append(height) or '<panel>'})()
        agy = one.agy_cols()
        one.mirror = host.Mirror(29, agy)
        rule = '─' * agy
        first = '\x1b[H' + '\r\n'.join([''] * 26 + [rule, '> ', rule])
        second = '\x1b[25;1H' + '\r\n'.join([rule, '> uno', '  dos', '  tres', rule])
        self.reads(one, [first, second, '\x1b[1;1Hhola'])
        # Each read draws the panel at once, where the box was; then again only when the read moved the box.
        self.assertEqual(heights, [29, 26, 26, 24, 24])

    def test_the_explorers_cross_takes_the_panel_away_and_agy_is_as_wide_as_the_window(self):
        folder = tempfile.mkdtemp()
        try:
            one = self.fake()
            saved = os.getcwd()
            os.chdir(folder)
            try:
                one.toggle_explorer()
            finally:
                os.chdir(saved)
            self.assertEqual(one.explorer.click(159, 1, 0), ('close',))
            one.mouse(0, 159, 1, True, '')
            deadline = time.time() + 5
            while one.explorer is not None and time.time() < deadline:
                time.sleep(0.01)
            self.assertIsNone(one.explorer)
            self.assertEqual(sizes_last(one), (29, 160))
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_folder_on_the_bar_closes_and_opens_the_panel_and_agy_gets_the_rest(self):
        folder = tempfile.mkdtemp()
        try:
            one = self.fake()
            saved = os.getcwd()
            os.chdir(folder)
            try:
                one.toggle_explorer()
            finally:
                os.chdir(saved)
            width = host.explorer_module().panel_width(160)
            self.assertEqual(one.sizes[-1], (29, 160 - width))
            self.assertEqual(one.agy_cols(), 160 - width)
            self.assertIn('\x1b[1;%dH' % (160 - width + 1), one.written[-1])
            # A press on the panel is the explorer's; the bar's folder takes it away: agy as wide as the window.
            clicked = []
            one.explorer.click = lambda x, y, button, ctrl=False: clicked.append((x, y, button, ctrl))
            one.mouse(0, 158, 6, True, '')
            self.assertEqual(clicked, [(158, 6, 0, False)])
            one.toggle_explorer()
            self.assertIsNone(one.explorer)
            self.assertEqual(sizes_last(one), (29, 160))
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_the_explorer_starts_open_and_agy_is_started_narrowed(self):
        folder = os.path.realpath(tempfile.mkdtemp())
        try:
            one = self.fake()
            saved = os.getcwd()
            os.chdir(folder)
            try:
                one.open_explorer()
            finally:
                os.chdir(saved)
            width = host.explorer_module().panel_width(160)
            self.assertIsNotNone(one.explorer)
            self.assertEqual(os.path.normcase(one.explorer.cwd), os.path.normcase(os.path.normpath(folder)))
            self.assertEqual((one.agy_cols(), one.mirror.cols if hasattr(one.mirror, 'cols') else 160 - width),
                             (160 - width, 160 - width))
            # The first redraw draws the panel at the right of agy, over its whole height.
            drawn = one.panel()
            self.assertIn('\x1b[1;%dH' % (160 - width + 1), drawn)
            self.assertIn('\x1b[29;%dH' % (160 - width + 1), drawn)
            one.explorer.close()
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_run_starts_it_open_before_agy(self):
        order = []
        one = object.__new__(host.Host)
        one.console = type('Window', (), {'raw': lambda self: order.append('raw'), 'on_close': lambda self, f: None,
                                           'write': lambda self, text: None, 'restore': lambda self: None})()
        one.watcher = None
        one.open_explorer = lambda: order.append('explorer')
        one.agy_argv = lambda: ['agy']
        one.spawn = lambda argv: order.append('spawn') or (_ for _ in ()).throw(SystemExit)
        one.done, one.lock, one.tail, one.restart = threading.Event(), threading.Lock(), '', False
        one.region, one.redraw, one.panel = lambda: '', lambda: None, lambda: ''
        one.closing = threading.Event()
        one.release = lambda: None
        one.resume_command = lambda: ''
        saved = host.tie_children
        host.tie_children = lambda: None
        saved_watch = host.speedy.watch_clipboard
        host.speedy.watch_clipboard = lambda: None
        try:
            with self.assertRaises(SystemExit):
                one.run()
        finally:
            host.tie_children = saved
            host.speedy.watch_clipboard = saved_watch
        self.assertEqual(order, ['raw', 'explorer', 'spawn'])

    def test_the_pointer_and_a_ctrl_press_reach_the_explorer_and_a_move_draws_it_again(self):
        one = self.fake()
        seen, drawn = [], []
        one.explorer = type('Explorer', (), {
            'focused': False, 'menu': None,
            'pointer': lambda self, x, y, left_down=False: seen.append(('pointer', x, y, left_down)) or x > 100,
            'click': lambda self, x, y, button, ctrl=False: seen.append(('click', x, y, button, ctrl)),
            'release': lambda self: seen.append('release')})()
        one.draw_explorer = lambda: drawn.append(1)
        one.hover = lambda x, y: None
        one.filter = type('Filter', (), {'mouse': set()})()
        one.explorer_did = lambda action: None
        # A move without a button, then one with the left held, over the panel: it draws again; off it, not.
        one.mouse(35, 150, 10, True, '')
        one.mouse(32, 20, 10, True, '')
        self.assertEqual(seen, [('pointer', 150, 10, False), ('pointer', 20, 10, True)])
        self.assertEqual(drawn, [1])
        # Ctrl is bit 16 of the button: the press is a left one with ctrl.
        seen.clear()
        one.mouse(16, 150, 10, True, '')
        one.mouse(16, 150, 10, False, '')
        self.assertEqual(seen, [('click', 150, 10, 0, True), 'release'])

    def test_a_menu_item_runs_off_the_input_thread_and_what_it_says_is_done(self):
        one = self.fake()
        ran = []
        one.explorer = type('Explorer', (), {
            'run_tool': lambda self, tool, path: ran.append((tool, path)) or ('say', 'listo')})()
        one.draw_explorer = lambda: None
        one.explorer_tool('copy', 'C:\\x')
        time.sleep(0.2)
        self.assertEqual((ran, one.notes), ([('copy', 'C:\\x')], ['listo']))

    def test_the_explorers_popup_gets_no_title_and_no_arrows_of_the_commits(self):
        one = self.fake()
        envs = []
        one.explorer = type('Explorer', (), {'mark_viewed': lambda self, path: None,
                                             'unmark_viewed': lambda self, path=None: None})()
        one.draw_explorer = lambda: None
        one.viewer, one.sign, one.voice = None, lambda: {}, ('es', 'voz')
        saved = host.speedy.spawn, host.speedy.lines_of
        host.speedy.spawn = lambda script, env: envs.append(env) or type('Popup', (), {'poll': lambda self: 0})()
        host.speedy.lines_of = lambda process: iter(['shown'])
        try:
            one.view_file('C:\\x\\one.txt', ['C:\\x\\two.txt'])
        finally:
            host.speedy.spawn, host.speedy.lines_of = saved
        self.assertEqual(envs[0]['SPEEDY_SIBLINGS'], '1')
        self.assertNotIn('SPEEDY_TITLE', envs[0])
        self.assertNotIn('SPEEDY_STEPS', envs[0])

    def test_an_arrow_to_a_file_of_another_kind_opens_it_in_a_popup_that_takes_the_place_of_the_one_before(self):
        one, did = self.fake(), []
        one.explorer, one.viewer, one.sign, one.voice = None, None, lambda: {}, ('es', 'voz')
        picture, closed = 'C:\\x\\foto.png', threading.Event()

        def spawn(script, env):
            did.append('open ' + env['SPEEDY_FILE'][-4:])
            return env['SPEEDY_FILE'][-4:]

        def lines(process):
            yield 'shown'
            if process == '.mp4':
                yield 'media playing'
                yield 'next ' + base64.b64encode(picture.encode()).decode()
                closed.wait(5)
            else:
                did.append(('sounds', one.viewer_sounds))

        def kill(process):
            if process is not None:
                did.append('close ' + process)
                closed.set()
        with mock.patch.object(host.speedy, 'spawn', spawn), mock.patch.object(host.speedy, 'lines_of', lines), \
                mock.patch.object(host.speedy, 'kill', kill):
            one.view_file('C:\\x\\boca.mp4')
            for _ in range(100):
                if one.viewer is None and len(did) > 3:
                    break
                time.sleep(0.02)
        # The video stays up until the picture is, and nothing sounds from then on.
        self.assertEqual(did, ['open .mp4', 'open .png', 'close .mp4', ('sounds', False)])

    def test_the_popup_an_arrow_was_pressed_in_goes_too_when_the_one_to_take_its_place_never_comes_up(self):
        picture = 'C:\\x\\foto.png'
        for fails in (True, False):
            with self.subTest('it does not start' if fails else 'it ends before it is up'):
                one, did, closed = self.fake(), [], threading.Event()
                one.explorer, one.viewer, one.sign, one.voice = None, None, lambda: {}, ('es', 'voz')

                def spawn(script, env):
                    if env['SPEEDY_FILE'] == picture:
                        did.append('open .png')
                        if fails:
                            raise OSError('no')
                    return env['SPEEDY_FILE'][-4:]

                def lines(process):
                    if process == '.mp4':
                        yield 'shown'
                        yield 'next ' + base64.b64encode(picture.encode()).decode()
                        closed.wait(5)

                def kill(process):
                    if process is not None:
                        did.append('close ' + process)
                        closed.set()
                with mock.patch.object(host.speedy, 'spawn', spawn), mock.patch.object(host.speedy, 'lines_of', lines), \
                        mock.patch.object(host.speedy, 'kill', kill):
                    one.view_file('C:\\x\\boca.mp4')
                    for _ in range(100):
                        if len(did) > 1 and one.viewer is None and not one.viewer_sounds:
                            break
                        time.sleep(0.02)
                self.assertEqual((did, one.viewer, one.viewer_sounds), (['open .png', 'close .mp4'], None, False))

    def test_a_video_opened_takes_the_voice_and_the_answers_wait_for_its_end_or_its_popups(self):
        one, did = self.fake(), []
        one.explorer, one.viewer, one.viewer_sounds = None, None, False
        one.sign, one.voice = lambda: {}, ('es', 'voz')
        one.narrator = type('Voice', (), {'stop': lambda self: did.append('stop'),
                                          'read_waiting': lambda self: did.append(('free', not one.viewer_sounds))})()
        one.sampler = type('Sampler', (), {'stop': lambda self: did.append('sample')})()
        says = []

        def lines(process):
            for said in says:
                did.append(said)
                yield said
        with mock.patch.object(host.speedy, 'spawn', lambda script, env: type('Popup', (), {'poll': lambda self: 0})()), \
                mock.patch.object(host.speedy, 'lines_of', lines), mock.patch.object(host.speedy, 'kill', lambda process: None):
            says[:] = ['shown', 'media playing', 'media paused', 'media ended', 'media playing']
            one.view_file('C:\\x\\boca.mp4')
            self.assertEqual(did, ['sample', 'stop', 'shown', 'media playing', 'media paused', 'media ended', ('free', True),
                                   'media playing', 'sample', 'stop', ('free', True)])
            did.clear()
            says[:] = ['shown']
            one.view_file('C:\\x\\foto.png')
            self.assertNotIn('stop', did)
        self.assertEqual((one.viewer, one.viewer_sounds), (None, False))

    def test_the_viewer_marks_the_file_it_shows_and_the_mark_goes_when_the_popup_closes(self):
        one = self.fake()
        marks = []
        second = 'C:\\x\\two.txt'
        one.explorer = type('Explorer', (), {
            'mark_viewed': lambda self, path: marks.append(('mark', path)),
            'unmark_viewed': lambda self, path=None: marks.append(('unmark', path))})()
        one.draw_explorer = lambda: None
        one.viewer = None
        one.sign = lambda: {}
        one.voice = ('es', 'voz')
        saved = host.speedy.spawn, host.speedy.lines_of
        host.speedy.spawn = lambda script, env: type('Popup', (), {'poll': lambda self: 0})()
        host.speedy.lines_of = lambda process: iter(['shown', 'viewing ' + base64.b64encode(second.encode()).decode()])
        try:
            one.view_file('C:\\x\\one.txt')
        finally:
            host.speedy.spawn, host.speedy.lines_of = saved
        self.assertEqual(marks, [('mark', 'C:\\x\\one.txt'), ('mark', second), ('unmark', second)])
        self.assertIsNone(one.viewer)


def sizes_last(one):
    return one.sizes[-1]


class Reports(unittest.TestCase):
    def test_the_windows_answers_go_to_agy_and_leave_the_menu_open(self):
        one = object.__new__(host.Host)
        sent, closed = [], []
        one.menu = host.Menu('settings', 'x', '#ffffff', lambda width: [])
        one.forward = sent.append
        one.close_menu = lambda: closed.append(1)
        one.menu_keys('\x1b[26;3R\x1b[?1;2c')
        self.assertEqual((sent, closed), (['\x1b[26;3R', '\x1b[?1;2c'], []))
        one.menu_keys('a')
        self.assertEqual((sent[-1], closed), ('a', [1]))


class Launch(unittest.TestCase):
    """`agy` typed in a terminal: the host for agy's screen, agy alone for the rest."""

    def test_the_screen_is_wanted_only_in_a_terminal_without_a_subcommand_or_a_print(self):
        for argv in ([], ['-c'], ['--conversation', Resume.ID], ['--model', 'x'], ['-i', 'hola']):
            self.assertTrue(host.screen_wanted(argv, tty=True, env={}), argv)
        for argv in (['conversations', 'list'], ['update'], ['-p', 'hola'], ['--print=hola'], ['--help'], ['-h'],
                     ['--output-format', 'json']):
            self.assertFalse(host.screen_wanted(argv, tty=True, env={}), argv)
        self.assertFalse(host.screen_wanted([], tty=False, env={}))
        self.assertFalse(host.screen_wanted([], tty=True, env={'SPEEDY_AGY_PLAIN': '1'}))

    def test_agy_itself_is_found_past_the_launcher(self):
        folder = tempfile.mkdtemp()
        try:
            shims, real = os.path.join(folder, 'bin'), os.path.join(folder, 'real')
            name = 'agy.exe' if sys.platform == 'win32' else 'agy'
            for where in (shims, real):
                os.makedirs(where)
                with open(os.path.join(where, name), 'w') as file:
                    file.write('')
                os.chmod(os.path.join(where, name), 0o755)
            found = host.real_agy(os.pathsep.join([shims, real]), shims, own='')
            self.assertEqual(os.path.normcase(found), os.path.normcase(os.path.join(real, name)))
            # Its own place first, where agy's installer puts it.
            self.assertEqual(host.real_agy(shims, shims, own=os.path.join(real, name)), os.path.join(real, name))
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_a_subcommand_goes_to_agy_alone(self):
        ran, saved = [], host.run_plain
        host.run_plain = lambda argv: ran.append(argv) or 7
        try:
            self.assertEqual(host.main(['conversations', 'list']), 7)
            self.assertEqual(ran, [['conversations', 'list']])
        finally:
            host.run_plain = saved

    def test_with_the_launcher_installed_the_way_back_is_plain_agy(self):
        folder = tempfile.mkdtemp()
        saved = host.SHIM_DIR
        host.SHIM_DIR = folder
        try:
            with open(os.path.join(folder, host.SHIM_NAME), 'w') as file:
                file.write('')
            one = object.__new__(host.Host)
            one.conversation = Resume.ID
            self.assertEqual(one.resume_command(), 'agy --conversation ' + Resume.ID)
        finally:
            host.SHIM_DIR = saved
            shutil.rmtree(folder, ignore_errors=True)


class Resume(unittest.TestCase):
    ID = '6e1e864d-966f-413b-9eba-bf975d1f3321'

    def setUp(self):
        self.saved_shims = host.SHIM_DIR
        host.SHIM_DIR = os.path.join(tempfile.gettempdir(), 'speedy-no-launcher')

    def tearDown(self):
        host.SHIM_DIR = self.saved_shims

    def test_leaving_clears_the_window_says_the_command_and_copies_it(self):
        done = []
        one = object.__new__(host.Host)
        one.console = type('Window', (), {'raw': lambda self: None, 'on_close': lambda self, f: None,
                                           'write': lambda self, text: done.append(('write', text)),
                                           'restore': lambda self: done.append(('restore', ''))})()
        one.watcher = None
        one.open_explorer = lambda: None
        one.agy_argv = lambda: ['agy']
        one.spawn = lambda argv: (_ for _ in ()).throw(SystemExit)
        one.done, one.lock, one.tail, one.restart = threading.Event(), threading.Lock(), '', False
        one.region, one.redraw, one.panel = lambda: '', lambda: None, lambda: ''
        one.closing = threading.Event()
        one.release = lambda: None
        one.resume_command = lambda: 'agy --conversation ' + self.ID
        one.launched = os.getcwd()
        saved = host.tie_children, host.speedy.watch_clipboard, host.speedy.put_text
        host.tie_children = lambda: None
        host.speedy.watch_clipboard = lambda: None
        host.speedy.put_text = lambda text: done.append(('copy', text))
        try:
            with self.assertRaises(SystemExit):
                one.run()
        finally:
            host.tie_children, host.speedy.watch_clipboard, host.speedy.put_text = saved
        command = 'agy --conversation ' + self.ID
        self.assertEqual([kind for kind, _ in done][-2:], ['restore', 'copy'])
        written = ''.join(text for kind, text in done if kind == 'write')
        self.assertIn('Para volver a esta conversación:', written)
        self.assertGreater(written.rindex(command), written.rindex('\x1b[2J\x1b[H'))
        self.assertEqual(done[-1], ('copy', command))

    def test_a_conversation_moved_to_another_folder_is_reopened_there(self):
        command = 'agy --conversation ' + self.ID
        self.assertEqual(host.from_folder(command, 'C:/A', 'c:\\a\\', windows=True), command)
        self.assertEqual(host.from_folder(command, 'C:/B', 'C:\\A', windows=True), 'cd C:\\B; ' + command)
        self.assertEqual(host.from_folder(command, "C:/Mis cosas/it's", 'C:\\A', windows=True),
                         "cd 'C:\\Mis cosas\\it''s'; " + command)
        self.assertEqual(host.from_folder(command, '/Users/me/b', '/Users/me/a', windows=False),
                         'cd /Users/me/b; ' + command)
        self.assertEqual(host.from_folder(command, "/tmp/my dir/it's", '/tmp', windows=False),
                         "cd '/tmp/my dir/it'\\''s'; " + command)
        # PowerShell reads a typographic quote as a quote; a POSIX shell a bare \\ as an escape; a name with an
        # escape sequence is never written.
        self.assertEqual(host.from_folder(command, 'C:/x\u2019; calc; \u2019', 'C:\\A', windows=True),
                         "cd 'C:\\x\u2019\u2019; calc; \u2019\u2019'; " + command)
        self.assertEqual(host.from_folder(command, '/tmp/a\\b', '/tmp', windows=False), "cd '/tmp/a\\b'; " + command)
        self.assertEqual(host.from_folder(command, '/tmp/a\x1b[2Jb', '/tmp', windows=False), command)
        # Capitals part folders outside Windows; no command stays none.
        self.assertEqual(host.from_folder(command, '/Users/me/A', '/Users/me/a', windows=False),
                         'cd /Users/me/A; ' + command)
        self.assertEqual(host.from_folder('', 'C:/B', 'C:\\A', windows=True), '')

    def test_answers_wait_until_agy_takes_its_keys_raw(self):
        one = object.__new__(host.Host)
        sent = []
        one.send = sent.append
        one.hold_lock, one.holding, one.held = threading.Lock(), 0, []
        one.pty = object()
        one.agy_ready, one.early = False, []
        # The host's answer and the window's, before agy is raw: kept, in their order; a key goes.
        one.answer('\x1b[?2026;2$y')
        one.forward('\x1b]11;rgb:0c0c/0c0c/0c0c\x1b\\')
        one.forward('a')
        self.assertEqual(sent, ['a'])
        one.ready_up(object())
        self.assertEqual(sent, ['a'])
        one.ready_up(one.pty)
        self.assertEqual(sent, ['a', '\x1b[?2026;2$y\x1b]11;rgb:0c0c/0c0c/0c0c\x1b\\'])
        one.answer('\x1b[26;3R')
        self.assertEqual(sent[-1], '\x1b[26;3R')
        self.assertTrue(host.RAW_SIGNS.search('\x1b[>4m\x1b[?1049h\x1b[?5W'))

    def test_a_run_of_pointer_moves_is_cut_to_its_last(self):
        move = lambda x: ('mouse', (35, x, 5, True, ''))  # noqa: E731
        press = ('mouse', (0, 9, 5, True, ''))
        self.assertEqual(host.moves_merged([move(1), move(2), move(3), ('keys', 'a'), move(4), press, move(5)]),
                         [move(3), ('keys', 'a'), move(4), press, move(5)])

    def test_answers_kept_go_in_the_order_agy_asked(self):
        kept = ('\x1b[?61;4c\x1b]11;rgb:0c0c/0c0c/0c0c\x1b\\\x1b[?2026;2$y\x1b[?2027;3$y\x1b[?5u')
        self.assertEqual(host.in_asked_order(kept), '\x1b[?61;4c\x1b[?2026;2$y\x1b[?2027;3$y'
                         '\x1b]11;rgb:0c0c/0c0c/0c0c\x1b\\\x1b[?5u')

    def test_the_window_says_how_to_come_back(self):
        said = re.sub('\x1b\\[[0-9;]*m', '', host.goodbye('speedy-agy.cmd --conversation ' + self.ID))
        self.assertEqual(said, 'Para volver a esta conversación:\r\n  speedy-agy.cmd --conversation %s\r\n\r\n' % self.ID)
        self.assertEqual(host.goodbye(''), '')

    @unittest.skipIf(sys.platform != 'win32', 'the launcher is a .cmd on Windows')
    def test_a_launcher_with_a_space_is_quoted_for_powershell(self):
        one = object.__new__(host.Host)
        one.conversation = self.ID
        saved = os.path.abspath
        os.path.abspath = lambda path: 'C:\\Mis cosas\\agy\\host.py' if path == host.__file__ else saved(path)
        try:
            self.assertEqual(one.resume_command(), '& "C:\\Mis cosas\\agy\\speedy-agy.cmd" --conversation ' + self.ID)
        finally:
            os.path.abspath = saved


class Leave(unittest.TestCase):
    """hooks/leave.py: what Claude Code's mod starts to leave the terminal cleared with the command back."""
    ID = '8fae1f6f-7a26-4e6c-8c92-57a63b36f96b'

    def leave(self):
        import importlib.util
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(host.__file__))), 'hooks', 'leave.py')
        spec = importlib.util.spec_from_file_location('leave', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_only_a_command_back_to_a_session_is_taken(self):
        leave = self.leave()
        back = 'claude --resume ' + self.ID
        for text, taken in ((back, True), ('cd C:\\tmp\\b; ' + back, True), ("cd 'C:\\Mis cosas\\it''s'; " + back, True),
                            ("cd '/tmp/my dir/it'\\''s'; " + back, True), ('cd /Users/me/b; ' + back, True),
                            ('calc', False), (back + '; calc', False), ('cd C:\\b; calc; ' + back, False),
                            ("cd '/tmp/a\x1b[2Jb'; " + back, False), ('', False)):
            self.assertEqual(bool(leave.COMMAND.fullmatch(text)), taken, text)
        self.assertEqual(leave.main(['calc']), 2)
        self.assertEqual(leave.main(['--wait', 'x', back]), 2)
        self.assertEqual(leave.main(['--wait', '1', 'calc']), 2)

    def test_the_screen_is_cleared_and_the_command_written_below_how_to_come_back(self):
        leave = self.leave()
        said = leave.farewell('claude --resume ' + self.ID)
        self.assertIn('\x1b[2J\x1b[H', said)
        self.assertGreater(said.index('Para volver a esta conversación:'), said.index('\x1b[2J'))
        self.assertGreater(said.index('claude --resume ' + self.ID), said.index('Para volver'))
        self.assertEqual(leave.farewell(''), leave.CLEAR)

    def test_claude_code_is_found_past_pythons_own_launcher(self):
        leave = self.leave()
        self.assertEqual(leave.claude_pid([(10, 'python.exe'), (20, 'claude.exe'), (30, 'pwsh.exe')]), 20)
        self.assertEqual(leave.claude_pid([(10, '/Users/me/.local/bin/claude'), (30, 'zsh')]), 10)
        # Run by node, under no name of its own: the nearest ancestor that is not Python's launcher.
        self.assertEqual(leave.claude_pid([(10, 'python.exe'), (20, 'node.exe'), (30, 'pwsh.exe')]), 20)

    def test_the_waiter_starts_with_claude_codes_pid_and_the_command_and_outlives_it(self):
        leave = self.leave()
        started = []
        leave.tty_of = lambda pid: '/dev/ttys001'
        leave.start('claude --resume ' + self.ID, popen=lambda argv, **options: started.append((argv, options)), parent=77)
        argv, options = started[0]
        self.assertEqual(argv[1:5], [os.path.abspath(leave.__file__), '--wait', '77', 'claude --resume ' + self.ID])
        if sys.platform == 'win32':
            self.assertTrue(options['creationflags'] & 0x00000200)
        else:
            self.assertIs(options['preexec_fn'], os.setpgrp)
            self.assertEqual(argv[5], '/dev/ttys001')


class HeldAnswers(unittest.TestCase):
    def test_the_windows_answers_are_not_held_with_the_keys(self):
        one = object.__new__(host.Host)
        one.hold_lock, one.holding, one.held, sent = threading.Lock(), 1, [], []
        one.send = sent.append
        one.forward('a\x1b[6;30;9t\x1b]11;rgb:0c0c/0c0c/0c0c\x1b\\b')
        self.assertEqual(sent, ['\x1b[6;30;9t', '\x1b]11;rgb:0c0c/0c0c/0c0c\x1b\\'])
        self.assertEqual(one.held, ['ab'])


class Footer(unittest.TestCase):
    """The status line over the bar and the notices under it, each as ⚙ has it."""

    def fake(self, status_on, notices_on):
        one = object.__new__(host.Host)
        written = []
        one.console = type('Window', (), {'write': lambda self, text: written.append(text)})()
        one.lock, one.rows, one.cols = threading.Lock(), 30, 120
        one.status_on, one.notices_on = status_on, notices_on
        one.log = type('Log', (), {'state': {}})()
        one.settings = type('Settings', (), {'icons': 'emoji'})()
        one.live = lambda: {}
        one.flashed, one.note, one.noted, one.started = None, '', 0, 1000
        one.status_data = StatusLine.DATA
        return one, written

    def test_rows_status_line_over_the_bar_notice_under_it(self):
        one, written = self.fake(True, True)
        self.assertEqual((one.footer(), one.agy_rows(), one.bar_row()), (3, 27, 29))
        one.flash(None, 'speedy: algo pasó')
        text = ''.join(written)
        self.assertIn('\x1b[29;1H', text)
        self.assertIn('\x1b[28;1H', text)
        status_row = text[text.index('\x1b[28;1H'):]
        self.assertIn('agy:v1.5.27', re.sub('\x1b\\[[0-9;]*m', '', status_row))
        notice = text[text.index('\x1b[30;1H'):]
        self.assertIn('speedy: algo pasó', notice)
        # Centered: as many cells before it as after.
        column = int(re.search('\x1b\\[(\\d+)G', notice).group(1))
        self.assertLessEqual(abs((column - 1) - (120 - (column - 1) - host.cells('speedy: algo pasó'))), 1)

    def test_a_notices_emojis_drawn_as_the_bars_glyphs(self):
        one, written = self.fake(False, True)
        one.settings = type('Settings', (), {'icons': 'nerd'})()
        one.flash(None, 'speedy: 🗑 lo borra')
        notice = ''.join(written)
        self.assertIn(host.NERD_ICONS['🗑'], notice)
        self.assertNotIn('🗑', notice)

    def test_notices_off_tell_nothing_and_the_bar_ends_the_window(self):
        one, written = self.fake(False, False)
        self.assertEqual((one.footer(), one.bar_row()), (1, 30))
        one.flash('copy', 'speedy: algo pasó')
        self.assertNotIn('algo pasó', ''.join(written))
        self.assertEqual(one.flashed, 'copy')

    def test_the_focus_the_window_tells_reaches_the_popups_file_and_agy_only_when_it_asked_for_it(self):
        one, _ = self.fake(True, True)
        folder = tempfile.mkdtemp()
        try:
            here = one.here = host.speedy.Here(folder)
            one.filter = host.OutputFilter()
            self.assertEqual(one.follow_focus('a\x1b[Ob'), 'ab')
            self.assertTrue(here.away())
            self.assertEqual(one.follow_focus('\x1b[O\x1b[I'), '')
            self.assertFalse(here.away())
            one.filter.feed('\x1b[?1004h')
            self.assertEqual(one.follow_focus('a\x1b[Ob'), 'a\x1b[Ob')
            self.assertTrue(here.away())
            # The arrows and what is typed say nothing of the focus.
            self.assertEqual(one.follow_focus('\x1b[A\x1bOB[I'), '\x1b[A\x1bOB[I')
            self.assertTrue(here.away())
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_the_narrator_off_forgets_the_answers_waiting_and_pauses_the_one_read(self):
        one, _ = self.fake(True, True)
        folder = tempfile.mkdtemp()
        try:
            one.settings, one.narrator_on = host.speedy.Settings(folder), True
            narrator = one.narrator = host.speedy.Narrator(lambda: None, lambda note: None, lambda: {})
            narrator.state, narrator.waiting = 'playing', ['uno', 'dos']
            one.press_switch()
            self.assertEqual((one.narrator_on, narrator.state, narrator.waiting), (False, 'paused', []))
            one.press_switch()
            self.assertEqual((one.narrator_on, narrator.state, narrator.waiting), (True, 'playing', []))
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_settings_switch_notices_and_status_line(self):
        folder = tempfile.mkdtemp()
        try:
            one, _ = self.fake(True, True)
            one.settings = host.speedy.Settings(folder)
            laid, shown = [], []
            one.relayout = lambda: laid.append(one.footer())
            one.show_menu = lambda key=None: shown.append(key)
            one.switch_notices()
            one.switch_status()
            self.assertEqual(laid, [2, 1])
            self.assertEqual((host.speedy.Settings(folder).notices, host.speedy.Settings(folder).status), (False, False))
            one.settings_tab = 'bar'
            labels = [''.join(part[0] for part in row.parts) for row in one.settings_rows(96)]
            self.assertTrue(any('○ apagados' in label and ' Encender ' in label for label in labels))
            self.assertTrue(any('○ inactiva' in label and ' Usar barra speedy-code ' in label for label in labels))
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_colors_step_and_keep_yellow_under_red(self):
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, 'levels.json')
        with open(path, 'w', encoding='utf-8') as file:
            json.dump({'contextYellow': 40, 'contextRed': 45, 'version': 'v1'}, file)
        one, _ = self.fake(True, True)
        notes = []
        one.say = notes.append
        one.refresh = lambda: None
        one.show_menu = lambda key=None: None
        saved = host.Host.__dict__['levels_path']
        host.Host.levels_path = staticmethod(lambda: path)
        try:
            # Claude Code's store is not the real one: a folder with none, where nothing is written.
            with mock.patch.object(host.speedy, 'CLAUDE_STORE', folder):
                one.step_level('contextRed', 5)
                one.step_level('contextYellow', 5)
                one.step_level('contextYellow', 5)
        finally:
            host.Host.levels_path = saved
        with open(path, encoding='utf-8') as file:
            found = json.load(file)
        self.assertEqual((found['contextYellow'], found['contextRed'], found['version']), (45, 50, 'v1'))
        self.assertEqual(notes, ['el amarillo va antes que el rojo'])
        shutil.rmtree(folder, ignore_errors=True)

    def test_agy_hands_the_json_to_the_host_and_prints_nothing(self):
        import subprocess
        folder = tempfile.mkdtemp()
        try:
            target = os.path.join(folder, 'status.json')
            settings = json.loads(host.agy_settings(1765000000, target))
            self.assertTrue(settings['statusLine']['command'].endswith(' 1765000000 ' + host.short_path(target)))
            out = subprocess.run([sys.executable, os.path.join(os.path.dirname(host.__file__), 'status.py'), '1', target],
                                 input=json.dumps(StatusLine.DATA).encode(), capture_output=True, timeout=30)
            self.assertEqual(out.stdout, b'')
            with open(target, encoding='utf-8') as file:
                self.assertEqual(json.load(file)['version'], '1.5.27')
        finally:
            shutil.rmtree(folder, ignore_errors=True)


class Attached(unittest.TestCase):
    def test_agys_count_followed_with_the_files_pasted_then_the_last_copied(self):
        one = object.__new__(host.Host)
        counts = iter([(1, 5, 5, 20), (2, 5, 5, 20), (2, 5, 5, 20), None])
        one.mirror = type('Copy', (), {'attached': lambda self: next(counts)})()
        one.attached, one.attaching, notes = [], ['C:/x/captura_1.png'], []
        one.say = notes.append
        one.newest_image = lambda: 'C:/clip/images/7.png'
        one.image_name = lambda path: os.path.basename(path)
        one.follow_attached()
        one.follow_attached()
        one.follow_attached()
        self.assertEqual(one.attached, ['C:/x/captura_1.png', 'C:/clip/images/7.png'])
        self.assertEqual(notes[0], 'adjunté la imagen 1: captura_1.png · un clic en «media attached» las muestra')
        # Sent: agy's line is gone, and the list with it.
        one.follow_attached()
        self.assertEqual(one.attached, [])

    def test_agys_line_read_from_the_screen(self):
        mirror = host.Mirror(10, 60)
        mirror.feed('\x1b[4;3H\u25b8 2 media attached  (ctrl+o to expand)')
        self.assertEqual(mirror.attached(), (2, 4, 5, 20))
        self.assertIsNone(host.Mirror(10, 60).attached())

    def test_a_click_on_agys_line_opens_the_popup(self):
        one = object.__new__(host.Host)
        one.rows, one.cols, one.menu, one.explorer, one.attached = 30, 120, None, None, ['a.png']
        one.mirror = type('Copy', (), {'attached': lambda self: (1, 25, 5, 20)})()
        opened = []
        one.open_attached = lambda: opened.append('attached')
        one.filter = type('Filter', (), {'wants_mouse': lambda self: True})()
        one.send = lambda text: opened.append('agy')
        one.mouse(0, 10, 25, True, 'press')
        time.sleep(0.2)
        self.assertEqual(opened, ['attached'])
        one.mouse(0, 10, 25, False, 'release')
        self.assertEqual(opened, ['attached'])

    def test_the_popup_shows_the_images_attached_checked_and_a_card_opens_the_viewer(self):
        folder = tempfile.mkdtemp()
        try:
            first, second = os.path.join(folder, 'uno.png'), os.path.join(folder, 'dos.jpg')
            for path in (first, second):
                with open(path, 'wb') as file:
                    file.write(b'x')
            one = object.__new__(host.Host)
            one.attached, one.copies, notes, viewed, seen = [first, second], None, [], [], {}
            one.say = notes.append
            one.sign = lambda: {}
            one.view_file = viewed.append
            one.show_info = viewed.append

            def spawn(script, env):
                with open(os.path.join(env['SPEEDY_COPIES'], 'history.json'), encoding='utf-8') as file:
                    seen['history'] = json.load(file)
                seen['env'] = env
                seen['files'] = sorted(os.listdir(os.path.join(env['SPEEDY_COPIES'], 'images')))
                return type('Popup', (), {'poll': lambda self: 0})()
            saved = host.speedy.spawn, host.speedy.lines_of, host.state_dir, host.speedy.read_history
            host.speedy.spawn = spawn
            host.speedy.lines_of = lambda process: iter(['shown', 'pick 2', 'unpaste 1'])
            host.state_dir = lambda: folder
            host.speedy.read_history = lambda: {'images': []}
            try:
                one.open_attached()
                time.sleep(0.2)
            finally:
                host.speedy.spawn, host.speedy.lines_of, host.state_dir, host.speedy.read_history = saved
            self.assertEqual([image['id'] for image in seen['history']['images']], [1, 2])
            self.assertEqual(seen['files'], ['1.png', '2.jpg'])
            self.assertEqual((seen['env']['SPEEDY_CHECKED'], seen['env']['SPEEDY_TITLE']), ('1,2', 'Imágenes Adjuntas'))
            self.assertEqual(viewed, [second])
            self.assertIn('agy no deja sacar', notes[0])
            # Its own folder goes with the popup.
            self.assertFalse(os.path.exists(seen['env']['SPEEDY_COPIES']))
        finally:
            shutil.rmtree(folder, ignore_errors=True)


class Labels(unittest.TestCase):
    def test_label_case(self):
        self.assertEqual(host.label_case('historial de textos'), 'Historial de Textos')
        self.assertEqual(host.label_case('configuración de agy'), 'Configuración de agy')

    def fake(self):
        one = object.__new__(host.Host)
        written, sent = [], []
        one.console = type('Window', (), {'write': lambda self, text: written.append(text)})()
        one.lock, one.rows, one.cols, one.menu, one.explorer = threading.Lock(), 30, 120, None, None
        one.status_on, one.notices_on, one.status_data, one.started = False, False, None, 0
        one.settings = type('Settings', (), {'labels': True})()
        one.mirror = type('Copy', (), {'paint': lambda self, first, last: '[agy %d]' % first})()
        one.filter = type('Filter', (), {'mouse': set()})()
        one.send = sent.append
        button = host.Button('texts', ' ▾ ', '#ffffff', 'historial de textos')
        button.start = 40
        one.placed = [button]
        return one, written, sent

    def test_the_pointer_on_a_button_names_it_and_leaving_takes_it_away(self):
        one, written, sent = self.fake()
        one.mouse(35, 41, 30, True, '\x1b[<35;41;30M')
        self.assertIn('Historial de Textos', written[-1])
        self.assertIn('\x1b[29;', written[-1])
        one.mouse(35, 10, 12, True, '\x1b[<35;10;12M')
        self.assertEqual(written[-1], '[agy 29]')
        # agy asked for no moves: it gets none.
        self.assertEqual(sent, [])
        one.filter.mouse = {'1003'}
        one.mouse(35, 10, 12, True, '\x1b[<35;10;12M')
        self.assertEqual(sent, ['\x1b[<35;10;12M'])

    def test_labels_off_name_nothing(self):
        one, written, _ = self.fake()
        one.settings.labels = False
        one.mouse(35, 41, 30, True, '\x1b[<35;41;30M')
        self.assertEqual(written, [])


class StatusLine(unittest.TestCase):
    DATA = {'version': '1.5.27', 'terminal_width': 140,
            'context_window': {'total_input_tokens': 35200, 'total_output_tokens': 485,
                               'context_window_size': 1048576, 'used_percentage': 3},
            'quota': {'gemini-5h': {'remaining_fraction': 0.9899, 'reset_in_seconds': 3600},
                      'gemini-weekly': {'remaining_fraction': 0.2, 'reset_in_seconds': 86400 * 3}}}

    def line(self, columns, data=None):
        import status
        levels = {'contextYellow': 60, 'contextRed': 80, 'limitYellow': 75, 'limitRed': 90}
        line = status.line_of(data or self.DATA, columns, levels, list(status.claude_line.DEFAULT_PRIORITY),
                              app='v26.1209(1200)', started=1000, now=1000 + 3720)
        return re.sub('\x1b\\[[0-9;]*m', '', line)

    def test_agys_version_limits_context_tokens_and_time(self):
        line = self.line(200)
        self.assertTrue(line.startswith('agy:v1.5.27 » '))
        for part in ('5hs ▱▱▱▱ 1%', 'semana ▰▰▰▱ 80% ↻', 'ctx: ▱▱▱▱ 3% 31.5k/1M', 'in 35.2k out 485',
                     '⏱  1h 2m', 'v26.1209(1200)'):
            self.assertIn(part, line)

    def test_narrow_window_keeps_what_matters_first(self):
        line = self.line(40)
        self.assertTrue(line.startswith('agy:v1.5.27'))
        self.assertNotIn('ctx:', line)
        self.assertLessEqual(len(line), 40)

    def test_no_limits_when_agy_gives_none(self):
        line = self.line(200, {'version': '1.5.27', 'context_window': {}})
        self.assertNotIn('5hs', line)
        self.assertIn('ctx: ▱▱▱▱ 0%', line)


class OneVersion(unittest.TestCase):
    """speedy-code's version on agy's line is the one Claude Code and OpenCode show: both clones' newest commit."""

    def test_the_label_is_buenos_aires_time_as_the_others_write_it(self):
        speedy = host.speedy
        self.assertEqual(speedy.version_label(1763337900), 'v25.1116(2105)')
        self.assertEqual(speedy.version_label(0), '')

    def test_the_newest_commit_of_both_clones_wins(self):
        speedy = host.speedy
        asked = []

        class Done:
            def __init__(self, out, code=0):
                self.stdout, self.returncode = out, code

        answers = iter([Done('1763337900\n'), Done('1763341500\n')])

        def run(argv, **options):
            asked.append(argv)
            return next(answers)
        self.assertEqual(speedy.version_now(run), 'v25.1116(2205)')
        self.assertEqual([argv[2] for argv in asked], [root.replace('\\', '/') for root in speedy.VERSION_CLONES])
        # OpenCode's clone missing: Claude Code's alone. Claude Code's missing: no version.
        answers = iter([Done('1763337900'), Done('', 128)])
        self.assertEqual(speedy.version_now(run), 'v25.1116(2105)')
        answers = iter([Done('', 128), Done('1763341500')])
        self.assertEqual(speedy.version_now(run), '')

    def test_the_line_shows_the_hosts_version_and_is_drawn_again_when_it_changes(self):
        import status
        line = status.centered({'version': '1.5.28'}, 200, app='v26.1211(0900)')
        self.assertIn('v26.1211(0900)', line)
        one = object.__new__(host.Host)
        one.version, drawn = '', []
        one.refresh = lambda: drawn.append(1)
        versions = iter(['v26.1211(0900)', 'v26.1211(0900)', ''])
        original = host.speedy.version_now
        host.speedy.version_now = lambda: next(versions)
        try:
            one.ask_version()
            one.ask_version()
            one.ask_version()
        finally:
            host.speedy.version_now = original
        self.assertEqual((one.version, len(drawn)), ('v26.1211(0900)', 1))


class LiveLimits(unittest.TestCase):
    """agy's limits asked of `agy usage --json` every minute, as OpenCode's are of its server."""
    ANSWER = json.dumps({'status': 'SUCCESS', 'command': {'name': 'usage', 'data': {'groups': [
        {'name': 'Gemini Models', 'buckets': [
            {'id': 'gemini-weekly', 'window': 'weekly', 'remaining_fraction': 0.966, 'reset_time': '2026-12-15T14:32:45Z'},
            {'id': 'gemini-5h', 'window': '5h', 'remaining_fraction': 0.98, 'reset_time': '2026-12-10T19:59:32Z'}]},
        {'name': 'Claude and GPT models', 'buckets': [
            {'id': '3p-weekly', 'window': 'weekly', 'remaining_fraction': 1}]}]}}})

    def test_the_answer_of_agy_usage_is_the_quota(self):
        quota = host.usage_quota(self.ANSWER)
        self.assertEqual(quota['gemini-5h'], {'remaining_fraction': 0.98, 'reset_time': '2026-12-10T19:59:32Z'})
        self.assertEqual(quota['gemini-weekly']['remaining_fraction'], 0.966)
        self.assertEqual(quota['3p-weekly'], {'remaining_fraction': 1})
        for bad in ('', 'not json', json.dumps({'status': 'ERROR'}), json.dumps({'command': {'data': {'groups': 3}}})):
            self.assertEqual(host.usage_quota(bad), {})

    def test_the_reset_is_agys_time_not_seconds_counted_from_the_redraw(self):
        import status
        quota = {'gemini-5h': {'remaining_fraction': 0.5, 'reset_time': '2026-12-10T19:59:32Z', 'reset_in_seconds': 0}}
        at = 1796932772  # 2026-12-10T19:59:32Z
        for now in (1796900000, 1796910000):
            self.assertEqual(status.limit_of(quota, 'gemini-5h', now), {'used_percentage': 50.0, 'resets_at': at})
        # Without its time, the seconds left still count.
        self.assertEqual(status.limit_of({'gemini-5h': {'remaining_fraction': 1, 'reset_in_seconds': 60}}, 'gemini-5h', 100),
                         {'used_percentage': 0, 'resets_at': 160})

    def test_the_line_takes_the_newest_limits_over_agys_old_ones(self):
        one = object.__new__(host.Host)
        one.status_data = {'version': '1.5.28', 'quota': {'gemini-5h': {'remaining_fraction': 0.1, 'reset_in_seconds': 0},
                                                          '3p-5h': {'remaining_fraction': 1}}}
        one.usage = {}
        self.assertEqual(one.status_view(), one.status_data)
        one.usage = host.usage_quota(self.ANSWER)
        view = one.status_view()
        self.assertEqual(view['quota']['gemini-5h']['remaining_fraction'], 0.98)
        self.assertEqual(view['quota']['3p-5h'], {'remaining_fraction': 1})
        self.assertEqual(view['version'], '1.5.28')
        # Before agy gave its first JSON: the limits alone.
        one.status_data = None
        self.assertEqual(one.status_view(), {'quota': one.usage})

    def test_agy_usage_is_asked_hidden_and_the_line_drawn_again(self):
        one = object.__new__(host.Host)
        one.usage, one.drawn = {}, []
        one.refresh = lambda: one.drawn.append(1)
        asked = []

        def run(argv, **options):
            asked.append((argv, options))
            return type('Done', (), {'stdout': self.ANSWER, 'returncode': 0})()
        with mock.patch.object(host.subprocess, 'run', run):
            one.ask_usage()
            self.assertEqual(asked[0][0][1:], ['usage', '--json'])
            self.assertEqual(asked[0][1]['timeout'], host.USAGE_TIMEOUT)
            if sys.platform == 'win32':
                self.assertEqual(asked[0][1]['creationflags'], host.speedy.NO_WINDOW)
            self.assertEqual(one.usage['gemini-5h']['remaining_fraction'], 0.98)
            self.assertEqual(one.drawn, [1])
            # The same answer again: nothing to draw.
            one.ask_usage()
            self.assertEqual(one.drawn, [1])
        # agy failing or slow keeps what the line had.
        with mock.patch.object(host.subprocess, 'run', side_effect=host.subprocess.TimeoutExpired('agy', 30)):
            one.ask_usage()
        self.assertEqual(one.usage['gemini-5h']['remaining_fraction'], 0.98)


class ModelsAsked(unittest.TestCase):
    """`agy models` asked now and then: a model agy did not list before is told on the bar, once."""
    BEFORE = 'Fetching available models...\ngemini-4-neon-high\tGemini Neon (High)\nclaude-opus-5-5-high\tClaude Opus 5.5 (High)\n'
    AFTER = BEFORE + 'claude-opus-5-6-low\tClaude Opus 5.6 (Low)\nclaude-opus-5-6-high\tClaude Opus 5.6 (High)\n'

    def a_host(self):
        one = object.__new__(host.Host)
        one.models, one.said = None, []
        one.say = one.said.append
        return one

    def test_the_first_list_is_remembered_in_silence_and_a_model_added_later_is_told_once(self):
        answer = {'stdout': self.BEFORE, 'returncode': 0}
        asked = []

        def run(argv, **options):
            asked.append((argv, options))
            return type('Done', (), dict(answer))()
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(host, 'state_dir', lambda: folder), \
                mock.patch.object(host.subprocess, 'run', run):
            one = self.a_host()
            one.ask_models()
            self.assertEqual(asked[0][0][1:], ['models'])
            self.assertEqual(asked[0][1]['timeout'], host.USAGE_TIMEOUT)
            if sys.platform == 'win32':
                self.assertEqual(asked[0][1]['creationflags'], host.speedy.NO_WINDOW)
            # Nothing to compare with yet: remembered, not told.
            self.assertEqual(one.said, [])
            self.assertEqual(host.speedy.read_models(folder), ['Gemini Neon', 'Claude Opus 5.5'])
            answer['stdout'] = self.AFTER
            one.ask_models()
            self.assertEqual(one.said, ['hay un modelo nuevo: Claude Opus 5.6. Está en el menú del modelo.'])
            self.assertEqual(host.speedy.read_models(folder), ['Gemini Neon', 'Claude Opus 5.5', 'Claude Opus 5.6'])
            one.ask_models()
            self.assertEqual(len(one.said), 1)
            # A host started after it was kept has nothing new to tell.
            other = self.a_host()
            other.ask_models()
            self.assertEqual(other.said, [])
            # A model that leaves agy's list and comes back was offered before: not told again.
            answer['stdout'] = self.BEFORE
            one.ask_models()
            answer['stdout'] = self.AFTER
            one.ask_models()
            self.assertEqual(len(one.said), 1)

    def test_agy_failing_slow_or_listing_nothing_keeps_what_was_known(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(host, 'state_dir', lambda: folder):
            host.speedy.keep_models(folder, ['Gemini Neon'])
            one = self.a_host()
            with mock.patch.object(host.subprocess, 'run', side_effect=host.subprocess.TimeoutExpired('agy', 30)):
                self.assertFalse(one.ask_models())
            for failed in ({'stdout': 'claude-opus-5-6-low\tClaude Opus 5.6 (Low)\n', 'returncode': 1},
                           {'stdout': 'Fetching available models...\n', 'returncode': 0}):
                with mock.patch.object(host.subprocess, 'run', lambda argv, **options: type('Done', (), dict(failed))()):
                    self.assertFalse(one.ask_models())
            self.assertEqual(one.said, [])
            self.assertEqual(host.speedy.read_models(folder), ['Gemini Neon'])

    def test_a_model_another_host_told_is_not_told_again_by_this_one(self):
        answer = {'stdout': self.BEFORE, 'returncode': 0}
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(host, 'state_dir', lambda: folder), \
                mock.patch.object(host.subprocess, 'run', lambda argv, **options: type('Done', (), dict(answer))()):
            first, second = self.a_host(), self.a_host()
            # Both are open and know agy's list, as two windows of one evening do.
            self.assertTrue(first.ask_models())
            self.assertTrue(second.ask_models())
            answer['stdout'] = self.AFTER
            first.ask_models()
            second.ask_models()
            self.assertEqual(first.said, ['hay un modelo nuevo: Claude Opus 5.6. Está en el menú del modelo.'])
            self.assertEqual(second.said, [])

    def test_with_the_notices_off_a_new_model_waits_to_be_told_until_they_are_on(self):
        answer = {'stdout': self.BEFORE, 'returncode': 0}
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(host, 'state_dir', lambda: folder), \
                mock.patch.object(host.subprocess, 'run', lambda argv, **options: type('Done', (), dict(answer))()):
            one = self.a_host()
            one.ask_models()
            # ⚙ → avisos apagados: flash() draws no note.
            one.settings, one.notices_on = object(), False
            answer['stdout'] = self.AFTER
            self.assertTrue(one.ask_models())
            self.assertEqual(one.said, [])
            # Not kept as told: it would never be read.
            self.assertEqual(host.speedy.read_models(folder), ['Gemini Neon', 'Claude Opus 5.5'])
            one.notices_on = True
            one.ask_models()
            self.assertEqual(one.said, ['hay un modelo nuevo: Claude Opus 5.6. Está en el menú del modelo.'])
            self.assertEqual(host.speedy.read_models(folder), ['Gemini Neon', 'Claude Opus 5.5', 'Claude Opus 5.6'])

    def test_a_first_request_with_no_list_is_made_again_in_minutes_not_in_an_hour(self):
        one = self.a_host()
        one.models_asked = None
        asked = []
        one.ask_models = lambda: asked.append(1) and False
        with mock.patch.object(host.time, 'monotonic', return_value=100.0):
            one.follow_models()
        with mock.patch.object(host.time, 'monotonic', return_value=100.0 + host.MODELS_RETRY_SECONDS - 1):
            one.follow_models()
        self.assertEqual(asked, [1])
        with mock.patch.object(host.time, 'monotonic', return_value=100.0 + host.MODELS_RETRY_SECONDS):
            one.follow_models()
        self.assertEqual(asked, [1, 1])
        self.assertLess(host.MODELS_RETRY_SECONDS, host.MODELS_SECONDS)

    def test_the_list_is_asked_at_the_start_and_then_every_hour(self):
        one = self.a_host()
        one.models_asked = None
        asked = []
        one.ask_models = lambda: asked.append(1) or True
        with mock.patch.object(host.time, 'monotonic', return_value=100.0):
            one.follow_models()
            one.follow_models()
        with mock.patch.object(host.time, 'monotonic', return_value=100.0 + host.MODELS_SECONDS - 1):
            one.follow_models()
        self.assertEqual(asked, [1])
        with mock.patch.object(host.time, 'monotonic', return_value=100.0 + host.MODELS_SECONDS):
            one.follow_models()
        self.assertEqual(asked, [1, 1])


class ModeQueries(unittest.TestCase):
    def test_mode_queries_answered_by_the_host_at_once(self):
        found = host.OutputFilter()
        out, _ = found.feed('a\x1b[?2026$p\x1b[?2027$p\x1b[?1004$pb')
        self.assertEqual(out, 'a\x1b[?1004$pb')
        self.assertEqual(''.join(found.answers), '\x1b[?2026;2$y\x1b[?2027;3$y')


class Claude(unittest.TestCase):
    """⚙ as Claude Code's ⚙ is: its tabs, its rows in a table, its store."""

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.store = os.path.join(self.folder, 'store')
        os.makedirs(self.store)
        self.store_file = os.path.join(self.store, 'speedy-code_speedy-code-test.json')
        self.levels_file = os.path.join(self.folder, 'levels.json')
        self.write_store({'isEnabled': True, 'mic': 'x'})
        patches = [mock.patch.object(host.speedy, 'CLAUDE_STORE', self.store),
                   mock.patch.object(host.Host, 'levels_path', staticmethod(lambda: self.levels_file))]
        for one in patches:
            one.start()
            self.addCleanup(one.stop)
        self.addCleanup(shutil.rmtree, self.folder, True)
        one = object.__new__(host.Host)
        self.written = []
        one.console = type('Window', (), {'write': lambda me, text: self.written.append(text)})()
        one.lock, one.rows, one.cols = threading.Lock(), 40, 160
        one.status_on, one.notices_on = True, True
        one.settings = host.speedy.Settings(self.folder)
        one.socials = []
        self.notes = []
        one.say = self.notes.append
        one.show_menu = lambda key=None: None
        one.refresh = lambda: None
        self.one = one

    def write_store(self, found):
        with open(self.store_file, 'w', encoding='utf-8') as file:
            json.dump(found, file)

    def read_store(self):
        with open(self.store_file, encoding='utf-8') as file:
            return json.load(file)

    def read_levels(self):
        with open(self.levels_file, encoding='utf-8') as file:
            return json.load(file)

    def texts(self, tab, width=96):
        self.one.settings_tab = tab
        return [''.join(part[0] for part in row.parts) for row in self.one.settings_rows(width)]

    def test_agys_tab_says_the_font_claude_desktops_terminal_needs_and_where_desktop_sets_it(self):
        texts = self.texts('agy')
        self.assertTrue(any('Configuración de agy' in text for text in texts))
        self.assertIn('Claude Desktop · su terminal', texts)
        self.assertTrue(any('Configuración → Apariencia → Code font family: JetBrainsMono NF' in text for text in texts))
        self.assertTrue(any('Code font size' in text for text in texts))
        # The name and Copiar after it put the name on the clipboard, and the notice says where it goes.
        row = next(row for row in self.one.settings_rows(96) if 'JetBrainsMono NF' in ''.join(p[0] for p in row.parts))
        self.assertEqual([row.parts[key][0] for key in sorted(row.actions)], ['JetBrainsMono NF', ' Copiar '])
        put, said = [], []
        original = host.speedy.put_text
        host.speedy.put_text = lambda text: put.append(text) or True
        self.one.say = said.append
        started = threading.Thread.start
        threading.Thread.start = lambda thread: thread.run()
        try:
            row.actions[3]()
        finally:
            host.speedy.put_text, threading.Thread.start = original, started
        self.assertEqual(put, ['JetBrainsMono NF'])
        self.assertIn('«JetBrainsMono NF» copiado', said[0])

    def test_tabs_in_claudes_order_the_open_one_filled(self):
        self.one.settings_tab = 'bar'
        tabs = self.one.settings_rows(96)[0]
        names = [part[0].strip() for part in tabs.parts if part[0].strip()]
        self.assertEqual(names, ['Instalación', '▸ Barra de Estado', 'Redes Sociales', 'agy'])
        colors = [part[1] for part in tabs.parts if part[0].strip()]
        self.assertEqual(colors, ['#51cf66', '#000000', '#f783ac', host.MODEL_COLOR])
        self.assertEqual([part[4] for part in tabs.parts if len(part) > 4 and part[4]], ['#4dabf7'])
        self.assertEqual(len(tabs.actions), 4)

    def test_no_color_emoji_in_a_row_and_one_column_for_what_is_in_use(self):
        for tab in ('setup', 'bar', 'socials'):
            for width in (60, 96, 160, 200):
                for text in self.texts(tab, width):
                    self.assertFalse([sign for sign in text if ord(sign) >= 0x1f000 or sign == '\ufe0f'], text)
        self.one.settings_tab = 'bar'
        table = [row for row in self.one.settings_rows(96) if row.parts and row.parts[0][0].strip(' ').split(' ')[0]
                 in ('▤', '◈', 'ⓘ', '▣', 'Aa', 'Tamaño')]
        self.assertEqual(len(table), 6)
        for row in table:
            self.assertEqual((host.cells(row.parts[0][0]), host.cells(row.parts[1][0])), (28, 27))
        self.assertEqual([row.parts[0][0].rstrip() for row in table[:5]], [
            ' ▤  Barra speedy-code', ' ◈  Iconos', ' ⓘ  Ver labels', ' ▣  Avisos', ' Aa  Fuente de la terminal'])
        self.assertEqual(table[5].parts[0][0].rstrip(), '     Tamaño en puntos')

    def test_every_row_fits_the_room_it_is_given(self):
        for tab in ('setup', 'bar', 'socials', 'agy'):
            for width in (40, 70, 96, 140, 200):
                for row in (lambda: (setattr(self.one, 'settings_tab', tab), self.one.settings_rows(width))[1])():
                    self.assertLessEqual(sum(host.cells(part[0]) for part in row.parts), max(20, width), (tab, width))

    def test_the_bar_tab_has_every_row_claudes_has(self):
        text = '\n'.join(self.texts('bar'))
        self.one.settings.labels = False
        off = '\n'.join(self.texts('bar'))
        self.assertIn('○ ocultas', off)
        self.assertIn(' Mostrar labels ', off)
        for wanted in ('Barra speedy-code', '● activa', ' Ocultar la barra ', 'Iconos', '○ emojis', ' Usar Nerd Fonts ',
                       'prueba: \uf0c5 \uf0ea \uf03e \uf130 \uf013', '(¿cuadrados? falta una Nerd Font)', 'Ver labels',
                       '● al pasar el mouse', ' Ocultar labels ', 'Avisos', '● debajo de la barra', ' Apagar ',
                       'Fuente de la terminal', '○ la de tu terminal', ' JetBrains Mono ', ' Meslo ',
                       'Tamaño en puntos', ' 8 ', '16', 'COLORES', 'Contexto usado · amarillo desde',
                       'Límite usado · rojo desde', ' 60% ', ' 80% ', 'PRIORIDAD AL ACHICARSE', 'Versión de Claude Code',
                       'Tokens in, out y caché', ' ▲ ', ' ▼ ', ' Restaurar los valores por defecto '):
            self.assertIn(wanted, text, wanted)
        self.assertNotIn('Etiquetas', text)

    def commits_row(self, width=96):
        self.one.settings_tab = 'bar'
        return next(row for row in self.one.settings_rows(width) if row.parts and 'Commits' in row.parts[0][0])

    def test_the_commits_setting_sits_after_iconos_with_its_buttons_and_tip(self):
        self.one.settings_tab = 'bar'
        names = [row.parts[0][0].rstrip() for row in self.one.settings_rows(96) if row.parts and row.parts[0][0].strip()]
        self.assertEqual(names[names.index(' ◈  Iconos') + 1], ' ≡  Commits')
        row = self.commits_row()
        self.assertEqual((host.cells(row.parts[0][0]), host.cells(row.parts[1][0])), (28, 27))
        self.assertEqual(row.parts[1][0].strip(), '○ Narrador')
        text = ''.join(part[0] for part in row.parts)
        for wanted in (' ‹ ', ' › ', 'idioma en que se leen los commits'):
            self.assertIn(wanted, text)

    def test_the_commits_buttons_go_round_and_are_kept(self):
        def press(sign):
            row = self.commits_row()
            row.actions[[n for n, part in enumerate(row.parts) if part[0] == sign][0]]()
        press(' › ')
        self.assertEqual((self.one.settings.commits, self.commits_row().parts[1][0].strip()), ('es', '● Español'))
        press(' ‹ ')
        press(' ‹ ')
        self.assertEqual((self.one.settings.commits, self.commits_row().parts[1][0].strip()), ('ur', '● Urdu'))
        press(' › ')
        self.assertEqual(self.one.settings.commits, 'narrator')
        self.assertEqual(host.speedy.Settings(self.folder).commits, 'narrator')
        press(' › ')
        self.assertEqual(host.speedy.Settings(self.folder).commits, 'es')

    def test_the_font_in_use_and_the_one_that_sets_it(self):
        self.write_store({'fontSize': 14, 'fontFamily': 'meslo'})
        self.one.settings_tab = 'bar'
        rows = self.one.settings_rows(96)
        font = next(row for row in rows if row.parts and 'Fuente de la terminal' in row.parts[0][0])
        self.assertEqual(font.parts[1][0].strip(), '● Meslo · 14 pt')
        buttons = {part[0]: part[4] for part in font.parts if len(part) > 4 and part[4]}
        self.assertEqual(buttons, {' JetBrains Mono ': '#ffa94d', ' Meslo ': '#51cf66'})
        calls = []
        with mock.patch.object(host.speedy, 'run_status', lambda argv, env=None, timeout=None: (calls.append((argv, env)),
                                                                                                  (0, 'Meslo a 9 pt\n'))[1]):
            size = next(row for row in rows if row.parts and 'Tamaño en puntos' in row.parts[0][0])
            size.actions[[n for n, part in enumerate(size.parts) if part[0] == '  9 '][0]]()
        argv, env = calls[0]
        self.assertEqual((argv[0], os.path.basename(argv[1]), argv[2:]), (sys.executable, 'terminal_font.py',
                                                                          ['--family', 'meslo', '--size', '9']))
        self.assertEqual(env, {'PYTHONIOENCODING': 'utf-8'})
        self.assertEqual((self.read_store()['fontSize'], self.read_store()['fontFamily']), (9, 'meslo'))
        self.assertEqual(self.notes[-1], 'Meslo a 9 pt')

    def test_a_font_that_fails_is_told_and_not_kept(self):
        with mock.patch.object(host.speedy, 'run_status', lambda argv, env=None, timeout=None: (1, 'fail sin red')):
            self.one.set_font('jetbrains', 12)
        self.assertEqual(self.notes[-1], 'fail sin red')
        self.assertNotIn('fontSize', self.read_store())

    def test_levels_and_priority_go_to_the_status_lines_file_and_to_the_store(self):
        with open(self.levels_file, 'w', encoding='utf-8') as file:
            json.dump({'contextYellow': 60, 'version': 'v1'}, file)
        self.one.step_level('contextRed', 5)
        self.assertEqual((self.read_levels()['contextRed'], self.read_levels()['version']), (85, 'v1'))
        self.assertEqual(self.read_store()['barLevels'], {'contextYellow': 60, 'contextRed': 85, 'limitYellow': 75,
                                                         'limitRed': 90})
        self.one.move_part('core', 1)
        order = self.read_store()['barOrder']
        self.assertEqual(order[:2], ['app', 'core'])
        self.assertEqual(self.read_levels()['priority'], order)
        self.assertEqual(self.read_store()['isEnabled'], True)
        self.one.reset_levels()
        self.assertEqual(self.read_store()['barOrder'], host.DEFAULT_ORDER)
        self.assertEqual(self.read_store()['barLevels'], host.DEFAULT_LEVELS)
        self.assertEqual((self.read_levels()['priority'], self.read_levels()['contextRed']), (host.DEFAULT_ORDER, 80))
        for _ in range(4):
            self.one.step_level('contextYellow', 5)
        self.assertEqual(self.read_levels()['contextYellow'], 75)
        self.assertEqual(self.notes, ['el amarillo va antes que el rojo'])

    def test_priority_arrows_are_off_at_the_ends(self):
        for key, index, wanted in (('core', 0, [(' ▲ ', host.DISABLED), (' ▼ ', '#000000')]),
                                   ('tokens', 7, [(' ▲ ', '#000000'), (' ▼ ', host.DISABLED)]),
                                   ('time', 6, [(' ▲ ', '#000000'), (' ▼ ', '#000000')])):
            built = self.one.priority_row(key, index, 8, 26)
            arrows = [part for part in built.parts if part[0] in (' ▲ ', ' ▼ ')]
            self.assertEqual([(part[0], part[1]) for part in arrows], wanted)
            self.assertEqual(len(built.actions), sum(part[1] == '#000000' for part in arrows))
            self.assertEqual(built.parts[0][0], '%2d ' % (index + 1))

    def test_colors_and_priority_side_by_side_when_wide_else_stacked(self):
        wide = self.texts('bar', 140)
        self.assertTrue(any('COLORES' in line and 'PRIORIDAD AL ACHICARSE' in line for line in wide))
        narrow = self.texts('bar', 90)
        self.assertFalse(any('COLORES' in line and 'PRIORIDAD' in line for line in narrow))
        self.assertTrue(any(line.strip() == 'COLORES' for line in narrow))
        self.assertEqual(sum(' Restaurar los valores por defecto ' in line for line in wide + narrow), 2)

    def test_socials_table_with_every_network_in_claudes_order(self):
        self.write_store({'socials': {'github': '@corbaz', 'github#2': 'otro', 'gmail': 'yo'}})
        self.one.rows = 80
        lines = self.texts('socials', 96)
        self.assertTrue(lines[2].startswith(' Red') and 'Usuario' in lines[2] and 'Link' in lines[2])
        names = [line[9:21].strip() for line in lines[3:]]
        self.assertEqual(names[:3], ['GitHub', 'cuenta 2', 'LinkedIn'])
        self.assertEqual(names[-1], 'Discord')
        self.assertIn('https://github.com/corbaz', lines[3])
        self.assertIn('usuario ✎', lines[5])
        self.assertIn('—', lines[5])
        built = self.one.settings_rows(96)
        self.assertEqual(built[2].parts[0][4], '#f783ac')
        self.assertEqual(built[3].parts[0][0].strip(), '+')
        self.assertEqual(built[4].parts[0][0].strip(), '−')
        self.assertEqual(built[4].parts[0][1], '#ff6b6b')

    def test_socials_add_edit_and_remove_write_the_store_and_the_bars_redes(self):
        one = self.one
        one.settings_tab = 'socials'
        one.add_account('github')
        self.assertEqual((one.editing, self.read_store()['socials']), ('github#2', {'github#2': ''}))
        one.add_account('github')
        self.assertEqual(self.read_store()['socials'], {'github#2': ''})
        one.menu = host.Menu('settings', 'x', '#ffffff', one.settings_rows, wide=True)
        one.forward = lambda key: self.notes.append(('agy', key))
        one.close_menu = lambda: self.notes.append('closed')
        one.menu_keys('  ab\x7fc ')
        one.menu_keys('\r')
        self.assertEqual(one.editing, '')
        self.assertEqual(self.read_store()['socials'], {'github#2': 'ac'})
        self.assertEqual(self.read_store()['isEnabled'], True)
        self.assertEqual([(one[0], one[3]) for one in one.socials], [('GH2', 'ac')])
        self.assertNotIn('closed', self.notes)
        # A click on the user name starts the field with what it holds; Esc leaves it and keeps the menu.
        rows = one.settings_rows(96)
        row = next(row for row in rows if 'cuenta 2' in ''.join(part[0] for part in row.parts))
        row.actions[[n for n, part in enumerate(row.parts) if part[0].strip() == 'ac'][0]]()
        self.assertEqual((one.editing, one.edit_value), ('github#2', 'ac'))
        one.menu_keys('zz')
        one.menu_keys('\x1b')
        self.assertEqual((one.editing, self.read_store()['socials']['github#2'], 'closed' in self.notes), ('', 'ac', False))
        one.remove_account('github')
        self.assertIn('github#2', self.read_store()['socials'])
        row.actions[0]()
        self.assertEqual(self.read_store()['socials'], {})
        self.assertEqual(one.socials, [])

    def test_an_added_account_left_empty_goes_when_the_tab_changes_or_the_menu_closes(self):
        one = self.one
        one.add_account('x')
        one.settings_view('bar')
        self.assertEqual(self.read_store()['socials'], {})
        one.add_account('x')
        one.menu = host.Menu('settings', 'x', '#ffffff', one.settings_rows, wide=True)
        host.Host.close_menu(one)
        self.assertEqual(self.read_store()['socials'], {})

    def test_the_field_shows_a_cursor_and_the_hint_when_empty(self):
        one = self.one
        one.add_account('gmail')
        lines = self.texts('socials', 96)
        self.assertTrue(any('█usuario, sin @gmail.com' in line for line in lines))
        one.edit_value = 'julio'
        self.assertTrue(any('julio█' in line for line in self.texts('socials', 96)))

    def test_accounts_in_pages_with_a_pager_on_the_tabs_line(self):
        one = self.one
        one.rows = 14
        one.settings_tab = 'socials'
        tabs = one.settings_rows(96)[0]
        text = ''.join(part[0] for part in tabs.parts)
        self.assertIn('◀  1/', text.replace('  ', '  '))
        self.assertIn('▶', text)
        one.social_page = 0
        first = self.texts('socials')
        one.turn_page(1, 5)
        self.assertEqual(one.social_page, 1)
        self.assertNotEqual(self.texts('socials'), first)

    def test_menu_is_as_wide_as_the_window_only_where_it_asks(self):
        wide = host.Menu('settings', 'x', '#ffffff', lambda width: [], wide=True)
        narrow = host.Menu('texts', 'x', '#ffffff', lambda width: [])
        wide.lay_out(20, 160)
        narrow.lay_out(20, 160)
        self.assertEqual((wide.width, wide.left, narrow.width), (160, 1, host.MENU_WIDTH))

    def fake_setup(self, lines):
        class Process:
            def __init__(me):
                me.stdout = __import__('io').BytesIO(''.join(line + '\n' for line in lines).encode())

            def wait(me):
                return 0
        asked = []
        self.one.check_setup = lambda: asked.append('checked')
        return Process, asked

    def test_setup_run_reads_what_the_installer_prints(self):
        process, asked = self.fake_setup(['step python Creando', 'ok python 3.12', 'fail model sin red', 'info uno',
                                          'info dos', 'info', 'otra cosa'] + ['info l%d' % n for n in range(8)])
        spawned = []
        with mock.patch.object(host.speedy, 'spawn', lambda argv, env=None, stdin=False: (spawned.append((argv, env)),
                                                                                           process())[1]):
            self.one.run_setup('lean')
        argv, env = spawned[0]
        self.assertEqual(env, {'SPEEDY_NO_DICTATION': '1'})
        if host.speedy.MAC:
            self.assertEqual(argv[:1], ['/bin/bash'])
        else:
            self.assertEqual(argv[1:6], ['-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File'])
        self.assertEqual(os.path.basename(argv[-1]), 'install.sh' if host.speedy.MAC else 'install.ps1')
        state = self.one.setup_state()
        self.assertEqual(state['checks'], {'python': ('ok', '3.12'), 'model': ('fail', 'sin red')})
        self.assertEqual(state['log'], ['l%d' % n for n in range(2, 8)])
        self.assertEqual((state['running'], asked), (False, ['checked']))

    def test_uninstall_asks_twice_the_second_within_ten_seconds(self):
        process, asked = self.fake_setup(['info fuera'])
        spawned = []
        with mock.patch.object(host.speedy, 'spawn', lambda argv, env=None, stdin=False: (spawned.append(argv),
                                                                                           process())[1]):
            self.one.run_setup('remove')
            self.assertEqual(spawned, [])
            self.assertEqual(self.one.setup_state()['log'], host.ASK_REMOVE)
            self.assertTrue(host.ASK_REMOVE[0].startswith('¿Seguro?'))
            self.one.run_setup('remove')
            self.assertEqual(os.path.basename(spawned[0][-1]), 'uninstall.sh' if host.speedy.MAC else 'uninstall.ps1')
            # A press that comes late asks again.
            self.one.setup_state()['asked'] = time.monotonic() - 11
            self.one.run_setup('remove')
            self.assertEqual(len(spawned), 1)

    def test_setup_tab_one_row_a_step_with_its_mark_and_two_columns_where_wide(self):
        self.one.setup_state()['checks'] = {'python': ('ok', 'listo'), 'model': ('fail', 'falta'), 'uv': ('working', '')}
        lines = self.texts('setup', 96)
        python = next(line for line in lines if 'Entorno de Python 3.12' in line)
        self.assertTrue(python.startswith(' ✔  Entorno de Python 3.12') and python.rstrip().endswith('listo'))
        self.assertTrue(next(line for line in lines if 'uv, el administrador' in line).startswith(' …  '))
        self.assertTrue(next(line for line in lines if 'Micrófonos' in line).startswith(' ·  '))
        self.assertEqual(sum(1 for line in lines if line[:2] in (' ·', ' ✔', ' ✘', ' …')), 14)
        self.assertTrue(any(' Instalar / reparar todo ' in line and ' Desinstalar ' in line for line in lines))
        self.assertTrue(any(' Instalar sin dictado (750 MB menos) ' in line for line in lines))
        wide = self.texts('setup', 160)
        self.assertEqual(sum(1 for line in wide if line[:2] in (' ·', ' ✔', ' ✘', ' …')), 7)
        self.assertTrue(any('uv, el administrador' in line and 'Fuentes de texto' in line for line in wide))

    def test_the_checks_read_what_is_in_place(self):
        fonts = os.path.join(self.folder, 'fonts')
        os.makedirs(fonts)
        for name in ('SymbolsNerdFontMono-Regular.ttf', 'MesloLGSNerdFont-Regular.ttf'):
            open(os.path.join(fonts, name), 'w').close()
        venv = os.path.join(self.folder, 'python.exe')
        open(venv, 'w').close()
        said = {'ffmpeg': 'ok ffmpeg 7', 'git': 'fail sin git', 'access': ''}
        with mock.patch.object(host, 'venv_python', lambda: venv), mock.patch.object(host, 'fonts_folder', lambda: fonts), \
                mock.patch.object(host.speedy, 'run_status', lambda argv, env=None, timeout=None: (0, '')), \
                mock.patch.object(host.speedy, 'run', lambda argv, env=None, data=None, timeout=None:
                                  'ok es-US' if 'listen.py' in argv[1] else said[argv[-1]]), \
                mock.patch.object(host.speedy, 'list_mics', lambda: ['a', 'b']), \
                mock.patch.dict(os.environ, {'GROQ_API_KEY': ''}):
            self.one.check_setup()
        checks = self.one.setup_state()['checks']
        self.assertEqual(checks['python'], ('ok', 'listo'))
        self.assertEqual(checks['packages'], ('ok', 'listos'))
        self.assertEqual(checks['model'], ('ok', 'es-US'))
        self.assertEqual(checks['mics'], ('ok', '2 conectado(s)'))
        self.assertEqual(checks['font'], ('ok', 'instalada'))
        self.assertEqual(checks['fonts'], ('fail', 'falta JetBrains Mono y Meslo'))
        self.assertEqual((checks['ffmpeg'], checks['git'], checks['access']),
                         (('ok', 'ffmpeg 7'), ('fail', 'sin git'), ('fail', 'sin revisar')))
        self.assertEqual(checks['groq'], ('fail', 'falta GROQ_API_KEY'))
        self.assertNotIn('uv', checks)


class ClaudeStore(unittest.TestCase):
    """What agy's ⚙ writes into Claude Code's store: one key, every other as it was, never half written."""

    def test_a_key_set_keeps_every_other_and_leaves_no_temporary_file(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(host.speedy, 'CLAUDE_STORE', folder):
            path = os.path.join(folder, 'speedy-code_speedy-code-abc.json')
            with open(path, 'w', encoding='utf-8') as file:
                json.dump({'isEnabled': True, 'mic': 'Micrófono (G432)', 'socials': {'x': 'a'}}, file)
            self.assertTrue(host.speedy.claude_store_write('socials', {'x': 'b', 'github#2': 'c'}))
            self.assertTrue(host.speedy.claude_store_write('fontSize', 12))
            with open(path, encoding='utf-8') as file:
                found = json.load(file)
            self.assertEqual(found, {'isEnabled': True, 'mic': 'Micrófono (G432)', 'fontSize': 12,
                                     'socials': {'x': 'b', 'github#2': 'c'}})
            self.assertEqual(host.speedy.claude_settings(), found)
            self.assertEqual(os.listdir(folder), ['speedy-code_speedy-code-abc.json'])

    def test_no_store_nothing_written_and_nothing_made(self):
        with tempfile.TemporaryDirectory() as folder:
            for where in (os.path.join(folder, 'none'), folder):
                with mock.patch.object(host.speedy, 'CLAUDE_STORE', where):
                    self.assertFalse(host.speedy.claude_store_write('socials', {}))
            self.assertEqual(os.listdir(folder), [])

    def test_a_script_says_its_exit_code(self):
        code, said = host.speedy.run_status([sys.executable, '-c', 'print("hola"); raise SystemExit(3)'])
        self.assertEqual((code, said.strip()), (3, 'hola'))
        self.assertEqual(host.speedy.run_status(['no-such-program-speedy']), (-1, ''))


if __name__ == '__main__':
    unittest.main()
