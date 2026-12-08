"""speedy-code for the Antigravity CLI (agy).

agy lets no plugin draw in its screen, so this host runs agy in a pseudo console one row shorter than the
window and draws speedy's bar of buttons on the last row. agy's output reaches the window as agy wrote it:
only a few of its terminal requests are changed on the way (see OutputFilter). A click on the last row is a
button's; every other key and click goes to agy.

    python host.py [agy arguments...]
"""
import json
import os
import re
import sys
import threading
import time
import unicodedata

FOOTER_ROWS = 1

# ---- Widths -------------------------------------------------------------------------------------------


def cells(text):
    """How many cells a terminal gives `text`: a wide sign or an emoji two, a joiner or a selector none."""
    total = 0
    for index, sign in enumerate(text):
        code = ord(sign)
        if code in (0x200D, 0xFE0E) or unicodedata.combining(sign):
            continue
        if code == 0xFE0F:
            # The emoji form of the sign before it: two cells where the sign alone took one.
            if index > 0 and cell(text[index - 1]) == 1:
                total += 1
            continue
        total += cell(sign)
    return total


def cell(sign):
    code = ord(sign)
    if code >= 0x1F000 or unicodedata.east_asian_width(sign) in ('W', 'F'):
        return 2
    return 1


# ---- What agy writes ----------------------------------------------------------------------------------

# One escape sequence: CSI, OSC, DCS/APC/PM/SOS strings, or ESC and its final sign.
SEQUENCE = re.compile(
    r'\x1b\[[0-?]*[ -/]*[@-~]'
    r'|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)'
    r'|\x1b[P_^X][\s\S]*?\x1b\\'
    r'|\x1b[ -/]*[0-OQ-WYZ\\`a-~]'
)
# A sequence begun at the end of a read and not ended in it.
UNFINISHED = re.compile(r'\x1b(?:\[[0-?]*[ -/]*|\][^\x07\x1b]*\x1b?|[P_^X][\s\S]*|[ -/]*)\Z')
# The mouse modes the host keeps on for its own buttons: agy turning them off only stops its own reports.
HOST_MOUSE = {'1000', '1006'}
MOUSE_MODES = {'9', '1000', '1001', '1002', '1003', '1005', '1006', '1015', '1016'}
ALT_SCREENS = {'47', '1047', '1049'}
# Modes agy asks the terminal about (DECRQM) as it starts, answered by the host as Windows Terminal answers
# them: synchronized output can be set and reset (2), grapheme clusters are always on (3). Passed on, the
# answers came back one read apart, and agy, done waiting after the first, took the second for typed keys.
ANSWERED_MODES = {'2026': 2, '2027': 3}
MODE_QUERY = re.compile(r'\x1b\[\?(\d+)\$p')


class OutputFilter:
    """Passes agy's output on, holding back a sequence cut at the end of a read, and changes what would
    reach the bar's row or take its mouse: a scroll region is kept above the bar, win32 input mode is not
    asked of the window (its keys would come as records the bar cannot read), and agy's mouse modes are
    noted instead of turning the host's off."""

    def __init__(self):
        self.held = ''
        self.mouse = set()
        # Answers the host gives agy itself, written to agy all at once after the text they came in.
        self.answers = []

    def feed(self, text):
        """Returns the text to write and whether the bar must be drawn again after it."""
        text = self.held + text
        self.held = ''
        cut = text.rfind('\x1b')
        if cut != -1 and UNFINISHED.match(text, cut):
            tail = text[cut:]
            # An OSC or DCS string can be long: held only while it may still end.
            if len(tail) < 4096:
                self.held = tail
                text = text[:cut]
        out = []
        redraw = False
        position = 0
        for found in SEQUENCE.finditer(text):
            out.append(text[position:found.start()])
            position = found.end()
            changed, again = self.sequence(found.group())
            out.append(changed)
            redraw = redraw or again
        out.append(text[position:])
        return ''.join(out), redraw

    def sequence(self, seq):
        if seq == '\x1bc':
            return seq, True
        asked = MODE_QUERY.fullmatch(seq)
        if asked and asked.group(1) in ANSWERED_MODES:
            self.answers.append('\x1b[?%s;%d$y' % (asked.group(1), ANSWERED_MODES[asked.group(1)]))
            return '', False
        if seq.startswith('\x1b[?') and seq[-1] in 'hl':
            kept = []
            redraw = False
            for mode in seq[3:-1].split(';'):
                if mode == '9001':
                    continue
                if mode in MOUSE_MODES:
                    if seq[-1] == 'h':
                        self.mouse.add(mode)
                    else:
                        self.mouse.discard(mode)
                        if mode in HOST_MOUSE:
                            continue
                if mode in ALT_SCREENS:
                    redraw = True
                kept.append(mode)
            return ('\x1b[?%s%s' % (';'.join(kept), seq[-1]) if kept else ''), redraw
        if seq.startswith('\x1b[') and seq[-1] == 'J':
            return seq, True
        if seq.startswith('\x1b[') and seq[-1] == 'r' and not seq.startswith('\x1b[?'):
            # agy's own region is inside the rows it was given; only a reset would free the bar's row.
            return (seq if seq[2:-1].strip(';') else ''), True
        return seq, False

    def wants_mouse(self):
        return bool(self.mouse & {'9', '1000', '1002', '1003'})


