"""Types the command back to a conversation at the shell's prompt once the host has ended (Enter runs it):
retype.py <host pid> <file>. The host starts it as it starts, before it puts itself in its job, so it outlives
the host without leaving any job; it shares the host's console. When the host has ended it reads `file`,
which the host writes only as the person leaves (×, /exit): no file, nothing is typed."""
import ctypes
import os
import re
import sys
from ctypes import wintypes

SYNCHRONIZE = 0x00100000
INFINITE = 0xFFFFFFFF
WAIT_OBJECT_0 = 0
INVALID_HANDLE = wintypes.HANDLE(-1).value
# What the host writes: its launcher, then --conversation and agy's id; nothing else is ever typed.
COMMAND = re.compile(r'(?:& "[^"\r\n]+"|[^\s"&|<>^;\r\n]+) --conversation [0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}')


class KEY(ctypes.Structure):
    _fields_ = [('bKeyDown', wintypes.BOOL), ('wRepeatCount', wintypes.WORD), ('wVirtualKeyCode', wintypes.WORD),
                ('wVirtualScanCode', wintypes.WORD), ('UnicodeChar', wintypes.WCHAR),
                ('dwControlKeyState', wintypes.DWORD)]


class EVENT(ctypes.Union):
    _fields_ = [('KeyEvent', KEY), ('pad', ctypes.c_byte * 16)]


class RECORD(ctypes.Structure):
    _fields_ = [('EventType', wintypes.WORD), ('Event', EVENT)]


def records(text, scan_of=None):
    """Each sign of `text` as a key pressed and let go, with its virtual key (the shell's line editor reads
    both)."""
    scan_of = scan_of or ctypes.WinDLL('user32').VkKeyScanW
    made = (RECORD * (2 * len(text)))()
    for index, sign in enumerate(text):
        scan = scan_of(ord(sign))
        known = scan not in (-1, 0xffff)
        key = scan & 0xff if known else 0
        shift = 0x0010 if known and scan & 0x100 else 0
        for down in (0, 1):
            one = made[2 * index + down]
            one.EventType = 1
            one.Event.KeyEvent = KEY(not down, 1, key, 0, sign, shift)
    return made


def read_command(path):
    """The command the host left, once; '' when it left none or something that is not one."""
    try:
        with open(path, encoding='utf-8') as file:
            text = file.read().strip()
        os.remove(path)
    except OSError:
        return ''
    return text if COMMAND.fullmatch(text) else ''


def main():
    pid, path = int(sys.argv[1]), sys.argv[2]
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.CreateFileW.restype = wintypes.HANDLE
    host = kernel32.OpenProcess(SYNCHRONIZE, False, pid)
    # Only once the host has surely ended: else the keys would go to it, or to agy.
    if not host or kernel32.WaitForSingleObject(wintypes.HANDLE(host), INFINITE) != WAIT_OBJECT_0:
        return 1
    command = read_command(path)
    if not command:
        return 0
    console = kernel32.CreateFileW('CONIN$', 0xC0000000, 3, None, 3, 0, None)
    if not console or console == INVALID_HANDLE:
        return 1
    made = records(command)
    written = wintypes.DWORD()
    ok = kernel32.WriteConsoleInputW(wintypes.HANDLE(console), made, len(made), ctypes.byref(written))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
