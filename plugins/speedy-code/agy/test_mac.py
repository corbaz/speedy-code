"""Tests of what the host does on macOS, written to run on either system (the platform is handed in):
python -m unittest test_mac"""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import explorer  # noqa: E402
import host  # noqa: E402
import speedy  # noqa: E402


class Scripts(unittest.TestCase):
    """Where Windows runs a .ps1, macOS runs its twin of hooks/ as register.tsx runs it."""

    def test_the_twins_run_with_the_mods_python(self):
        for ps1, twin in (('speak.ps1', 'speak.py'), ('copies.ps1', 'copies.py'), ('dialog.ps1', 'dialog.py'),
                          ('play.ps1', 'play.py')):
            argv = speedy.script(ps1, sta=True, mac=True)
            self.assertEqual(argv[0], speedy.python(True))
            self.assertEqual(argv[1:], [os.path.join(speedy.HOOKS, twin)])

    def test_the_popups_run_in_the_wrapper_that_falls_back_to_quick_look(self):
        for ps1, twin in (('view_file.ps1', 'view_file.py'), ('view.ps1', 'view.py')):
            argv = speedy.script(ps1, mac=True)
            self.assertEqual(argv[:3], ['/bin/sh', '-c', speedy.MAC_POPUP])
            self.assertEqual(argv[4:], [speedy.python(True), os.path.join(speedy.HOOKS, twin)])
        self.assertIn('qlmanage -p "$SPEEDY_IMAGE"', speedy.MAC_POPUP)

    def test_a_folder_opens_in_finder_by_the_environment(self):
        self.assertEqual(speedy.script('open_folder.ps1', mac=True), ['/bin/sh', '-c', 'open "$SPEEDY_FOLDER"'])

    def test_the_capture_is_macs_own_and_leaves_the_paste_to_the_host(self):
        argv = speedy.script('shot.ps1', mac=True)
        self.assertEqual(argv[:2], ['/bin/sh', '-c'])
        self.assertIn('screencapture -i -x "$SPEEDY_SHOT"', argv[2])
        self.assertNotIn('keystroke', argv[2])
        self.assertEqual(speedy.shot_said('shot 800x600\n'), ('shot', '800x600'))

    def test_windows_keeps_powershell(self):
        argv = speedy.script('dialog.ps1', sta=True, mac=False)
        self.assertIn('-STA', argv)
        self.assertEqual(argv[-1], os.path.join(speedy.HOOKS, 'dialog.ps1'))

    def test_every_script_the_host_and_the_explorer_call_has_a_twin(self):
        for name in ('speak.ps1', 'view_file.ps1', 'view.ps1', 'copies.ps1', 'dialog.ps1', 'play.ps1',
                     'open_folder.ps1', 'shot.ps1'):
            self.assertTrue(speedy.script(name, mac=True))

    def test_macs_dialogs_answer_with_the_words_the_popup_does(self):
        mac = speedy.mac_dialog({'SPEEDY_MODE': 'delete', 'SPEEDY_FILE': '/tmp/a.txt'})
        self.assertEqual(mac[0], 'osascript')
        self.assertEqual(mac[-1], 'a.txt')
        paste = speedy.mac_dialog({'SPEEDY_MODE': 'paste', 'SPEEDY_FILE': '/tmp/a.txt', 'SPEEDY_TARGET': '/x'})
        self.assertEqual(paste[-2:], ['a.txt', '/x'])


class Calls(unittest.TestCase):
    """What the host runs on a Mac, with speedy.run standing in."""

    def setUp(self):
        self.calls = []
        self.said = []
        patches = [mock.patch.object(speedy, 'MAC', True), mock.patch.object(speedy, 'run', self.fake_run)]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def fake_run(self, argv, env=None, data=None, timeout=None):
        self.calls.append((argv, env, data))
        return self.said.pop(0) if self.said else ''

    def test_a_dialog_comes_from_the_popup_and_else_from_macs_own(self):
        self.said = ['', 'name nuevo.txt\n']
        out = speedy.dialog_said({'SPEEDY_MODE': 'rename', 'SPEEDY_FILE': '/tmp/a.txt'})
        self.assertTrue(self.calls[0][0][1].endswith('dialog.py'))
        self.assertEqual(self.calls[1][0][0], 'osascript')
        self.assertEqual(out.split(), ['rename', speedy.base64.b64encode(b'nuevo.txt').decode()])

    def test_what_the_popup_says_goes_as_it_is(self):
        self.said = ['delete\n']
        self.assertEqual(speedy.dialog_said({'SPEEDY_MODE': 'delete', 'SPEEDY_FILE': '/tmp/a.txt'}), 'delete\n')
        self.assertEqual(len(self.calls), 1)

    def test_a_dialog_cancelled_says_cancel(self):
        self.said = ['', 'cancel\n']
        self.assertEqual(speedy.dialog_said({'SPEEDY_MODE': 'delete', 'SPEEDY_FILE': '/tmp/a.txt'}).strip(), 'cancel')

    def test_the_text_goes_to_the_clipboard_by_pbcopy_in_utf8(self):
        self.said = ['put\n']
        self.assertTrue(speedy.put_text('ñ'))
        self.assertIn('pbcopy', self.calls[0][0][-1])
        self.assertEqual(self.calls[0][2], 'ñ'.encode('utf-8'))

    def test_an_image_goes_to_the_clipboard_by_clipboard_js_and_a_link_opens_by_open(self):
        self.said = ['set\n']
        self.assertTrue(speedy.put_image('/tmp/a.png'))
        self.assertEqual(self.calls[0][0][-2:], ['put', '/tmp/a.png'])
        speedy.open_link('https://example.com')
        self.assertEqual(self.calls[1][0], ['open', 'https://example.com'])

    def test_a_gif_file_copied_in_finder_is_kept_by_clipboard_js(self):
        self.said = ['kept 9\n', 'none\n', '']
        self.assertEqual([speedy.keep_gif(), speedy.keep_gif(), speedy.keep_gif()], ['9', '', ''])
        self.assertEqual(self.calls[0][0], ['osascript', '-l', 'JavaScript', os.path.join(speedy.HOOKS, 'clipboard.js'),
                                            'keep-gif', speedy.CLIPBOARD_DIR])

    def test_no_watcher_runs_on_a_mac(self):
        self.assertIsNone(speedy.watch_clipboard())

    def test_the_bar_shows_the_folder_with_slashes(self):
        self.assertEqual(speedy.folder_label('/Users/ana/code', '/Users/ana'), '~/code')