# ---- agy's prompt, read from a copy of its screen ------------------------------------------------------

# Sequences pyte does not know and would print as text: private markers < = > (kitty keyboard, modifyOtherKeys)
# and intermediates such as $ (mode queries).
UNKNOWN_TO_PYTE = re.compile(r'\x1b\[[<=>][0-?]*[ -/]*[@-~]|\x1b\[[0-?]*[ -/]+[@-~]')
# The prompt's marker, at the start of its first row, and the rules above and below it.
PROMPT_MARK = '> '
# The gray of the hint an empty prompt shows (`Auto mode: ...`).
HINT_COLOR = '9aa0a6'
# The keys hint agy's lists and panels show.
PANEL_MARK = '↑/↓ Navigate'
RULE = '─'


class Mirror:
    """A copy of agy's screen, kept by pyte from what agy writes, to read what its prompt holds: a button
    types a command only in an empty prompt, so nobody's text is ever sent by one."""

    def __init__(self, rows, cols):
        import pyte
        self.lock = threading.Lock()
        self.screen = pyte.Screen(cols, rows)
        self.stream = pyte.Stream(self.screen)

    def feed(self, text):
        with self.lock:
            try:
                self.stream.feed(UNKNOWN_TO_PYTE.sub('', text))
            except Exception as error:  # noqa: BLE001 - a copy pyte cannot follow only stops the buttons that read it
                debug('mirror', repr(error))
                self.broken = True

    broken = False

    def resize(self, rows, cols):
        with self.lock:
            self.screen.resize(rows, cols)

    def panel_open(self):
        """Whether a list or panel of agy's is open (its keys hint, `↑/↓ Navigate`, is shown): a list of
        conversations keeps the prompt above it, and what a button typed would go to the list's search."""
        with self.lock:
            return any(PANEL_MARK in ''.join(cell.data for cell in self.screen.buffer[y].values())
                       for y in range(self.screen.lines))

    def draft(self):
        """What the prompt holds: '' when empty (its gray hint is no text; typed text has other colors,
        a command blue), None when no prompt is shown (a panel or a list of agy's is open)."""
        with self.lock:
            if self.broken:
                return None
            buffer, cols = self.screen.buffer, self.screen.columns
            rows = [''.join(buffer[y][x].data for x in range(cols)) for y in range(self.screen.lines)]
            # The lowest '> ' row between two rules: the list of commands agy opens under the prompt
            # also starts with '> ' under a rule, but no rule closes it.
            for top in range(len(rows) - 1, 0, -1):
                if not (rows[top].startswith(PROMPT_MARK) and rows[top - 1].startswith(RULE * 3)):
                    continue
                end = next((y for y in range(top + 1, len(rows)) if rows[y].startswith(RULE * 3)), None)
                if end is not None:
                    break
            else:
                return None
            lines = []
            for y in range(top, end):
                line = buffer[y]
                lines.append(''.join(' ' if line[x].fg == HINT_COLOR else line[x].data
                                     for x in range(len(PROMPT_MARK), cols)).rstrip())
            return '\n'.join(lines).strip()


