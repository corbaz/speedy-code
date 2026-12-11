"""Tests of the `agy` command setup/agy_command.py installs: python -m unittest test_command"""
import importlib.util
import json
import os
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('agy_command', os.path.join(HERE, '..', 'setup', 'agy_command.py'))
command = importlib.util.module_from_spec(spec)
spec.loader.exec_module(command)


class Store:
    def __init__(self, value):
        self.value, self.writes = value, 0

    def read(self):
        return self.value

    def write(self, value):
        self.value, self.writes = value, self.writes + 1


class Command(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.bin = os.path.join(self.home, '.claude', 'speedy-code', 'command')

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    def test_on_windows_the_launcher_goes_first_on_the_user_path_once_and_goes_away(self):
        store = Store(r'C:\x\agy\bin;C:\y')
        said = command.install(self.home, windows=True, user_path=store)
        self.assertIn('agy abre agy con la barra', said)
        self.assertEqual(store.value, self.bin + r';C:\x\agy\bin;C:\y')
        with open(os.path.join(self.bin, 'agy.cmd'), encoding='utf-8', newline='') as file:
            text = file.read()
        self.assertIn('python.exe" "', text)
        self.assertTrue(text.rstrip().endswith('%*'))
        self.assertTrue(os.path.isfile(os.path.join(self.bin, 'agy')))
        # Again: nothing changes.
        command.install(self.home, windows=True, user_path=store)
        self.assertEqual((store.value.count(self.bin), store.writes), (1, 1))
        command.remove(self.home, windows=True, user_path=store)
        self.assertEqual(store.value, r'C:\x\agy\bin;C:\y')
        self.assertEqual(os.listdir(self.bin), [])

    def test_on_macos_the_launcher_goes_in_the_profile_once_and_goes_away(self):
        zshrc = os.path.join(self.home, '.zshrc')
        with open(zshrc, 'w', encoding='utf-8') as file:
            file.write('export A=1')
        command.install(self.home, windows=False)
        command.install(self.home, windows=False)
        with open(zshrc, encoding='utf-8') as file:
            text = file.read()
        self.assertEqual(text.count(command.PROFILE_LINE), 1)
        self.assertTrue(text.startswith('export A=1\n'))
        with open(os.path.join(self.bin, 'agy'), encoding='utf-8') as file:
            launcher = file.read()
        self.assertTrue(launcher.startswith('#!/bin/sh\n'))
        self.assertIn('/venv/bin/python" "', launcher)
        self.assertTrue(launcher.rstrip().endswith('"$@"'))
        self.assertFalse(os.path.exists(os.path.join(self.home, '.bash_profile')))
        command.remove(self.home, windows=False)
        with open(zshrc, encoding='utf-8') as file:
            self.assertEqual(file.read(), 'export A=1\n')

    def test_the_launcher_runs_the_clone_when_there_is_one(self):
        clone = os.path.join(self.home, '.claude', 'local-mods', 'plugins', 'speedy-code', 'agy')
        self.assertNotEqual(command.host_path(self.home), os.path.join(clone, 'host.py'))
        os.makedirs(clone)
        open(os.path.join(clone, 'host.py'), 'w').close()
        self.assertEqual(command.host_path(self.home), os.path.join(clone, 'host.py'))

    def test_foco_off_by_default_verbosity_high_once_where_none_was_chosen(self):
        folder = os.path.join(self.home, '.gemini', 'antigravity-cli')
        os.makedirs(folder)
        path = os.path.join(folder, 'settings.json')
        with open(path, 'w', encoding='utf-8') as file:
            json.dump({'model': 'x'}, file)
        self.assertTrue(command.focus_default(self.home))
        with open(path, encoding='utf-8') as file:
            self.assertEqual(json.load(file), {'model': 'x', 'verbosity': 'high'})
        # Once: medium picked later in agy (which then writes no verbosity) stays medium.
        with open(path, 'w', encoding='utf-8') as file:
            json.dump({'model': 'x'}, file)
        self.assertFalse(command.focus_default(self.home))
        with open(path, encoding='utf-8') as file:
            self.assertEqual(json.load(file), {'model': 'x'})

    def test_a_level_chosen_before_is_kept_and_without_settings_one_is_made_with_high(self):
        folder = os.path.join(self.home, '.gemini', 'antigravity-cli')
        os.makedirs(folder)
        path = os.path.join(folder, 'settings.json')
        with open(path, 'w', encoding='utf-8') as file:
            json.dump({'verbosity': 'low'}, file)
        self.assertFalse(command.focus_default(self.home))
        with open(path, encoding='utf-8') as file:
            self.assertEqual(json.load(file), {'verbosity': 'low'})
        other = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, other, True)
        self.assertTrue(command.focus_default(other))
        with open(os.path.join(other, '.gemini', 'antigravity-cli', 'settings.json'), encoding='utf-8') as file:
            self.assertEqual(json.load(file), {'verbosity': 'high'})

    def test_without_agy_the_step_is_skipped_not_failed(self):
        import contextlib
        import io
        saved = command.agy_installed
        command.agy_installed = lambda home: False
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                code = command.main(['install'])
        finally:
            command.agy_installed = saved
        self.assertEqual(code, 0)
        self.assertTrue(out.getvalue().startswith('ok omitido: agy no está instalado'))
        self.assertFalse(os.path.exists(self.bin))


if __name__ == '__main__':
    unittest.main()
