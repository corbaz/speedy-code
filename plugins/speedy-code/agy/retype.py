"""Types a command into the console's input once the host has ended, so the shell that ran speedy-agy shows it
ready at its prompt (Enter runs it): retype.py <host pid> <text>. The host starts it as it ends; it shares the
host's console and leaves the host's job, so it outlives it."""
import ctypes
import sys
from ctypes import wintypes

SYNCHRONIZE = 0x00100000


class KEY(ctypes.Structure):
    _fields_ = [('bKeyDown', wintypes.BOOL), ('wRepeatCount', wintypes.WORD), ('wVirtualKeyCode', wintypes.WORD),
                ('wVirtualScanCode', wintypes.WORD), ('UnicodeChar', wintypes.WCHAR),
                ('dwControlKeyState', wintypes.DWORD)]


class EVENT(ctypes.Union):
    _fields_ = [('KeyEvent', KEY), ('pad', ctypes.c_byte * 16)]


class RECORD(ctypes.Structure):
    _fields_ = [('EventType', wintypes.WORD), ('Event', EVENT)]


def records(text):
    """Each sign of `text` as a key pressed and let go, with its virtual key (the shell's line editor reads
    both)."""
    user32 = ctypes.WinDLL('user32')
    made = (RECORD * (2 * len(text)))()
    for index, sign in enumerate(text):
        scan = user32.VkKeyScanW(ord(sign))
        key = scan & 0xff if scan != -1 else 0
        shift = 0x0010 if scan != -1 and scan & 0x100 else 0
        for down in (0, 1):
            one = made[2 * index + down]
            one.EventType = 1
            one.Event.KeyEvent = KEY(not down, 1, key, 0, sign, shift)
    return made


def main():
    pid, text = int(sys.argv[1]), sys.argv[2]
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.CreateFileW.restype = wintypes.HANDLE
    host = kernel32.OpenProcess(SYNCHRONIZE, False, pid)
    if host:
        kernel32.WaitForSingleObject(wintypes.HANDLE(host), 30000)
    console = kernel32.CreateFileW('CONIN$', 0xC0000000, 3, None, 3, 0, None)
    made = records(text)
    written = wintypes.DWORD()
    kernel32.WriteConsoleInputW(wintypes.HANDLE(console), made, len(made), ctypes.byref(written))
    return 0


if __name__ == '__main__':
    sys.exit(main())