# ---- What the person types ----------------------------------------------------------------------------

MOUSE = re.compile(r'\x1b\[<(\d+);(\d+);(\d+)([Mm])')
# What agy prints as it ends: `agy --conversation=<id>` to resume it.
RESUME_LINE = re.compile(r'--conversation=([0-9a-fA-F-]{8,})')


class InputSplitter:
    """Splits what the window sends into mouse reports and the rest, holding back a report cut in two."""

    def __init__(self):
        self.held = ''

    def feed(self, text):
        """Yields ('keys', text) and ('mouse', (button, x, y, pressed, raw)) in the order they came."""
        text = self.held + text
        self.held = ''
        cut = text.rfind('\x1b[<')
        if cut != -1 and not MOUSE.match(text, cut) and re.fullmatch(r'\x1b\[<[\d;]*', text[cut:]):
            self.held = text[cut:]
            text = text[:cut]
        position = 0
        for found in MOUSE.finditer(text):
            if found.start() > position:
                yield 'keys', text[position:found.start()]
            button, x, y, kind = found.groups()
            yield 'mouse', (int(button), int(x), int(y), kind == 'M', found.group())
            position = found.end()
        if position < len(text):
            yield 'keys', text[position:]


# ---- The bar ------------------------------------------------------------------------------------------

GRAY = '#adb5bd'
DIM = '#5c636a'
GREEN = '#51cf66'
MODEL_COLOR = '#8ab4f8'
EFFORT_COLORS = {'low': '#51cf66', 'medium': '#ffd43b', 'high': '#ff922b', 'xhigh': '#ff6b6b', 'max': '#ff6b6b'}
MODE_COLORS = {'auto': '#51cf66', 'accept-edits': '#ffd43b', 'plan': '#748ffc', 'default': GRAY}
# Keys agy takes as the person's: a round that empties a line of the prompt (Ctrl+K, Ctrl+U, Backspace,
# Delete), Enter, Shift+Tab, F5, its paste.
CLEAR_ROUND = '\x0b\x15\x7f\x1b[3~'
# One key of a string: an escape sequence or a single sign.
KEY = re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]|.', re.S)
ENTER = '\r'
SHIFT_TAB = '\x1b[Z'
F5 = '\x1b[15~'
PASTE = '\x16'


def hex_color(color, background=False):
    red, green, blue = (int(color[index:index + 2], 16) for index in (1, 3, 5))
    return '\x1b[%d;2;%d;%d;%dm' % (48 if background else 38, red, green, blue)


class Button:
    def __init__(self, key, label, color, tip, bold=False):
        self.key, self.label, self.color, self.tip, self.bold = key, label, color, tip, bold
        self.start = 0

    @property
    def width(self):
        return cells(self.label)


# Claude Code's speedy saves the icon set chosen in ⚙ → Barra de Estado here; agy's bar draws the same.
CLAUDE_STORE = os.path.join(os.path.expanduser('~'), '.claude', 'plugins', 'store')

# Each emoji the bar writes, with the Nerd Fonts glyph Claude Code's bar draws for it (register.tsx, NERD_ICONS).
NERD_ICONS = {
    '📋': '', '📥': '', '🖼': '', '🗑': '', '📸': '', '🗜': '',
    '🔊': '', '🔇': '', '📎': '', '🎙': '', '🖋': '', '⏳': '',
    '🔄': '', '⚙': '', '×': '', '⏎': '', '☰': '', '⏵': '', '⏸': '',
}
NERD_SIGN = re.compile('(%s)[︎️]?' % '|'.join(NERD_ICONS))
# A glyph spills over the cell after it: a no-break space, so the terminal paints it in the glyph's color.
GLYPH_GAP = ' '
# With glyphs, as Claude Code's bar colors them (register.tsx, NERD_COLORS): an emoji has its own colors.
NERD_COLORS = {'copy': '#74c0fc', 'paste': '#63e6be', 'texts': '#63e6be', 'image': '#b197fc', 'images': '#b197fc',
               'shot': '#ffa8a8', 'clear': '#ff8787', 'reload': '#4dabf7', 'settings': '#ced4da'}


