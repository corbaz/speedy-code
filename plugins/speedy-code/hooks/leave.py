"""Leaves the terminal as Claude Code ends: its screen cleared and the command back to the session written.

leave.py <command>               run by the mod as the session ends: starts the waiter below and returns at once
leave.py --wait <pid> <command>  waits for Claude Code (<pid>) to end, then clears the screen of its terminal,
                                 writes how to come back and asks the shell for its prompt again

Claude Code's hooks module has no way to write on the terminal after Claude Code has given it back, so a process
that outlives it does. The command is only written (the mod puts it on the clipboard itself)."""
import os
import re
import subprocess
import sys
import time

# What the mod hands over: an optional `cd <folder>; ` and `claude --resume <id>`, nothing else is ever written,
# and nothing a terminal would read as an order to it (an escape sequence in a folder's name).
COMMAND = re.compile(r"(?:cd (?:[\w.:\\/-]+|'[^\x00-\x1f\x7f-\x9f]*'); )?claude --resume [\w-]+")
# The screen given back and cleared (the shell's history above stays), as agy's host leaves it.
CLEAR = '\x1b[r\x1b[?1000l\x1b[?1002l\x1b[?1003l\x1b[?1006l\x1b[?1049l\x1b[0m\x1b[?25h\x1b[2J\x1b[H'


def farewell(command):
    """What the terminal is left with: cleared, and how to come back when there is a way."""
    if not command:
        return CLEAR
    return '%s\x1b[38;2;134;142;150mPara volver a esta conversación:\x1b[0m\r\n  \x1b[38;2;255;212;59m%s\x1b[0m\r\n' % (
        CLEAR, command)


def waiter_argv(pid, command):
    return [sys.executable, os.path.abspath(__file__), '--wait', str(pid), command]


def ancestors():
    """This process's ancestors, the nearest first, as (pid, program's name)."""
    found = []
    if sys.platform == 'win32':
        import ctypes
        from ctypes import wintypes

        class ENTRY(ctypes.Structure):
            _fields_ = [('dwSize', wintypes.DWORD), ('cntUsage', wintypes.DWORD), ('th32ProcessID', wintypes.DWORD),
                        ('th32DefaultHeapID', ctypes.c_size_t), ('th32ModuleID', wintypes.DWORD),
                        ('cntThreads', wintypes.DWORD), ('th32ParentProcessID', wintypes.DWORD),
                        ('pcPriClassBase', wintypes.LONG), ('dwFlags', wintypes.DWORD), ('szExeFile', wintypes.WCHAR * 260)]
        kernel = ctypes.WinDLL('kernel32')
        kernel.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        snapshot = kernel.CreateToolhelp32Snapshot(2, 0)
        entry = ENTRY()
        entry.dwSize = ctypes.sizeof(ENTRY)
        table = {}
        more = kernel.Process32FirstW(wintypes.HANDLE(snapshot), ctypes.byref(entry))
        while more:
            table[entry.th32ProcessID] = (entry.th32ParentProcessID, entry.szExeFile)
            more = kernel.Process32NextW(wintypes.HANDLE(snapshot), ctypes.byref(entry))
        kernel.CloseHandle(wintypes.HANDLE(snapshot))
        pid = table.get(os.getpid(), (0, ''))[0]
        while pid in table and len(found) < 8:
            found.append((pid, table[pid][1]))
            pid = table[pid][0]
        return found
    pid = os.getppid()
    while pid > 1 and len(found) < 8:
        try:
            said = subprocess.run(['ps', '-o', 'ppid=,comm=', '-p', str(pid)], capture_output=True, text=True, timeout=5).stdout.split(None, 1)
        except (OSError, subprocess.SubprocessError):
            break
        if len(said) < 2:
            break
        found.append((pid, said[1].strip()))
        pid = int(said[0]) if said[0].isdigit() else 0
    return found


def claude_pid(chain=None):
    """Claude Code's process: the nearest ancestor named claude (Python's own launcher of a venv may stand in
    between), else the parent."""
    chain = ancestors() if chain is None else chain
    for pid, name in chain:
        if os.path.basename(name.replace('\\', '/')).lower().split('.')[0] == 'claude':
            return pid
    # Claude Code under another name (run by node): the nearest ancestor that is not Python's own launcher.
    for pid, name in chain:
        if not os.path.basename(name.replace('\\', '/')).lower().startswith(('python', 'py.')):
            return pid
    return chain[0][0] if chain else os.getppid()


def start(command, popen=subprocess.Popen, parent=None):
    """The waiter, started so that it outlives this process and Claude Code: its own group (and, on Windows, out
    of Claude Code's job when it may leave it)."""
    pid = claude_pid() if parent is None else parent
    argv = waiter_argv(pid, command)
    quiet = {'stdin': subprocess.DEVNULL, 'stdout': subprocess.DEVNULL, 'stderr': subprocess.DEVNULL, 'close_fds': True}
    if sys.platform != 'win32':
        # The terminal's device is asked for now, while this process still has it.
        # Its own group, in the terminal's session still: it types Enter there at the end, which only a process
        # of that terminal may.
        return popen(argv + [tty_of(pid)], preexec_fn=os.setpgrp, **quiet)
    group, breakaway, hidden = 0x00000200, 0x01000000, 0x08000000
    try:
        return popen(argv, creationflags=group | breakaway | hidden, **quiet)
    except OSError:
        # A job that lets none of its processes leave: the waiter stays in it.
        return popen(argv, creationflags=group | hidden, **quiet)