class Console(unittest.TestCase):
    def test_a_key_split_between_two_reads_is_decoded_whole(self):
        read, write = os.pipe()
        self.addCleanup(os.close, read)
        console = host.PosixConsole(read, 1)
        data = 'ñ🙂'.encode('utf-8')
        got = ''
        for part in (data[:1], data[1:4], data[4:]):
            os.write(write, part)
            got += console.read()
        os.close(write)
        self.assertEqual(got, 'ñ🙂')

    def test_a_pipe_is_not_made_raw(self):
        read, write = os.pipe()
        self.addCleanup(os.close, read)
        self.addCleanup(os.close, write)
        console = host.PosixConsole(read, 1)
        console.raw()
        console.restore()
        self.assertIsNone(console.saved)


class FakeProcess:
    def __init__(self, error):
        self.error, self.calls = error, []

    def read(self, size):
        raise self.error

    def write(self, text):
        self.calls.append(('write', text))

    def isalive(self):
        return False

    def setwinsize(self, rows, cols):
        self.calls.append(('size', rows, cols))

    def kill(self, sig):
        self.calls.append(('kill', sig))


class Pty(unittest.TestCase):
    def test_the_end_of_agy_is_an_eof_whichever_way_the_pty_says_it(self):
        for error in (EOFError('end'), OSError(5, 'Input/output error')):
            with self.assertRaises(EOFError):
                host.PosixPty(FakeProcess(error)).read(65536)

    def test_the_rest_goes_to_the_process(self):
        process = FakeProcess(EOFError())
        pty = host.PosixPty(process)
        pty.write('hola')
        pty.setwinsize(30, 100)
        pty.kill(15)
        self.assertEqual(process.calls, [('write', 'hola'), ('size', 30, 100), ('kill', 15)])
        self.assertFalse(pty.isalive())


class Roots(unittest.TestCase):
    def test_a_mac_has_its_root_and_each_volume(self):
        self.assertEqual(explorer.drives(['/Volumes/Data'], posix=True), ['/', '/Volumes/Data'])

    def test_a_path_lies_under_its_volume_else_under_the_root(self):
        volumes = ['/Volumes/Data']
        self.assertEqual(explorer.drive_of('/Volumes/Data/a/b', volumes, True), '/Volumes/Data')
        self.assertEqual(explorer.drive_of('/Volumes/Database', volumes, True), '/')
        self.assertEqual(explorer.drive_of('/Users/ana', volumes, True), '/')

    def test_a_disk_button_names_the_root_or_the_volume(self):
        self.assertEqual(explorer.drive_label('/'), '/')
        self.assertEqual(explorer.drive_label('/Volumes/Data'), 'Data')
        self.assertEqual(explorer.root_label('/Volumes/Data'), '/Volumes/Data')

    @unittest.skipIf(os.name == 'nt', 'a Mac path is a plain one')
    def test_the_chain_goes_down_from_the_root(self):
        self.assertEqual(explorer.chain_of('/Users/ana', '/'), ['/', '/Users', '/Users/ana'])
        self.assertTrue(explorer.under('/Users/ana', '/'))
        self.assertEqual(explorer.folder_of('/Users/ana/a.txt'), '/Users/ana')

    def test_another_machine_is_still_another_machine(self):
        self.assertEqual(explorer.remote_of('mac:/Users/ana'), ('mac', '/Users/ana'))
        self.assertIsNone(explorer.remote_of('/Users/ana'))
        self.assertEqual(explorer.drive_of('mac:/Users/ana', posix=True), 'mac:/')


class Platform(unittest.TestCase):
    def test_the_mods_python_is_in_the_venvs_bin_on_a_mac(self):
        self.assertTrue(speedy.python(True) == sys.executable or speedy.python(True).endswith(
            os.path.join('venv', 'bin', 'python')))

    @unittest.skipIf(sys.platform == 'win32', 'ends a process group')
    def test_a_script_and_what_it_started_end_together(self):
        process = speedy.spawn(['/bin/sh', '-c', 'sleep 30 & echo $!; wait'])
        child = int(process.stdout.readline())
        speedy.kill(process)
        process.wait(timeout=5)
        for _ in range(50):
            try:
                os.kill(child, 0)
            except OSError:
                break
            import time
            time.sleep(0.1)
        else:
            self.fail('the child still runs')


if __name__ == '__main__':
    unittest.main()