def icon_set():
    """'nerd' or 'emoji', as chosen for Claude Code's bar; emoji when nothing was chosen."""
    try:
        names = [name for name in os.listdir(CLAUDE_STORE) if name.startswith('speedy-code_speedy-code-')]
        with open(os.path.join(CLAUDE_STORE, names[0]), encoding='utf-8') as file:
            return 'nerd' if json.load(file).get('icons') == 'nerd' else 'emoji'
    except (OSError, IndexError, ValueError, AttributeError):
        return 'emoji'


def nerd_text(text):
    """`text` with each emoji as its glyph and a cell after it to spill over; × is thin and takes none."""
    return NERD_SIGN.sub(lambda found: NERD_ICONS[found.group(1)] + ('' if found.group(1) == '×' else GLYPH_GAP), text)


def buttons(state, icons='emoji'):
    """The bar's groups, in order, from agy's state as its log gives it: each a list of buttons,
    `|` standing for the dim bar that sets a group off; drawn with `icons`, as Claude Code's bar is."""
    groups = plain_buttons(state)
    if icons == 'nerd':
        for group in groups:
            for one in group:
                if one != '|':
                    one.label = nerd_text(one.label).replace('▾ ', ' ')
                    if one.color != DIM:
                        one.color = NERD_COLORS.get(one.key, one.color)
    return groups


def plain_buttons(state):
    model = state.get('model') or {}
    name = model.get('display_name') or model.get('id') or 'modelo'
    effort = (model.get('effort') or '').lower()
    # agy names the model with its effort (`Gemini 4 Neon (Medium)`), and at times gives the effort only
    # there: the effort has its own button.
    named = re.match(r'(.*?)\s*\(([^()]+)\)$', name)
    suffix = named.group(2).lower() if named else ''
    if suffix in EFFORT_COLORS and effort in ('', suffix):
        name, effort = named.group(1), suffix
    mode = (state.get('cycle_mode') or '').lower() or 'modo'
    tools = [
        Button('shot', ' 📸 ', DIM, 'captura de pantalla (falta)'),
        Button('copy', ' 📋 ', GRAY, 'copiar la última respuesta'),
        Button('paste', ' 📥', GRAY, 'pegar del portapapeles'),
        Button('texts', '▾ ', DIM, 'historial de textos (falta)'),
        Button('image', ' 🖼️', GRAY, 'pegar imagen'),
        Button('images', '▾ ', DIM, 'historial de imágenes (falta)'),
        Button('clear', ' 🗑️ ', GRAY, 'borrar el prompt'),
    ]
    # The model's ▾ only when there is no effort beside it to carry one, as in Claude Code's bar.
    model_group = ['|', Button('model', (' %s ' if effort else ' %s ▾ ') % name, MODEL_COLOR, 'modelo', True)]
    if effort:
        model_group.append(Button('effort', '· %s ▾ ' % effort, EFFORT_COLORS.get(effort, GRAY), 'esfuerzo', True))
    return [
        tools,
        model_group,
        [Button('mode', ' %s ▾ ' % mode, MODE_COLORS.get(mode, GRAY), 'modo de permisos', True)],
        ['|', Button('switch', ' 🔊 ', DIM, 'narrador (falta)'), Button('play', ' ⏵ ', DIM, 'repetir audio (falta)'),
         Button('clip', ' 📎 ', DIM, 'historial de audios (falta)')],
        [Button('mic', ' 🎙️ ', GRAY, 'dictar')],
        ['|', Button('polish', ' 🖋️ ', DIM, 'corregir prompt (falta)')],
        [Button('send', ' ⏎ ', GREEN, 'enviar prompt'), Button('sessions', ' ☰ ', '#63e6be', 'historial de chats')],
        [Button('compact', ' 🗜️ ', '#ff6b6b', 'compactar chat')],
        [Button('new', ' + ', GREEN, 'nuevo chat')],
        ['|', Button('reload', ' 🔄 ', GRAY, 'reiniciar agy')],
        [Button('settings', ' ⚙️ ', GRAY, 'configuración')],
        [Button('exit', ' × ', '#ff6b6b', 'salir', True)],
    ]


