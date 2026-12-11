"""The `agy` command: agy with speedy-code's bar, typed as plainly as `claude` or `opencode`.

    python agy_command.py install | remove

install writes a launcher named `agy` into ~/.claude/speedy-code/command (agy.cmd, and agy for Git Bash, on
Windows; agy on macOS) that runs agy/host.py with the mod's Python, and puts that folder first on the user's
PATH: on Windows in the user's Path (new terminals see it), on macOS in ~/.zshrc (and ~/.bash_profile when
there is one). The host runs agy itself by its own path, and hands agy's subcommands, prints, help and pipes
straight to agy (host.screen_wanted); SPEEDY_AGY_PLAIN=1 runs agy alone. The launcher runs the host of the
clone at ~/.claude/local-mods when there is one (what `git pull` keeps up to date), else the one beside this
script. remove takes the launcher and the PATH entry away.

It prints one line: "ok <text>" or "fail <text>", as extras.py does for the setup's steps.
"""
import json
import os
import sys

WINDOWS = sys.platform == 'win32'
# Written into the shell profiles, and how remove finds it again.
MARK = '# speedy-code: `agy` runs agy with its bar (plugins/speedy-code/setup/agy_command.py)'
PROFILE_LINE = 'export PATH="$HOME/.claude/speedy-code/command:$PATH"'


def data_dir(home):
    return os.path.join(home, '.claude', 'speedy-code')


HERE = os.path.dirname(os.path.abspath(__file__))


def host_path(home, here=HERE):
    """The host the launcher runs: the clone's, else the one beside this script."""
    clone = os.path.join(home, '.claude', 'local-mods', 'plugins', 'speedy-code', 'agy', 'host.py')
    return clone if os.path.isfile(clone) else os.path.join(os.path.dirname(here), 'agy', 'host.py')


def python_path(home, windows=WINDOWS):
    venv = os.path.join(data_dir(home), 'venv')
    return os.path.join(venv, 'Scripts', 'python.exe') if windows else os.path.join(venv, 'bin', 'python')


def launchers(python, host, windows=WINDOWS):
    """The launcher's files, {name: text}."""
    shell = ('#!/bin/sh\n'
             '# agy with speedy-code\'s bar (setup/agy_command.py wrote it). SPEEDY_AGY_PLAIN=1 agy runs agy alone.\n'
             'exec "%s" "%s" "$@"\n' % (python.replace('\\', '/'), host.replace('\\', '/')))  # Git Bash takes C:/
    if not windows:
        return {'agy': shell}
    return {'agy.cmd': '@echo off\r\n'
                       'rem agy with speedy-code\'s bar (setup/agy_command.py wrote it). '
                       'With SPEEDY_AGY_PLAIN=1 it runs agy alone.\r\n'
                       '"%s" "%s" %%*\r\n' % (python, host),
            'agy': shell}


def expanded(path):
    return os.path.normcase(os.path.normpath(os.path.expandvars(path.strip().strip('"'))))


def same_folder(one, other):
    return expanded(one) == expanded(other)


def path_with(value, folder):
    """The Path `value` with `folder` first, once."""
    rest = [entry for entry in value.split(';') if entry and not same_folder(entry, folder)]
    return ';'.join([folder] + rest)


def path_without(value, folder):
    return ';'.join(entry for entry in value.split(';') if entry and not same_folder(entry, folder))


class UserPath:
    """The user's Path on Windows, in the registry; new processes see it once Windows is told it changed."""

    def read(self):
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as key:
            try:
                return winreg.QueryValueEx(key, 'Path')[0]
            except FileNotFoundError:
                return ''

    def write(self, value):
        import ctypes
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment', 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, 'Path', 0, winreg.REG_EXPAND_SZ, value)
        # WM_SETTINGCHANGE to every window: Explorer, and the terminals it starts, read the new Path.
        result = ctypes.c_size_t()
        ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001A, 0, 'Environment', 0x0002, 3000,
                                                 ctypes.byref(result))


def profiles(home):
    """The shell profiles the PATH line goes in: ~/.zshrc always (macOS's shell), ~/.bash_profile if any."""
    found = [os.path.join(home, '.zshrc')]
    bash = os.path.join(home, '.bash_profile')
    return found + ([bash] if os.path.isfile(bash) else [])


def profile_with(text):
    if MARK in text:
        return text
    return text + ('' if not text or text.endswith('\n') else '\n') + '\n%s\n%s\n' % (MARK, PROFILE_LINE)