def tty_of(pid):
    """The device of the terminal `pid` runs in (`/dev/ttys003`); '' with none."""
    try:
        name = subprocess.run(['ps', '-o', 'tty=', '-p', str(pid)], capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ''
    return '/dev/' + name if name and name != '??' else ''


def wait_posix(pid, tty, command, seconds=600):
    import signal
    # The terminal closed meanwhile, or a write the terminal holds back: the waiter ends, or goes on, unharmed.
    for name in ('SIGHUP', 'SIGTTOU'):
        signal.signal(getattr(signal, name), signal.SIG_IGN)
    end = time.time() + seconds
    while time.time() < end:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            break
        except OSError:
            pass
        time.sleep(0.05)
    else:
        # Nothing is written unless Claude Code is seen to end: its screen is its own until then.
        return 1
    if not tty:
        return 1
    # The shell has drawn its prompt by now, and the clearing takes it: Enter at it draws it again, free.
    time.sleep(0.2)
    # Opened to read as well: the terminal takes a key only from who may read it.
    out = os.open(tty, os.O_RDWR | os.O_NOCTTY)
    try:
        os.write(out, farewell(command).encode('utf-8'))
        try:
            import fcntl
            import termios
            fcntl.ioctl(out, termios.TIOCSTI, b'\n')
        except (OSError, ImportError, AttributeError):
            # A system that lets no process type: the command stays written, the prompt comes with the next key.
            pass
    finally:
        os.close(out)
    return 0


def wait_windows(pid, command, seconds=600):
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.WaitForSingleObject.restype = wintypes.DWORD
    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD,
                                   wintypes.DWORD, wintypes.HANDLE]
    kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel.WriteConsoleW.argtypes = [wintypes.HANDLE, wintypes.LPCWSTR, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD),
                                     ctypes.c_void_p]
    # Claude Code's console, taken while Claude Code still has it: this process was started with none.
    kernel.FreeConsole()
    if not kernel.AttachConsole(pid):
        return 1
    # Nothing is written, and no key pressed, unless Claude Code is seen to end: its screen is its own until then.
    process = kernel.OpenProcess(0x00100000, False, pid)
    if not process:
        return 1
    ended = kernel.WaitForSingleObject(process, seconds * 1000) == 0
    kernel.CloseHandle(process)
    if not ended:
        return 1
    time.sleep(0.2)
    invalid = wintypes.HANDLE(-1).value
    out = kernel.CreateFileW('CONOUT$', 0xC0000000, 3, None, 3, 0, None)
    if out in (None, invalid):
        return 1
    mode = wintypes.DWORD()
    if kernel.GetConsoleMode(wintypes.HANDLE(out), ctypes.byref(mode)):
        # The escape sequences are read as such.
        kernel.SetConsoleMode(wintypes.HANDLE(out), mode.value | 0x0004)
    text = farewell(command)
    written = wintypes.DWORD()
    kernel.WriteConsoleW(out, text, len(text), ctypes.byref(written), None)
    kernel.CloseHandle(wintypes.HANDLE(out))
    press_enter(kernel)
    return 0


def press_enter(kernel):
    """Enter at the shell's prompt, which the clearing took with it: the shell draws it again, free."""
    import ctypes
    from ctypes import wintypes

    class KEY(ctypes.Structure):
        _fields_ = [('bKeyDown', wintypes.BOOL), ('wRepeatCount', wintypes.WORD), ('wVirtualKeyCode', wintypes.WORD),
                    ('wVirtualScanCode', wintypes.WORD), ('UnicodeChar', wintypes.WCHAR),
                    ('dwControlKeyState', wintypes.DWORD)]

    class EVENT(ctypes.Union):
        _fields_ = [('KeyEvent', KEY), ('pad', ctypes.c_byte * 16)]

    class RECORD(ctypes.Structure):
        _fields_ = [('EventType', wintypes.WORD), ('Event', EVENT)]

    keys = (RECORD * 2)()
    for index, down in enumerate((True, False)):
        keys[index].EventType = 1
        keys[index].Event.KeyEvent = KEY(down, 1, 0x0D, 0x1C, '\r', 0)
    source = kernel.CreateFileW('CONIN$', 0xC0000000, 3, None, 3, 0, None)
    if source in (None, wintypes.HANDLE(-1).value):
        return
    done = wintypes.DWORD()
    kernel.WriteConsoleInputW(wintypes.HANDLE(source), keys, 2, ctypes.byref(done))
    kernel.CloseHandle(wintypes.HANDLE(source))


def main(argv):
    if len(argv) >= 3 and argv[0] == '--wait':
        if not argv[1].isdigit() or not COMMAND.fullmatch(argv[2]):
            return 2
        if sys.platform == 'win32':
            return wait_windows(int(argv[1]), argv[2])
        return wait_posix(int(argv[1]), argv[3] if len(argv) > 3 else '', argv[2])
    if len(argv) != 1 or not COMMAND.fullmatch(argv[0]):
        return 2
    start(argv[0])
    print('started')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