# Dropped first when the window is narrow, as Claude Code's bar moves them to its ⋯ panel.
DROP_ORDER = [9, 3, 5, 0, 2, 7]


def lay_out(groups, width):
    """The buttons that fit in `width` cells, centered as Claude Code's bar is, each with its first column
    (1-based) set; and the columns of the bars between groups."""
    groups = list(groups)
    alive = list(range(len(groups)))

    def size(index):
        return sum(1 if one == '|' else one.width for one in groups[index])

    for drop in DROP_ORDER:
        if sum(size(index) for index in alive) <= width - 1:
            break
        if drop in alive:
            alive.remove(drop)
    column = 1 + max(0, (width - sum(size(index) for index in alive)) // 2)
    placed, bars = [], []
    for index in alive:
        for one in groups[index]:
            if one == '|':
                bars.append(column)
                column += 1
                continue
            one.start = column
            placed.append(one)
            column += one.width
    return placed, bars


def draw(placed, bars, row, flashed=None, note=''):
    """The text that draws the bar on `row`, leaving agy's cursor and colors as they were."""
    out = ['\x1b7', '\x1b[%d;1H' % row, '\x1b[0m\x1b[2K']
    if note:
        out.append('\x1b[2G%s%s\x1b[0m' % (hex_color('#ffd43b'), note))
    else:
        for column in bars:
            out.append('\x1b[%dG\x1b[2m│\x1b[0m' % column)
        for one in placed:
            color = GREEN if one.key == flashed else one.color
            out.append('\x1b[%dG%s%s%s\x1b[0m' % (one.start, '\x1b[1m' if one.bold or one.key == flashed else '',
                                                   hex_color(color), one.label))
    out.append('\x1b8')
    return ''.join(out)


def hit(placed, column):
    for one in placed:
        if one.start <= column < one.start + one.width:
            return one
    return None


# ---- The session's state, from agy's log --------------------------------------------------------------


def state_dir():
    base = os.environ.get('LOCALAPPDATA') or os.path.join(os.path.expanduser('~'), '.cache')
    folder = os.path.join(base, 'speedy-code', 'agy')
    os.makedirs(folder, exist_ok=True)
    return folder


def agy_settings():
    """The settings agy is started with, for this session only: the whole TUI in the alternate screen, so
    its scrolling, its scrollbar and its mouse stay inside the rows it is given.

    The bar reads the model and the mode from agy's log (see LogReader), not from a status line command:
    agy 1.5.26 runs the first one as it starts and waits 30 s for it whatever it does (natively too), then
    shows `⚠ Statusline Error` in the conversation."""
    return json.dumps({'altScreenMode': 'always'})


# The lines of agy's log the bar reads: the model with its effort, and the permission mode.
MODEL_LINE = re.compile(r'Propagating selected model override to backend: label="([^"]*)"')
MODE_LINE = re.compile(r'SetCycleMode called: ?(\S*)')


class LogReader:
    """Follows agy's log (`--log-file`) as it grows and keeps the state the bar shows."""

    def __init__(self, path):
        self.path = path
        self.offset = 0
        self.held = ''
        self.state = {}

    def feed(self, text):
        """Takes the log's new text; True when the state changed."""
        text = self.held + text
        lines = text.split('\n')
        # A line still being written waits for its end.
        self.held = lines.pop()
        before = json.dumps(self.state, sort_keys=True)
        for line in lines:
            model = MODEL_LINE.search(line)
            if model:
                self.state['model'] = {'display_name': model.group(1)}
            mode = MODE_LINE.search(line)
            if mode:
                self.state['cycle_mode'] = mode.group(1) or 'default'
        return json.dumps(self.state, sort_keys=True) != before

    def poll(self):
        try:
            with open(self.path, 'rb') as file:
                # Written anew (agy started again by 🔄): read from its start.
                if os.fstat(file.fileno()).st_size < self.offset:
                    self.offset, self.held = 0, ''
                file.seek(self.offset)
                data = file.read()
        except OSError:
            return False
        self.offset += len(data)
        return self.feed(data.decode('utf-8', 'replace')) if data else False


# ---- The window, on Windows ---------------------------------------------------------------------------


class WindowsConsole:
    """The console the host runs in: raw keys as VT sequences in, VT sequences out."""
    STD_INPUT, STD_OUTPUT = -10, -11

    def __init__(self):
        import ctypes
        from ctypes import wintypes
        self.ctypes, self.wintypes = ctypes, wintypes
        self.kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
        self.kernel32.GetStdHandle.restype = wintypes.HANDLE
        self.input = self.kernel32.GetStdHandle(self.STD_INPUT)
        self.output = self.kernel32.GetStdHandle(self.STD_OUTPUT)
        self.saved = []
        for handle in (self.input, self.output):
            mode = wintypes.DWORD()
            self.kernel32.GetConsoleMode(handle, ctypes.byref(mode))
            self.saved.append(mode.value)
        self.saved_cp = (self.kernel32.GetConsoleCP(), self.kernel32.GetConsoleOutputCP())

    def raw(self):
        # VT input with the mouse's reports in it, no line editing, no echo, Ctrl+C as a key, and no quick
        # edit (it would take the mouse).
        self.kernel32.SetConsoleMode(self.input, 0x0200 | 0x0080 | 0x0010)
        # VT output, no newline auto return.
        self.kernel32.SetConsoleMode(self.output, 0x0001 | 0x0004 | 0x0008)
        self.kernel32.SetConsoleCP(65001)
        self.kernel32.SetConsoleOutputCP(65001)

    def restore(self):
        self.kernel32.SetConsoleMode(self.input, self.saved[0])
        self.kernel32.SetConsoleMode(self.output, self.saved[1])
        self.kernel32.SetConsoleCP(self.saved_cp[0])
        self.kernel32.SetConsoleOutputCP(self.saved_cp[1])

    def read(self):
        buffer = self.ctypes.create_unicode_buffer(4096)
        count = self.wintypes.DWORD()
        if not self.kernel32.ReadConsoleW(self.input, buffer, 4096, self.ctypes.byref(count), None):
            return ''
        return buffer[:count.value]

    def write(self, text):
        data = text.encode('utf-8')
        while data:
            data = data[os.write(1, data):]

    @staticmethod
    def size():
        size = os.get_terminal_size(1)
        return size.lines, size.columns


# ---- The host -----------------------------------------------------------------------------------------


def clipboard_text():
    """The clipboard's text, read in this process (PowerShell's Get-Clipboard takes about 3 s to start);
    '' when it holds none or another program has it open."""
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.WinDLL('user32', use_last_error=True)
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    user32.GetClipboardData.restype = wintypes.HANDLE
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    # Another program may hold it a moment, as the snipping bar does: tried for half a second.
    for _ in range(10):
        if user32.OpenClipboard(None):
            break
        time.sleep(0.05)
    else:
        return ''
    try:
        handle = user32.GetClipboardData(13)  # CF_UNICODETEXT
        if not handle:
            return ''
        pointer = kernel32.GlobalLock(handle)
        if not pointer:
            return ''
        try:
            return ctypes.wstring_at(pointer)
        finally:
            kernel32.GlobalUnlock(handle)
    finally:
        user32.CloseClipboard()


def debug(kind, text):
    """With SPEEDY_AGY_DEBUG set to a file, each read of both sides goes there, to see what agy got."""
    path = os.environ.get('SPEEDY_AGY_DEBUG')
    if path:
        with open(path, 'a', encoding='utf-8') as file:
            file.write('%.3f %s %r\n' % (time.time(), kind, text))


class Host:
    def __init__(self, argv):
        self.argv = argv
        self.console = WindowsConsole()
        self.lock = threading.Lock()
        self.filter = OutputFilter()
        self.splitter = InputSplitter()
        self.log = LogReader(os.path.join(state_dir(), 'agy-%d.log' % os.getpid()))
        self.placed, self.bars = [], []
        self.flashed = None
        self.note = ''
        self.restart = False
        # The conversation agy names as it ends, so 🔄 opens it again.
        self.conversation = None
        self.done = threading.Event()
        self.rows, self.cols = self.console.size()
        self.pty = None
        self.mirror = Mirror(self.rows - FOOTER_ROWS, self.cols)

    def agy_argv(self):
        exe = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'agy', 'bin', 'agy.exe')
        if not os.path.exists(exe):
            exe = 'agy'
        return [exe, '--settings', agy_settings(), '--log-file', self.log.path] + self.argv

    def spawn(self, argv):
        import winpty
        self.filter = OutputFilter()
        self.mirror = Mirror(self.rows - FOOTER_ROWS, self.cols)
        self.pty = winpty.PtyProcess.spawn(argv, dimensions=(self.rows - FOOTER_ROWS, self.cols), cwd=os.getcwd())

    # -- Drawing

    def region(self):
        return '\x1b[1;%dr' % (self.rows - FOOTER_ROWS)

    def redraw(self):
        """Draws the bar again; called with the lock held."""
        self.placed, self.bars = lay_out(buttons(self.log.state, icon_set()), self.cols)
        debug('bar', ' '.join('%s:%d' % (one.key, one.start) for one in self.placed))
        self.console.write(draw(self.placed, self.bars, self.rows, self.flashed, self.note))

    def refresh(self):
        with self.lock:
            self.redraw()

    def flash(self, key, note=''):
        self.flashed, self.note = key, note
        self.refresh()

        def back():
            time.sleep(1.5 if note else 1.0)
            if self.flashed == key:
                self.flashed, self.note = None, ''
                self.refresh()
        threading.Thread(target=back, daemon=True).start()

    # -- Loops

    def pump_output(self):
        while True:
            try:
                text = self.pty.read(65536)
            except EOFError:
                break
            if not text:
                if not self.pty.isalive():
                    break
                continue
            debug('agy', text)
            named = RESUME_LINE.search(text)
            if named:
                self.conversation = named.group(1)
            out, again = self.filter.feed(text)
            with self.lock:
                self.console.write(out)
                if again:
                    self.console.write(self.region())
                    self.redraw()
            if self.filter.answers:
                self.send(''.join(self.filter.answers))
                self.filter.answers = []
            # After the window has it: the copy is only read when a button is pressed.
            self.mirror.feed(out)
        self.done.set()

    def pump_input(self):
        while not self.done.is_set():
            text = self.console.read()
            if not text:
                continue
            debug('window', text)
            for kind, value in self.splitter.feed(text):
                if kind == 'keys':
                    self.send(value)
                else:
                    self.mouse(*value)

    def watch(self):
        while not self.done.is_set():
            rows, cols = self.console.size()
            if (rows, cols) != (self.rows, self.cols):
                with self.lock:
                    self.rows, self.cols = rows, cols
                    self.console.write('\x1b[r' + self.region())
                    self.pty.setwinsize(rows - FOOTER_ROWS, cols)
                    self.mirror.resize(rows - FOOTER_ROWS, cols)
                    self.redraw()
            if self.log.poll():
                self.refresh()
            time.sleep(0.15)

    # -- Input

    def send(self, text):
        debug('to-agy', text)
        try:
            self.pty.write(text)
        except (EOFError, OSError):
            pass

    def mouse(self, button, x, y, pressed, raw):
        if y > self.rows - FOOTER_ROWS:
            # Only a left press is a click; moves and wheels over the bar go nowhere.
            if pressed and button == 0:
                one = hit(self.placed, x)
                if one is not None:
                    self.press(one)
            return
        if self.filter.wants_mouse():
            self.send(raw)

    def wait_draft(self, wanted, seconds):
        """Waits until agy's prompt holds `wanted`; whether it came to."""
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if self.mirror.draft() == wanted:
                return True
            time.sleep(0.05)
        return self.mirror.draft() == wanted

    def empty_prompt(self, key):
        """Whether agy's prompt is there and empty, so a command can be typed in it; else the bar says why.
        A button never clears the person's text nor sends it: only 🗑 clears it and only ⏎ sends it."""
        draft = self.mirror.draft()
        if draft is None or self.mirror.panel_open():
            self.flash(key, 'speedy: agy tiene un panel abierto; Esc lo cierra')
            return False
        if draft:
            self.flash(key, 'speedy: el prompt tiene texto; 🗑 lo borra')
            return False
        return True

    def command(self, key, text):
        """A slash command, typed in agy's empty prompt and sent once agy shows it there whole; whether it was."""
        if not self.empty_prompt(key):
            return False
        self.type_keys(text)
        if not self.wait_draft(text, 2.0):
            # Not shown as typed (agy busy, a key lost): taken back, never sent.
            debug('command', 'not shown: %r' % self.mirror.draft())
            self.clear_prompt()
            self.flash(key, 'speedy: agy no tomó %s; probá de nuevo' % text)
            return False
        # agy lists the commands that match as the text comes; an Enter before the list is up was lost.
        time.sleep(0.4)
        self.send(ENTER)
        return True

    def clear_prompt(self):
        """Empties agy's prompt whatever its lines and its cursor: each round empties a line (Ctrl+K and
        Ctrl+U) and joins it with the one before (Backspace) and the one after (Delete)."""
        for _ in range(200):
            if self.mirror.draft() in ('', None):
                return
            self.type_keys(CLEAR_ROUND)
            self.wait_draft('', 0.1)

    def type_keys(self, keys):
        """Keys one by one, as typed: agy drops the rest of a burst that opens its list of commands."""
        for one in KEY.findall(keys):
            self.send(one)
            time.sleep(0.02)

    def press(self, one):
        """A button's work, away from the thread reading the keys, so they keep coming while it waits on agy."""
        if one.color == DIM:
            self.flash(one.key, 'speedy: %s todavía no está en agy' % one.tip.replace(' (falta)', ''))
            return
        self.flash(one.key)
        threading.Thread(target=self.act, args=(one.key,), daemon=True).start()

    def act(self, key):
        commands = {'copy': '/copy', 'model': '/model', 'effort': '/effort', 'sessions': '/resume',
                    'compact': '/compact', 'new': '/new', 'settings': '/config'}
        keys = {'image': PASTE, 'mode': SHIFT_TAB, 'mic': F5, 'send': ENTER}
        if key in commands:
            self.command(key, commands[key])
        elif key in keys:
            self.send(keys[key])
        elif key == 'paste':
            text = clipboard_text()
            if text:
                self.send('\x1b[200~' + text.replace('\r\n', '\n') + '\x1b[201~')
        elif key == 'clear':
            self.clear_prompt()
        elif key in ('reload', 'exit'):
            # /exit ends agy; 🔄 then starts it again on the same conversation.
            self.restart = key == 'reload'
            if not self.command(key, '/exit'):
                self.restart = False

    # -- Run

    def run(self):
        self.console.raw()
        try:
            argv = self.agy_argv()
            while True:
                self.done.clear()
                self.restart = False
                with self.lock:
                    # The host's mouse, so a click on the bar comes even while agy asks for none.
                    self.console.write('\x1b[?1000h\x1b[?1006h' + self.region())
                    self.redraw()
                self.spawn(argv)
                threading.Thread(target=self.pump_output, daemon=True).start()
                threading.Thread(target=self.watch, daemon=True).start()
                if not getattr(self, 'reading', False):
                    self.reading = True
                    threading.Thread(target=self.pump_input, daemon=True).start()
                self.done.wait()
                if not self.restart:
                    break
                # 🔄 starts agy again on the conversation it named as it ended.
                argv = self.agy_argv() + (['--conversation', self.conversation] if self.conversation else [])
        finally:
            self.console.write('\x1b[r\x1b[?1000l\x1b[?1002l\x1b[?1003l\x1b[?1006l\x1b[?1049l\x1b[0m\x1b[?25h'
                               '\x1b[%d;1H\x1b[2K' % self.rows)
            self.console.restore()
            try:
                os.remove(self.log.path)
            except OSError:
                pass
        return 0


def main():
    # A thread's failure goes to the debug file: on the window it would be drawn over agy's screen.
    threading.excepthook = lambda found: debug('thread', ''.join(
        __import__('traceback').format_exception(found.exc_type, found.exc_value, found.exc_traceback)))
    if sys.platform != 'win32':
        sys.stderr.write('speedy-code para agy corre por ahora solo en Windows\n')
        return 2
    return Host(sys.argv[1:]).run()


if __name__ == '__main__':
    sys.exit(main())