def profile_without(text):
    """`text` as it was before profile_with."""
    block = '%s\n%s\n' % (MARK, PROFILE_LINE)
    return text.replace('\n' + block, '', 1) if '\n' + block in text else text.replace(block, '', 1)


def rewrite(path, change):
    try:
        with open(path, encoding='utf-8') as file:
            text = file.read()
    except FileNotFoundError:
        text = ''
    changed = change(text)
    if changed != text:
        with open(path, 'w', encoding='utf-8', newline='\n') as file:
            file.write(changed)


def focus_default(home):
    """Foco off by default, as in Claude Code: agy's verbosity high (every tool call, command and thought shown),
    once, where no level was chosen. agy writes only what differs from its own default (medium), so medium picked
    later leaves no key: the mark in speedy's data folder keeps this from running again. Whether it set it."""
    mark = os.path.join(data_dir(home), 'agy-focus-default')
    if os.path.exists(mark):
        return False
    path = os.path.join(home, '.gemini', 'antigravity-cli', 'settings.json')
    try:
        with open(path, encoding='utf-8') as file:
            settings = json.load(file)
    except FileNotFoundError:
        settings = {}
    changed = isinstance(settings, dict) and 'verbosity' not in settings
    if changed:
        settings['verbosity'] = 'high'
        os.makedirs(os.path.dirname(path), exist_ok=True)
        temporary = path + '.speedy-tmp'
        with open(temporary, 'w', encoding='utf-8') as file:
            json.dump(settings, file, indent=2, ensure_ascii=False)
        os.replace(temporary, path)
    os.makedirs(os.path.dirname(mark), exist_ok=True)
    with open(mark, 'w', encoding='utf-8') as file:
        file.write('verbosity high set' if changed else 'a level was chosen')
    return changed


def install(home, windows=WINDOWS, user_path=None):
    folder = os.path.join(data_dir(home), 'command')
    os.makedirs(folder, exist_ok=True)
    host = host_path(home)
    try:
        focus_default(home)
    except (OSError, ValueError):
        pass
    for name, text in launchers(python_path(home, windows), host, windows).items():
        path = os.path.join(folder, name)
        with open(path, 'w', encoding='utf-8', newline='') as file:
            file.write(text)
        os.chmod(path, 0o755)
    if windows:
        user_path = user_path or UserPath()
        value = user_path.read()
        if path_with(value, folder) != value:
            user_path.write(path_with(value, folder))
        return 'agy abre agy con la barra (en una terminal nueva); corre %s' % host
    for profile in profiles(home):
        rewrite(profile, profile_with)
    return 'agy abre agy con la barra (en una terminal nueva o tras source ~/.zshrc); corre %s' % host


def remove(home, windows=WINDOWS, user_path=None):
    folder = os.path.join(data_dir(home), 'command')
    for name in ('agy.cmd', 'agy'):
        try:
            os.remove(os.path.join(folder, name))
        except FileNotFoundError:
            pass
    if windows:
        user_path = user_path or UserPath()
        value = user_path.read()
        if path_without(value, folder) != value:
            user_path.write(path_without(value, folder))
    else:
        for profile in profiles(home):
            if os.path.isfile(profile):
                rewrite(profile, profile_without)
    return 'agy vuelve a ser agy solo'


def agy_installed(home, windows=WINDOWS):
    """Whether agy itself is on this machine, where its installer puts it or on the PATH (past the launcher)."""
    import shutil
    own = (os.path.join(os.environ.get('LOCALAPPDATA', ''), 'agy', 'bin', 'agy.exe') if windows
           else os.path.join(home, '.local', 'bin', 'agy'))
    skip = os.path.normcase(os.path.join(data_dir(home), 'command'))
    path = os.pathsep.join(folder for folder in os.environ.get('PATH', '').split(os.pathsep)
                           if os.path.normcase(os.path.normpath(folder)) != skip)
    return os.path.isfile(own) or bool(shutil.which('agy', path=path))


def main(argv):
    if len(argv) != 1 or argv[0] not in ('install', 'remove'):
        print('fail uso: agy_command.py install | remove')
        return 2
    # agy is optional: without it the step is skipped, not failed.
    if argv[0] == 'install' and not agy_installed(os.path.expanduser('~')):
        print('ok omitido: agy no está instalado (opcional: instalalo y corré la instalación otra vez)')
        return 0
    try:
        said = (install if argv[0] == 'install' else remove)(os.path.expanduser('~'))
    except OSError as error:
        print('fail %s' % error)
        return 1
    print('ok %s' % said)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
