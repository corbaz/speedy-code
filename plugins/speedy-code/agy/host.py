"""speedy-code for the Antigravity CLI (agy).

agy lets no plugin draw in its screen, so this host runs agy in a pseudo console one row shorter than the
window and draws speedy's bar of buttons on the last row. agy's output reaches the window as agy wrote it:
only a few of its terminal requests are changed on the way (see OutputFilter). A click on the last row is a
button's; every other key and click goes to agy.

The buttons do what Claude Code's speedy bar does, with its scripts (speedy.py): 📸 captures into the prompt,
the ▾ menus paste a text or an image copied before, 🔊 reads each answer as it ends (agy's transcript tells
the host) and plays it in the player popup (view_file.ps1), ⏵ reads it again, 📎 keeps the narrations and
reads what was copied, 🗣 picks the narrator's language and voice, 🖋 corrects the prompt with Groq, 🎙 dictates
into the prompt with speedy's speech model on this machine (▾ picks the microphone), Redes opens a profile,
🧹 closes every popup. The explorer (explorer.py), Claude Code's, is a panel at the right of agy, open from
the start (agy is narrowed to the rest); the folder after × closes it and opens it again; what does not fit the bar goes to ⋯. Over the bar, as wide as the window, the
host draws speedy's status line from the JSON agy hands status.py; under it, what a button does, long enough
to read (⚙ shows or hides each). ⚙ is speedy's own settings; 🔧 opens agy's /config. The images attached to
the prompt are told by name, and a click on agy's `media attached` line lists them, each shown in the viewer.
The menus open over agy's last rows; agy's commands go typed into an empty prompt.

    python host.py [agy arguments...]

setup/agy_command.py puts a launcher named `agy` first on the PATH that runs this host, so `agy` opens agy
with the bar as `claude` opens Claude Code with speedy's footer. The host runs agy itself by its own path
(real_agy), and hands agy's subcommands, its prints, its help and a pipe straight to agy (screen_wanted);
SPEEDY_AGY_PLAIN=1 runs agy alone.
"""
import base64
import contextlib
import datetime
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import unicodedata

import speedy

# How long a notice stays on its row at least, and per character, so it is read whole.
NOTICE_SECONDS = 6
NOTICE_PER_CHAR = 0.08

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
HOST_MOUSE = {'1000', '1003', '1006'}
MOUSE_MODES = {'9', '1000', '1001', '1002', '1003', '1005', '1006', '1015', '1016'}
# The window telling when it gets the focus and when it loses it: the host keeps it on too, for its popups.
FOCUS_MODE = '1004'
FOCUS = re.compile(r'\x1b\[([IO])')
ALT_SCREENS = {'47', '1047', '1049'}
# Modes agy asks the terminal about (DECRQM) as it starts, answered by the host as Windows Terminal answers
# them: synchronized output can be set and reset (2), grapheme clusters are always on (3). Passed on, the
# answers came back one read apart, and agy, done waiting after the first, took the second for typed keys.
ANSWERED_MODES = {'2026': 2, '2027': 3}
# What agy writes as it takes its keys raw (its screen, its paste mode): answers go to agy only after it.
RAW_SIGNS = re.compile(r'\x1b\[\?(?:1049|2004)h')
# Seconds the answers wait for that at most.
READY_WAIT = 1.0
MODE_QUERY = re.compile(r'\x1b\[\?(\d+)\$p')


class OutputFilter:
    """Passes agy's output on, holding back a sequence cut at the end of a read, and changes what would
    reach the bar's row or take its mouse: a scroll region is kept above the bar, win32 input mode is not
    asked of the window (its keys would come as records the bar cannot read), and agy's mouse modes are
    noted instead of turning the host's off."""

    def __init__(self):
        self.held = ''
        self.mouse = set()
        # Whether agy asked to be told of the focus.
        self.focus = False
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
                if mode == FOCUS_MODE:
                    self.focus = seq[-1] == 'h'
                    if not self.focus:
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


# agy's deletes (CSI n P) and inserts (CSI n @) of characters: they move the rest of the window's row.
SHIFTS = re.compile(r'\x1b\[(\d*)([P@])')


def fenced(text, edge):
    """agy's output with its deletes and inserts of characters kept inside its columns, for a window whose
    rows go on past them with the explorer's panel, from column `edge`. A delete moves the rest of the
    window's row left: the panel's first cells came into agy's columns, where agy takes them for empty and
    never draws over them. So as many cells open at `edge` before a delete, and they are the ones it pulls
    in; and after an insert, the cells it pushed past `edge` are deleted there. The panel's last cells go
    with either: it is drawn again after the read."""
    def kept(found):
        count, deletes = found.group(1) or '1', found.group(2) == 'P'
        there = '\x1b7\x1b[%dG\x1b[%s%s\x1b8' % (edge, count, '@' if deletes else 'P')
        return there + found.group() if deletes else found.group() + there
    return SHIFTS.sub(kept, text)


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
# What agy's questions that wait on the person show (a tool's permission, the folder's trust): a button never
# closes one with Esc, which would answer it.
ASKING = re.compile(r'Yes, (approve|proceed|elevate|allow|I trust)|No, deny|Run this command\?|Do you trust')
RULE = '─'
# agy's line of the images attached to the prompt.
ATTACHED = re.compile(r'(\d+) media attached')


def mirror_parts():
    """pyte's screen and its parser, taught the tab backwards (CSI Z) agy's renderer steps with as it edits
    a prompt. Left unknown, the words written after it went too far right in the copy and wrapped a row
    down, over the rule under the prompt: no box was found any more, and the explorer was drawn over it."""
    import pyte

    class Screen(pyte.Screen):
        def cursor_back_tab(self, count=None):
            for _ in range(count or 1):
                self.cursor.x = max((stop for stop in self.tabstops if stop < self.cursor.x), default=0)

    class Stream(pyte.Stream):
        csi = dict(pyte.Stream.csi, Z='cursor_back_tab')

    return Screen, Stream


class Mirror:
    """A copy of agy's screen, kept by pyte from what agy writes, to read what its prompt holds: a button
    types a command only in an empty prompt, so nobody's text is ever sent by one."""

    def __init__(self, rows, cols):
        screen, stream = mirror_parts()
        self.lock = threading.Lock()
        self.screen = screen(cols, rows)
        self.stream = stream(self.screen)

    def feed(self, text):
        with self.lock:
            try:
                self.stream.feed(UNKNOWN_TO_PYTE.sub('', text))
            except Exception as error:  # noqa: BLE001 - a sequence pyte cannot follow must not stop the copy
                # A new parser on the same screen: agy draws its rows again often, and the copy follows them.
                debug('mirror', repr(error))
                self.stream = type(self.stream)(self.screen)

    def resize(self, rows, cols):
        with self.lock:
            self.screen.resize(rows, cols)

    def panel_open(self):
        """Whether a list or panel of agy's is open (its keys hint, `↑/↓ Navigate`, is shown): a list of
        conversations keeps the prompt above it, and what a button typed would go to the list's search."""
        with self.lock:
            return any(PANEL_MARK in ''.join(cell.data for cell in self.screen.buffer[y].values())
                       for y in range(self.screen.lines))

    def asking(self):
        """Whether agy shows a question that waits on the person (ASKING)."""
        with self.lock:
            return any(ASKING.search(''.join(cell.data for cell in self.screen.buffer[y].values()))
                       for y in range(self.screen.lines))

    def draft(self):
        """What the prompt holds: '' when empty (its gray hint is no text; typed text has other colors,
        a command blue), None when no prompt is shown (a panel or a list of agy's is open)."""
        with self.lock:
            buffer, cols = self.screen.buffer, self.screen.columns
            span = self.prompt_span()
            if span is None:
                return None
            top, end = span
            lines = []
            for y in range(top, end):
                line = buffer[y]
                lines.append(''.join(' ' if line[x].fg == HINT_COLOR else line[x].data
                                     for x in range(len(PROMPT_MARK), cols)).rstrip())
            return unwrap(lines, cols - len(PROMPT_MARK)).strip()

    def prompt_span(self):
        """The rows of agy's prompt, 0-based: its first ('> ') and the rule that closes it; None when no prompt is
        shown. Called with the lock held."""
        buffer, cols = self.screen.buffer, self.screen.columns
        rows = [''.join(buffer[y][x].data for x in range(cols)) for y in range(self.screen.lines)]
        # The lowest '> ' row between two rules: the list of commands agy opens under the prompt
        # also starts with '> ' under a rule, but no rule closes it.
        for top in range(len(rows) - 1, 0, -1):
            if not (rows[top].startswith(PROMPT_MARK) and rows[top - 1].startswith(RULE * 3)):
                continue
            end = next((y for y in range(top + 1, len(rows)) if rows[y].startswith(RULE * 3)), None)
            if end is not None:
                return top, end
        return None

    def prompt_box(self):
        """Where agy's prompt box is, for the explorer to end over it: (the row of its top rule, 1-based; the rows
        from there down that are rules; their color as 'rrggbb'), or None when no prompt is shown."""
        with self.lock:
            span = self.prompt_span()
            if span is None:
                return None
            buffer, cols = self.screen.buffer, self.screen.columns
            first = span[0] - 1
            rules = [y + 1 for y in range(first, self.screen.lines)
                     if ''.join(buffer[y][x].data for x in range(min(3, cols))) == RULE * 3]
            color = buffer[first][0].fg
            return first + 1, rules, color if re.fullmatch(r'[0-9a-fA-F]{6}', str(color)) else None

    def attached(self):
        """agy's line of the images attached to the prompt (`🖼 2 media attached`): their count and where the
        line's words are, (count, row, first column, last column), 1-based; None when there is none."""
        with self.lock:
            buffer, cols = self.screen.buffer, self.screen.columns
            for y in range(self.screen.lines):
                row = ''.join(buffer[y][x].data or '' for x in range(cols))
                found = ATTACHED.search(row)
                if found:
                    return int(found.group(1)), y + 1, found.start() + 1, found.end()
        return None

    def cursor_at(self):
        """The text that puts the window's cursor where agy's is."""
        with self.lock:
            cursor = self.screen.cursor
            return '\x1b[%d;%dH%s' % (cursor.y + 1, cursor.x + 1, '' if cursor.hidden else '\x1b[?25h')

    def paint(self, first, last):
        """The text that draws agy's rows `first` to `last` (1-based) again as agy left them, with their
        colors: what a menu of the host's covered comes back when it closes."""
        out = ['\x1b7']
        with self.lock:
            buffer, cols = self.screen.buffer, self.screen.columns
            for y in range(max(0, first - 1), min(last, self.screen.lines)):
                out.append('\x1b[%d;1H\x1b[0m' % (y + 1))
                line, style = buffer[y], None
                for x in range(cols):
                    sign = line[x]
                    # A wide sign's second cell: the sign before took it.
                    if not sign.data:
                        continue
                    now = cell_style(sign)
                    if now != style:
                        out.append('\x1b[0m' + now)
                        style = now
                    out.append(sign.data)
        out.append('\x1b[0m\x1b8')
        return ''.join(out)


def unwrap(lines, width):
    """The prompt's text from its rows: agy wraps a long line at the last space that fits, so a row the next
    one's first word would not have fitted on was wrapped there (a space), and a row the word fitted on ended
    with the person's line break. A row as wide as `width` was cut inside a word."""
    text = lines[0] if lines else ''
    for before, line in zip(lines, lines[1:]):
        word = line.split(' ', 1)[0]
        if before and len(before) >= width:
            text += line
        elif before and line and len(before) + 1 + len(word) > width:
            text += ' ' + line
        else:
            text += '\n' + line
    return text


def color_code(color, background):
    """A pyte color as its SGR parameters: a name of the 16, or six hex digits."""
    import pyte.graphics as graphics
    if color == 'default':
        return ''
    if re.fullmatch(r'[0-9a-fA-F]{6}', color):
        return '%d;2;%d;%d;%d' % ((48 if background else 38,) + tuple(int(color[i:i + 2], 16) for i in (0, 2, 4)))
    for table in ((graphics.BG_ANSI, graphics.BG_AIXTERM) if background else (graphics.FG_ANSI, graphics.FG_AIXTERM)):
        for code, name in table.items():
            if name == color:
                return str(code)
    return ''


def cell_style(sign):
    parts = [code for flag, code in ((sign.bold, '1'), (sign.italics, '3'), (sign.underscore, '4'),
                                     (sign.reverse, '7'), (sign.strikethrough, '9')) if flag]
    parts += [code for code in (color_code(sign.fg, False), color_code(sign.bg, True)) if code]
    return '\x1b[%sm' % ';'.join(parts) if parts else ''


# ---- What the person types ----------------------------------------------------------------------------

MOUSE = re.compile(r'\x1b\[<(\d+);(\d+);(\d+)([Mm])')
# What agy prints as it ends: `agy --conversation=<id>` to resume it.
CONVERSATION_ID = re.compile(r'[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}')
RESUME_LINE = re.compile(r'--conversation=([0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12})')


def resume_id(before, text):
    """The conversation agy names as it ends, in `text` with the end of the read before it (`before`) in
    front, as the line may come cut between two reads; None when no whole id is there."""
    found = RESUME_LINE.findall(before + text)
    return found[-1] if found else None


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
GREEN = '#51cf66'
MODEL_COLOR = '#8ab4f8'
EFFORT_COLORS = {'low': '#51cf66', 'medium': '#ffd43b', 'high': '#ff922b', 'xhigh': '#ff6b6b', 'max': '#ff6b6b'}
# The permission modes, as Claude Code's speedy lists them (register.tsx: MODES): agy's name for it, the name,
# the name short for the bar, the color, and what the mode lets agy do without asking. YOLO is not in agy's
# shift+tab: it is YOLO_FLAG, which agy takes only as it starts, so picking it (or leaving it) opens agy again.
MODES = [
    ('default', 'Manual', 'Manual', '#e9ecef',
     'Pregunta antes de editar un archivo o de correr un comando: vos aprobás cada acción.'),
    ('accept-edits', 'Aceptar ediciones', 'Ediciones', '#b197fc',
     'Edita los archivos sin preguntar; los comandos y lo demás siguen pidiendo permiso.'),
    ('plan', 'Plan', 'Plan', '#38d9a9', 'Solo lee e investiga, y propone un plan: no cambia nada hasta que lo aprobás.'),
    ('yolo', 'YOLO', 'YOLO', '#ff6b6b', 'No pregunta nada: edita y ejecuta todo. Solo para carpetas de confianza.'),
    ('auto', 'Auto', 'Auto', '#ffd43b', 'No te pregunta lo seguro: edita y corre comandos, y pregunta antes de lo irreversible.'),
]
MODE_COLOR = '#ffa94d'
YOLO_FLAG = '--dangerously-skip-permissions'
# How long a shift+tab waits for agy's log to name the mode it went to.
MODE_WAIT = 1.5


def mode_args(argv):
    """agy's arguments without YOLO_FLAG and --mode, which the host gives agy itself; and what they asked for:
    (the rest, YOLO on, the mode)."""
    rest, yolo, mode = [], False, ''
    taken = False
    for index, one in enumerate(argv):
        if taken:
            taken = False
        elif one == YOLO_FLAG:
            yolo = True
        elif one == '--mode' and index + 1 < len(argv):
            mode, taken = argv[index + 1], True
        elif one.startswith('--mode='):
            mode = one[len('--mode='):]
        else:
            rest.append(one)
    return rest, yolo, mode


def launch_mode(argv):
    """mode_args as agy is first started: YOLO unless the person asked for a mode (`agy --mode plan`)."""
    rest, yolo, mode = mode_args(argv)
    return rest, yolo or not mode, mode


def mode_of(key):
    return next((one for one in MODES if one[0] == key), None)


# Foco, as Claude Code's /focus (register.tsx: FOCUS_STATES), on agy's verbosity: low shows only the answers (Foco
# on), high every tool call, command and thought (Foco off), medium, agy's own default, groups them in between.
# agy keeps it in its settings and reads them as it starts: the host sets it through agy's own /config.
AGY_SETTINGS = os.path.join(os.path.expanduser('~'), '.gemini', 'antigravity-cli', 'settings.json')
FOCUS_STATES = [
    ('off', 'Foco desactivado', 'Ves todo mientras trabaja: cada herramienta, comando y razonamiento (verbosity high).'),
    ('on', 'Foco activado', 'Solo ves las respuestas: los pasos se resumen en una línea de tokens (verbosity low).'),
]
FOCUS_TARGET = {'on': 'low', 'off': 'high'}
FOCUS_COLOR = '#74c0fc'
FOCUS_COLORS = {'on': '#51cf66', 'off': '#ff6b6b', 'medium': '#ffd43b'}
VERBOSITIES = ('high', 'medium', 'low')
UP = '\x1b[A'
# How long each step of agy's /config is waited for.
FOCUS_WAIT = 3.0


def verbosity_of(text):
    """agy's verbosity as its settings file holds it: medium, agy's default, when it holds none (agy writes only
    what differs from its defaults) or cannot be read."""
    try:
        said = json.loads(text).get('verbosity')
    except (ValueError, AttributeError):
        return 'medium'
    return said if said in VERBOSITIES else 'medium'


def focus_of(verbosity):
    return 'on' if verbosity == 'low' else 'off' if verbosity == 'high' else 'medium'


def focus_word(focus):
    return 'medio' if focus == 'medium' else focus
# Keys agy takes as the person's: a round that empties a line of the prompt (Ctrl+K, Ctrl+U, Backspace,
# Delete), Enter, Shift+Tab, its paste.
CLEAR_ROUND = '\x0b\x15\x7f\x1b[3~'
# Rounds in a row that leave the prompt as it was before 🗑 gives up.
CLEAR_TRIES = 5
# One key of a string: an escape sequence (CSI, SS3 as arrows in application mode send, Alt with a key) or a
# single sign.
KEY = re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]|\x1bO[@-~]|\x1b[^\x1b\[O]|.', re.S)
ENTER = '\r'
ESC = '\x1b'
# Esc presses a button gives agy's open panels (one closes a list, another the panel under it), and how long
# each waits for agy to take its panel away.
PANEL_ESCAPES = 4
PANEL_WAIT = 0.8
# The window's answers to agy's questions (where the cursor is, what the terminal is, a mode's state, its
# keyboard's flags): never a key of the person's.
REPORT = re.compile(r'\x1b\[[?>=]?[\d;]*(R|c|n|\$y|u|t)')
# The same answers inside what the window sent, with its color and string answers (OSC, DCS), whole.
REPORTS = re.compile(r'\x1b\[[?>=]?[\d;]*(?:R|c|n|\$y|u|t)|\x1b[\]P][^\x07\x1b]*(?:\x07|\x1b\\)')


def in_asked_order(text):
    """Answers kept for agy, as a terminal gives them: in the order agy asks (the device's attributes, the modes,
    the background's color, the rest). The window's color answer can come before the host's mode answers; so
    sent, agy's start no longer waits for it and types it in the prompt (`]11;rgb:0c0c/...`)."""
    def rank(answer):
        return 0 if answer.endswith('c') else 1 if answer.endswith('$y') else 2 if answer.startswith('\x1b]11;') else 3
    answers = REPORTS.findall(text)
    rest = REPORTS.sub('', text)
    return ''.join(sorted(answers, key=rank)) + rest


SHIFT_TAB = '\x1b[Z'
PASTE = '\x16'
# The signs a paste must not carry: control characters but the newline and the tab (an ESC could end the
# paste and type the rest as keys, Enter included), and C1 controls.
UNPASTABLE = re.compile('[\x00-\x08\x0b-\x1f\x7f-\x9f]')


def bracketed(text):
    """`text` as a bracketed paste agy takes as text: every line end a newline, no control signs."""
    return '\x1b[200~' + UNPASTABLE.sub('', text.replace('\r\n', '\n').replace('\r', '\n')) + '\x1b[201~'


def hex_color(color, background=False):
    red, green, blue = (int(color[index:index + 2], 16) for index in (1, 3, 5))
    return '\x1b[%d;2;%d;%d;%dm' % (48 if background else 38, red, green, blue)


# How long a click on the branch opens nothing after one that opened its page, in seconds (register.tsx: FOLDER_PAUSE_MS).
REPO_PAUSE = 3


class Button:
    def __init__(self, key, label, color, tip, bold=False, parts=None):
        self.key, self.label, self.color, self.tip, self.bold = key, label, color, tip, bold
        # The label in pieces of their own colors (Foco light blue, on green, off red): their whole is `label`.
        self.parts = parts
        self.start = 0

    @property
    def width(self):
        return cells(self.label)


# The font Claude Desktop's terminal needs for the Nerd Fonts icons, and where Desktop sets it (register.tsx,
# DESKTOP_FONT_LINES): Desktop keeps it in its own storage, so ⚙ → agy says it.
DESKTOP_FONT = 'JetBrainsMono NF'
# What goes before the font's name on its line: the name and ' Copiar ' after it put it on the clipboard.
DESKTOP_FONT_WHERE = '  Configuración → Apariencia → Code font family: '
DESKTOP_FONT_LINES = [
    '  Para ver los iconos Nerd Fonts en la terminal de Claude Desktop, en Desktop:',
    DESKTOP_FONT_WHERE + DESKTOP_FONT,
    '  El tamaño de letra se cambia ahí, en Code font size: los tamaños de speedy no llegan a Desktop.',
]


# Each emoji the bar writes, with the Nerd Fonts glyph Claude Code's bar draws for it (register.tsx, NERD_ICONS).
NERD_ICONS = {
    '📋': '', '📥': '', '🖼': '', '🗑': '', '📸': '', '🗜': '',
    '🔊': '', '🔇': '', '📎': '', '🎙': '', '🖋': '', '⏳': '',
    '🔄': '', '⚙': '', '×': '', '⏎': '', '☰': '', '⏵': '', '⏸': '',
    '▶': '', '⧗': '', '✦': '',
}
# The microphone loading and open: the same glyph, its color says which (register.tsx).
NERD_ICONS.update({'🔵': '', '🔴': ''})
# The voice, 🧹 and the branch (register.tsx: NERD_ICONS, the branch's sign).
NERD_ICONS.update({'🗣': '\uf075', '🧹': '\uede4', '⎇': '\uf126', '🔧': '\uf0ad'})
# The folder's commits, in the audios' history (register.tsx: NERD_ICONS).
NERD_ICONS.update({'≡': '\uf03a'})
# The microphone off, loading its model, listening (register.tsx: MIC_GLYPHS, MIC_COLORS).
MIC_GLYPHS = {'off': '🎙️', 'loading': '🔵', 'on': '🔴'}
MIC_COLORS = {'off': '#adb5bd', 'loading': '#748ffc', 'on': '#ff6b6b'}
MICS_COLOR = '#ff8787'
# Redes, 🧹, the folder and its branch (register.tsx: SOCIALS_COLOR, CLOSE_ALL_COLOR, FOLDER_COLOR, BRANCH_COLOR).
SOCIALS_COLOR = '#f783ac'
CLOSE_ALL_COLOR = '#ffa94d'
FOLDER_COLOR = '#5fd7ff'
BRANCH_COLOR = '#d787ff'
NERD_SIGN = re.compile('(%s)[︎️]?' % '|'.join(NERD_ICONS))
# A glyph spills over the cell after it: a no-break space, so the terminal paints it in the glyph's color.
GLYPH_GAP = ' '
# With glyphs, as Claude Code's bar colors them (register.tsx, NERD_COLORS): an emoji has its own colors.
NERD_COLORS = {'copy': '#74c0fc', 'paste': '#63e6be', 'texts': '#63e6be', 'image': '#b197fc', 'images': '#b197fc',
               'shot': '#ffa8a8', 'clear': '#ff8787', 'reload': '#4dabf7', 'settings': '#ced4da'}


def icon_set():
    """'nerd' or 'emoji', as chosen for Claude Code's bar; emoji when nothing was chosen."""
    return 'nerd' if speedy.claude_settings().get('icons') == 'nerd' else 'emoji'


def nerd_text(text):
    """`text` with each emoji as its glyph and a cell after it to spill over; × is thin and takes none."""
    return NERD_SIGN.sub(lambda found: NERD_ICONS[found.group(1)] + ('' if found.group(1) == '×' else GLYPH_GAP), text)


def buttons(state, icons='emoji', live=None):
    """The bar's groups, in order, from agy's state as its log gives it and what the host does (`live`): each a
    list of buttons, `|` standing for the dim bar that sets a group off; drawn with `icons`, as Claude Code's bar is."""
    groups = plain_buttons(state, live)
    if icons == 'nerd':
        for group in groups:
            for one in group:
                if one != '|':
                    one.label = nerd_text(one.label).replace('▾ ', ' ')
                    one.color = NERD_COLORS.get(one.key, one.color)
    return groups


def plain_buttons(state, live=None):
    """The bar's groups with their emojis. `live` is what the host does now: whether the narrator is on
    (narrator), what the voice does (speech: idle, thinking, playing, paused), whether there is something to
    read again (playable), and whether a capture is waited for (shooting) or the prompt corrected (polishing)."""
    live = live or {}
    model = state.get('model') or {}
    name = model.get('display_name') or model.get('id') or 'modelo'
    effort = (model.get('effort') or '').lower()
    # agy names the model with its effort (`Gemini 4 Neon (Medium)`), and at times gives the effort only
    # there: the effort has its own button.
    named = re.match(r'(.*?)\s*\(([^()]+)\)$', name)
    suffix = named.group(2).lower() if named else ''
    if suffix in EFFORT_COLORS and effort in ('', suffix):
        name, effort = named.group(1), suffix
    known = mode_of((state.get('cycle_mode') or '').lower())
    shooting, polishing = live.get('shooting'), live.get('polishing')
    listen = live.get('listen', 'off')
    lang, voice = live.get('voice') or ('es', '')
    lang_color = dict((code, color) for code, _, color in speedy.VOICE_LANGUAGES).get(lang, GRAY)
    voice_name = speedy.voice_of(voice, 'Female')['name'] if speedy.voice_of(voice, 'Female') else ''
    # The model's ▾ only when there is no effort beside it to carry one, as in Claude Code's bar.
    model_group = ['|', Button('model', (' %s ' if effort else ' %s ▾ ') % name, MODEL_COLOR, 'modelo', True)]
    if effort:
        model_group.append(Button('effort', '· %s ▾ ' % effort, EFFORT_COLORS.get(effort, GRAY), 'esfuerzo', True))
    enabled = live.get('narrator', True)
    speech = live.get('speech', 'idle')
    # Text glyphs, as Claude Code's bar draws them: play and pause take the same room.
    sign, color = PLAY_SIGNS[speech]
    groups = []
    if live.get('socials'):
        groups.append([Button('socials', ' Redes ▾ ', SOCIALS_COLOR, 'redes sociales', True), '|'])
    groups += [
        [Button('shot', ' ⏳ ' if shooting else ' 📸 ', GRAY, 'capturando' if shooting else 'captura de pantalla')],
        [Button('copy', ' 📋 ', GRAY, 'copiar la última respuesta')],
        [Button('paste', ' 📥', GRAY, 'pegar del portapapeles'), Button('texts', '▾ ', GRAY, 'historial de textos')],
        [Button('image', ' 🖼️', GRAY, 'pegar imagen'), Button('images', '▾ ', GRAY, 'historial de imágenes')],
        [Button('clear', ' 🗑️ ', GRAY, 'borrar el prompt')],
        model_group,
        [Button('voice', (' 🗣  %s · %s ▾ ' % (voice_name, lang.upper())) if voice_name else ' 🗣  %s ▾ ' % lang.upper(),
                lang_color, 'voz del narrador', True)],
        [Button('mode', ' %s ▾ ' % (known[2] if known else 'modo'), known[3] if known else GRAY, 'modo de permisos', True)]
        + ([focus_button(live['focus'])] if live.get('focus') else []),
        ['|', Button('switch', ' 🔊 ' if enabled else ' 🔇 ', '#51cf66' if enabled else '#868e96',
                     'apagar el narrador' if enabled else 'encender el narrador'),
         Button('play', ' %s ' % sign, color if live.get('playable') or speech != 'idle' else UNPLAYABLE,
                'pausar' if speech == 'playing' else 'repetir audio'),
         Button('clip', ' 📎 ', '#ffd43b', 'historial de audios')],
        [Button('mic', ' %s ' % MIC_GLYPHS[listen], MIC_COLORS[listen], 'dictar' if listen == 'off' else 'dejar de dictar'),
         Button('mics', '▾ ', MIC_COLORS['off'], 'micrófono')],
        ['|', Button('polish', ' ⏳ ' if polishing else ' 🖋️ ', '#da77f2',
                     'corrigiendo…' if polishing else 'corregir prompt')],
        [Button('send', ' ⏎ ', GREEN, 'enviar prompt'), Button('sessions', ' ☰ ', '#63e6be', 'historial de chats')],
        [Button('compact', ' 🗜️ ', '#ff6b6b', 'compactar chat')],
        [Button('new', ' + ', GREEN, 'nuevo chat')],
        ['|', Button('reload', ' 🔄 ', GRAY, 'reiniciar agy')],
        [Button('settings', ' ⚙️ ', GRAY, 'configuración de speedy'),
         Button('agyconfig', ' 🔧 ', GRAY, 'configuración de agy')],
        [Button('closeall', ' 🧹 ', CLOSE_ALL_COLOR, 'cerrar ventanas')],
        [Button('exit', ' × ', '#ff6b6b', 'salir', True)],
    ]
    place = live.get('place') or ''
    if place:
        branch = live.get('branch') or ''
        group = ['|', Button('place', ' %s%s' % (place, '' if branch else ' '), FOLDER_COLOR,
                             'cerrar el explorador' if live.get('exploring') else 'abrir el explorador', True)]
        if branch:
            group.append(Button('branch', ' ⎇ %s ' % branch, BRANCH_COLOR, 'abrir el repo'))
        groups.append(group)
    return groups


def focus_button(focus):
    """Foco right of the mode, as in Claude Code's bar: Foco light blue, the state in its color."""
    word = focus_word(focus)
    return Button('focus', ' Foco: %s ▾ ' % word, FOCUS_COLOR, 'modo foco', True,
                  [(' Foco: ', FOCUS_COLOR), (word, FOCUS_COLORS.get(focus, GRAY)), (' ▾ ', FOCUS_COLOR)])


# ⏵ by what the voice does, as Claude Code's bar shows it; gray before there is anything to read again.
PLAY_SIGNS = {'idle': ('⏵', '#51cf66'), 'thinking': ('⧗', '#748ffc'), 'playing': ('⏸︎', '#ffd43b'),
              'paused': ('⏵', '#51cf66')}
UNPLAYABLE = '#495057'


# Moved to the ⋯ menu when the window is narrow, first to last, as Claude Code's bar sheds them to its ⋯
# panel (register.tsx: footerGroups' ranks): each group named by its first button.
DROP_ORDER = ['voice', 'compact', 'shot', 'clear', 'image', 'copy', 'polish', 'socials', 'reload', 'switch',
              'mic', 'place', 'mode', 'settings']
MORE = ' ⋯ '


def group_key(group):
    """The key of a group's first button, the name it is dropped by."""
    return next(one.key for one in group if one != '|')


def lay_out(groups, width):
    """The buttons that fit in `width` cells, centered as Claude Code's bar is, each with its first column
    (1-based) set; and the columns of the bars between groups. The groups that do not fit go to ⋯, set
    before 🧹: its button carries them (`dropped`)."""
    groups = list(groups)
    alive = list(range(len(groups)))

    def size(indexes):
        return sum(1 if one == '|' else one.width for index in indexes for one in groups[index])

    more = Button('more', MORE, GRAY, 'más botones', True)
    for name in DROP_ORDER:
        if size(alive) + (more.width if len(alive) < len(groups) else 0) <= width - 1:
            break
        alive = [index for index in alive if group_key(groups[index]) != name]
    more.dropped = [one for index in range(len(groups)) if index not in alive for one in groups[index] if one != '|']
    shown = [groups[index] for index in alive]
    if more.dropped:
        at = next((place for place, group in enumerate(shown) if group_key(group) in ('closeall', 'exit')), len(shown))
        shown.insert(at, [more])
    column = 1 + max(0, (width - sum(1 if one == '|' else one.width for group in shown for one in group)) // 2)
    placed, bars = [], []
    for group in shown:
        for one in group:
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
            bold = '\x1b[1m' if one.bold or one.key == flashed else ''
            if one.parts and one.key != flashed:
                out.append('\x1b[%dG%s%s\x1b[0m' % (one.start, bold, ''.join(hex_color(tint) + text for text, tint in one.parts)))
                continue
            out.append('\x1b[%dG%s%s%s\x1b[0m' % (one.start, bold, hex_color(color), one.label))
    out.append('\x1b8')
    return ''.join(out)


def notice_line(note, row, cols):
    """The text that draws a notice on `row`, centered in yellow; the row empty with none."""
    shown = text_line(note, max(10, cols - 2)) if note else ''
    column = 1 + max(0, (cols - cells(shown)) // 2)
    return '\x1b7\x1b[%d;1H\x1b[0m\x1b[2K\x1b[%dG%s%s\x1b[0m\x1b8' % (row, column, hex_color('#ffd43b'), shown)


# A button's name over it while the pointer is on it, as Claude Code's bar shows them: dark on yellow, every
# word with a capital but the small ones after the first.
LABEL_TEXT, LABEL_FILL = '#1a1a1a', '#ffd43b'
LABEL_NAMES = {'agy', 'speedy'}
LABEL_SMALL = {'de', 'del', 'el', 'la', 'las', 'los', 'lo', 'y', 'o', 'en', 'con', 'a', 'al', 'por', 'para'}


def label_case(text):
    """`historial de textos` as `Historial de Textos`."""
    words = re.split(r'(\w+)', text)
    first = True
    for index in range(1, len(words), 2):
        word = words[index]
        small = not first and word.lower() in LABEL_SMALL
        first = False
        # Names written in small letters stay so (agy).
        words[index] = word.lower() if small or word in LABEL_NAMES else word[:1].upper() + word[1:]
    return ''.join(words)


def label_line(one, row, cols):
    """The text that draws button `one`'s name on `row`, centered over it and kept inside the window."""
    text = ' %s ' % label_case(one.tip)
    column = one.start + one.width // 2 - cells(text) // 2
    column = max(1, min(column, cols - cells(text) + 1))
    return '\x1b7\x1b[%d;%dH\x1b[0m%s%s\x1b[1m%s\x1b[0m\x1b8' % (row, column, hex_color(LABEL_FILL, True),
                                                            hex_color(LABEL_TEXT), text)


def goodbye(command):
    """What the window says as the host ends: the command back to the conversation ('' with none)."""
    if not command:
        return ''
    return '%sPara volver a esta conversación:\x1b[0m\r\n  %s%s\x1b[0m\r\n\r\n' % (
        hex_color(GRAY), hex_color('#ffd43b'), command)


def from_folder(command, folder, terminal, windows=None):
    """`command` as it reopens the conversation where it works: one moved to another folder than the one the
    terminal is in goes there first (`cd <folder>; <command>`, what PowerShell and a POSIX shell both take)."""
    windows = sys.platform == 'win32' if windows is None else windows
    if not command or not folder or not terminal:
        return command

    def key(path):
        plain = path.replace('\\', '/').rstrip('/')
        return plain.lower() if windows else plain
    if key(folder) == key(terminal):
        return command
    # A name that holds what a terminal reads as an order to it is never written there: the command alone.
    if re.search(r'[\x00-\x1f\x7f-\x9f]', folder):
        return command
    folder = folder.replace('/', '\\') if windows else folder
    if not re.fullmatch(r'[\w.:\\/-]+' if windows else r'[\w.:/-]+', folder):
        # PowerShell doubles a quote inside single quotes, and reads the typographic ones as quotes too; a POSIX
        # shell closes the quotes around an escaped one, and reads a bare \\ as an escape.
        folder = "'%s'" % (re.sub("(['\u2018\u2019\u201a\u201b])", r'\1\1', folder) if windows
                           else folder.replace("'", "'\\''"))
    return 'cd %s; %s' % (folder, command)


def moves_merged(events):
    """What the window sent, with a run of pointer moves cut to its last: a pointer swept over the explorer
    sends one a cell, and drawing each after the pointer has gone on left the fill lagging behind it."""
    events = list(events)
    out = []
    for index, (kind, value) in enumerate(events):
        if kind == 'mouse' and value[0] & 32 and index + 1 < len(events):
            following = events[index + 1]
            if following[0] == 'mouse' and following[1][0] & 32 and following[1][0] & 3 == value[0] & 3:
                continue
        out.append((kind, value))
    return out


def hit(placed, column):
    for one in placed:
        if one.start <= column < one.start + one.width:
            return one
    return None


# ---- The menus ----------------------------------------------------------------------------------------

MENU_WIDTH = 100
MUTED = '#868e96'
TEXTS_COLOR = '#63e6be'
SESSIONS_COLOR = '#63e6be'
CLIPS_COLOR = '#ffd43b'
COMMITS_COLOR = '#63e6be'
COMMITS_HINT = 'idioma en que se leen los commits'
CLOSE_COLOR = '#ff6b6b'
TRASH = ' 🗑️ Borrar Historial '
# Signs a row's text shows nothing of: soft hyphens, joiners, selectors, skin tones.
UNSEEN = re.compile('[­​-‏⁠︎️﻿\U0001f3fb-\U0001f3ff]')


def text_line(text, most):
    """`text` on one line, its breaks as ⏎, cut with … to `most` cells (register.tsx: textLine)."""
    line = UNSEEN.sub('', re.sub(r'[\t ]+', ' ', re.sub(r'\r?\n', ' ⏎ ', text.strip())))
    if cells(line) <= most:
        return line
    out = ''
    for sign in line:
        if cells(out + sign) > most - 1:
            break
        out += sign
    return out + '…'


def fit(text, width):
    """`text` cut to `width` cells and filled with spaces to them."""
    line = text_line(text, width)
    return line + ' ' * max(0, width - cells(line))


class Row:
    """A menu's row: its parts, (text, color, bold[, sign[, background]]), a sign drawn as its glyph with Nerd
    Fonts; what a click on it does, if anything; and what a click on one of its parts does (`actions`, by the
    part's index), for a row of tabs or of cells."""

    def __init__(self, parts, action=None, actions=None):
        self.parts, self.action, self.actions = parts, action, actions or {}


class Menu:
    """A menu of the host's, drawn over agy's last rows above the bar, as Claude Code's speedy opens its menus
    above the prompt: framed in its color, its title on the frame. A click on a row, or ↑ ↓ and Enter, does
    what the row does; Esc or a click away closes it, and agy's rows come back as agy left them."""

    def __init__(self, key, title, color, build, wide=False):
        # `wide`: as wide as the window, as Claude Code's settings band is; the others keep MENU_WIDTH.
        self.key, self.title, self.color, self.build, self.wide = key, title, color, build, wide
        self.rows = []
        self.top = self.bottom = self.left = self.width = 0
        self.selected = None
        self.icons = 'emoji'

    def lay_out(self, area, cols, icons='emoji'):
        """Builds the rows again for a window `cols` wide whose agy takes `area` rows."""
        self.icons = icons
        self.width = max(20, min(cols, cols if self.wide else MENU_WIDTH))
        self.left = 1 + max(0, (cols - self.width) // 2)
        rows = self.build(self.width - 4)
        if icons == 'nerd':
            for row in rows:
                row.parts = [(nerd_text(part[0]), *part[1:]) if len(part) > 3 and part[3] else part
                             for part in row.parts]
        self.rows = rows[:max(1, area - 2)]
        self.bottom = area
        self.top = max(1, area - len(self.rows) - 1)
        if self.selected is not None and not (0 <= self.selected < len(self.rows) and self.rows[self.selected].action):
            self.selected = None

    def draw(self):
        frame = hex_color(self.color)
        inner = self.width - 2
        title = ' %s ' % (nerd_text(self.title) if self.icons == 'nerd' else self.title)
        # The frame's top: its title, then ✕ near the corner to close it, as every popup of speedy's has.
        out = ['\x1b7', '\x1b[%d;%dH\x1b[0m%s╭─%s%s %s%s✕\x1b[0m%s ─╮' % (
            self.top, self.left, frame, title, '─' * max(0, inner - 5 - cells(title)), '\x1b[1m',
            hex_color(CLOSE_COLOR), frame)]
        for index, row in enumerate(self.rows):
            fill = '\x1b[48;2;52;58;64m' if index == self.selected else ''
            out.append('\x1b[%d;%dH\x1b[0m%s│\x1b[0m%s ' % (self.top + 1 + index, self.left, frame, fill))
            used = 0
            for part in row.parts:
                text, color, bold = part[:3]
                back = hex_color(part[4], True) if len(part) > 4 and part[4] else fill
                out.append('\x1b[0m%s%s%s%s' % (back, '\x1b[1m' if bold else '', hex_color(color) if color else '', text))
                used += cells(text)
            out.append('\x1b[0m%s%s\x1b[0m%s│' % (fill, ' ' * max(0, inner - 1 - used), frame))
        out.append('\x1b[%d;%dH\x1b[0m%s╰%s╯\x1b[0m\x1b8' % (self.top + len(self.rows) + 1, self.left, frame, '─' * inner))
        return ''.join(out)

    def hit(self, x, y):
        """The row at column `x` of row `y` that does something, or ('part', what it does) on a part that does
        something of its own; 'close' on the ✕ (or a cell beside it); 'outside' away from the menu; None on the rest."""
        if not (self.top <= y <= self.top + len(self.rows) + 1 and self.left <= x < self.left + self.width):
            return 'outside'
        if y == self.top and self.left + self.width - 5 <= x <= self.left + self.width - 2:
            return 'close'
        index = y - self.top - 1
        if not 0 <= index < len(self.rows):
            return None
        row = self.rows[index]
        column = self.left + 2
        for number, part in enumerate(row.parts):
            width = cells(part[0])
            if number in row.actions and column <= x < column + width:
                return ('part', row.actions[number])
            column += width
        return index if row.action else None

    def move(self, step):
        """The row ↑ or ↓ marks: the next one that does something."""
        doing = [index for index, row in enumerate(self.rows) if row.action]
        if not doing:
            return
        if self.selected not in doing:
            self.selected = doing[0] if step > 0 else doing[-1]
        else:
            self.selected = doing[(doing.index(self.selected) + step) % len(doing)]


# ---- ⚙ Claude Code's settings, as agy's ⚙ has them (register.tsx: settingsMenu and its helpers) ---------

# The folder of the plugin: its setup/ scripts are the ones Claude Code's ⚙ runs.
PLUGIN_ROOT = os.path.dirname(speedy.HOOKS)
# The columns of the table of accounts: +, badge, network, user name; the link takes the rest.
SOCIAL_PLUS_WIDTH = 4
SOCIAL_BADGE_WIDTH = 5
SOCIAL_NAME_WIDTH = 12
SOCIAL_FIELD_WIDTH = 28
# The gap between two tables, and the least a link column may be.
TABLE_GAP = 3
MIN_LINK_WIDTH = 26
# What the settings above the tables are: a name, what is in use, and what changes it.
NAME_WIDTH = 28
STATE_WIDTH = 27
# The setup's steps: the widest name with its mark, how many of its last lines show, and how long Desinstalar waits
# for the second press.
STEP_WIDTH = 51
SETUP_LOG_LINES = 6
REMOVE_ASK_SECONDS = 10
PRIORITY_COLOR = '#74c0fc'
DISABLED = '#495057'
LABEL_FILL = '#ffd43b'
NERD_HINT = '(¿cuadrados? falta una Nerd Font)'
NERD_PROOF = ' prueba:      '
LEVEL_COLORS = {'contextYellow': '#ffd43b', 'contextRed': '#ff6b6b', 'limitYellow': '#ffd43b', 'limitRed': '#ff6b6b'}
# The level that goes with each, in the other direction: yellow stays under its red, red over its yellow.
LEVEL_PAIR = {'contextYellow': 'contextRed', 'contextRed': 'contextYellow', 'limitYellow': 'limitRed',
              'limitRed': 'limitYellow'}
DEFAULT_LEVELS = {'contextYellow': 60, 'contextRed': 80, 'limitYellow': 75, 'limitRed': 90}
# The status line's parts in their default priority, and how the settings name them.
BAR_PARTS = [('core', 'Versión de Claude Code'), ('app', 'Versión de speedy-code'), ('five_hour', 'Límite de 5 horas'),
             ('seven_day', 'Límite semanal'), ('scoped', 'Límite semanal del modelo'), ('context', 'Contexto'),
             ('time', 'Tiempo de sesión'), ('tokens', 'Tokens in, out y caché')]
DEFAULT_ORDER = [key for key, _ in BAR_PARTS]
# The fonts terminal_font.py knows: its name for it, what it is called, and the start of its files' names.
FONT_FAMILIES = [('jetbrains', 'JetBrains Mono', 'JetBrainsMonoNerdFont'), ('meslo', 'Meslo', 'MesloLGSNerdFont')]
FONT_SIZES = [8, 9, 10, 11, 12, 13, 14, 16]
DEFAULT_FONT_SIZE = 12
# The setup's steps, by the name install.ps1 prints, and what each is for.
SETUP_STEPS = [
    ('uv', 'uv, el administrador de Python'),
    ('python', 'Entorno de Python 3.12'),
    ('packages', 'Voces y dictado (edge-tts, transcribe-cpp)'),
    ('model', 'Modelo de dictado Nemotron (~750 MB, local)'),
    ('mics', 'Micrófonos'),
    ('voices', 'Voces de Edge (internet)'),
    ('font', 'Fuente de iconos (Symbols Nerd Font)'),
    ('fonts', 'Fuentes de texto (JetBrains Mono, Meslo)'),
    ('ffmpeg', 'ffmpeg (videos que el sistema no reproduce)'),
    ('git', 'git (la rama y la actualización)'),
    ('remotes', 'Otras máquinas por ssh (opcional)'),
    ('access', 'Accesibilidad (macOS: pegar imágenes y enviar)'),
    ('groq', 'Clave de Groq (la pluma, opcional)'),
    ('prefs', 'Claude Code: sesión normal al iniciar')]
SETUP_MARKS = {'': ('·', '#868e96'), 'working': ('…', '#ffd43b'), 'ok': ('✔', '#51cf66'), 'fail': ('✘', '#ff6b6b')}
ASK_REMOVE = ['¿Seguro? Se borran el entorno de Python, el modelo de dictado y el ffmpeg propio (vuelven con Instalar).',
              'Tus audios, imágenes, historial y ajustes se quedan. Pulsá Desinstalar otra vez en 10 s para borrar.']
# What an account's field asks for where the user name is not the plain one.
SOCIAL_HINTS = {'gmail': 'usuario, sin @gmail.com', 'discord': 'ID numérico de usuario'}


def bar_order_of(saved):
    """A priority list as saved, made whole: the parts it knows in its order, once each, then any it lacks in the
    default order (register.tsx: barOrderOf)."""
    named = ['scoped' if key == 'cost' else key for key in saved] if isinstance(saved, list) else []
    order = []
    for key in named:
        if key in DEFAULT_ORDER and key not in order:
            order.append(key)
    return order + [key for key in DEFAULT_ORDER if key not in order]


def accounts_of(users, network):
    """A network's accounts, by key: the first under the network's id, each one added after it under `id#2`,
    `id#3`... in that order (register.tsx: accountsOf)."""
    more = [key for key in users if key.startswith(network + '#')]
    more.sort(key=lambda key: int(key.split('#')[1]) if key.split('#')[1].isdigit() else 0)
    return [network] + more


def pad(text, width):
    """`text` as it is, its spaces kept, cut to `width` cells with … and filled with spaces to them."""
    line = text if cells(text) <= width else text_line(text, width)
    return line + ' ' * (width - cells(line))


def dimmed(color):
    """`color` as a dim text shows it: three fifths of each of its channels."""
    return '#%02x%02x%02x' % tuple(int(int(color[at:at + 2], 16) * 0.6) for at in (1, 3, 5))


def venv_python():
    """The mod's own Python, where the setup puts it (whether or not it is there yet)."""
    inside = ('bin', 'python') if speedy.MAC else ('Scripts', 'python.exe')
    return os.path.join(os.path.expanduser('~'), '.claude', 'speedy-code', 'venv', *inside)


def fonts_folder():
    """Where the setup puts the fonts, the user's own."""
    if speedy.MAC:
        return os.path.join(os.path.expanduser('~'), 'Library', 'Fonts')
    return os.path.join(os.environ.get('LOCALAPPDATA') or os.path.join(os.path.expanduser('~'), 'AppData', 'Local'),
                        'Microsoft', 'Windows', 'Fonts')


def beside(left, right, width, gap):
    """Two blocks of rows side by side: `left` filled to `width` cells, then `gap` cells, then `right`; what a
    click on a part of either does stays with the part."""
    rows = []
    for index in range(max(len(left), len(right))):
        one = left[index] if index < len(left) else Row([])
        other = right[index] if index < len(right) else Row([])
        parts = list(one.parts)
        if other.parts:
            used = sum(cells(part[0]) for part in parts)
            parts.append((' ' * max(0, width - used) + ' ' * gap, None, False))
        actions = dict(one.actions)
        actions.update({len(parts) + number: work for number, work in other.actions.items()})
        parts += other.parts
        rows.append(Row(parts, actions=actions))
    return rows


def wrap_items(items, room):
    """Buttons and notes, (text, color, bold, background, what a click does), in lines of `room` cells at most,
    a cell between them; one wider than the room has a line of its own."""
    lines, used = [[]], 0
    for item in items:
        width = cells(item[0])
        gap = 1 if lines[-1] else 0
        if lines[-1] and used + gap + width > room:
            lines.append([])
            used, gap = 0, 0
        lines[-1].append(item)
        used += gap + width
    return lines


def item_row(lead, items):
    """A row: the parts of `lead`, then each of `items` (see wrap_items) a cell apart; a click on one does its work."""
    parts, actions = list(lead), {}
    for number, (text, color, bold, back, work) in enumerate(items):
        if number:
            parts.append((' ', None, False))
        if work:
            actions[len(parts)] = work
        parts.append((text, color, bold, False, back) if back else (text, color, bold))
    return Row(parts, actions=actions)


def action(text, back, work):
    """A button: black on `back`."""
    return (text, '#000000', True, back, work)



# ---- The session's state, from agy's log --------------------------------------------------------------


def same_folder(one, other):
    return os.path.normcase(os.path.abspath(one)) == os.path.normcase(os.path.abspath(other))


def state_dir():
    folder = os.path.join(speedy.LOCAL, 'agy')
    os.makedirs(folder, exist_ok=True)
    return folder


def agy_settings(started=None, status_file=None):
    """The settings agy is started with, for this session only: the whole TUI in the alternate screen, so
    its scrolling, its scrollbar and its mouse stay inside the rows it is given; and speedy's status line
    (status.py) in place of the one agy's settings name, with when the host `started`: given `status_file`,
    status.py leaves agy's JSON there and prints nothing, and the host draws the line on a row of its own,
    as wide as the window, whatever the explorer takes of agy's.

    The bar reads the model and the mode from agy's log (see LogReader): the status line's JSON comes only
    once agy runs it, and agy 1.5.26 waited 30 s for the first one (1.5.27 no longer does)."""
    status = [short_path(speedy.python()), short_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                   'status.py'))]
    if started:
        status.append('%d' % started)
        if status_file:
            status.append(short_path(status_file))
    if sys.platform != 'win32':
        # agy hands it to a shell: a space in a path is quoted there.
        import shlex
        status = [shlex.quote(one) for one in status]
    return json.dumps({'altScreenMode': 'always', 'statusLine': {'type': 'command', 'command': ' '.join(status)}})


# The launcher setup/agy_command.py writes, `agy` first on the PATH, which runs this host.
SHIM_DIR = os.path.join(speedy.CONTROL_DIR, 'command')
SHIM_NAME = 'agy.cmd' if sys.platform == 'win32' else 'agy'
# The flags that make agy answer without its screen: a print, its help.
PLAIN_FLAGS = {'-p', '--print', '--prompt', '-h', '-help', '--help', '--output-format', '--input-format'}


def screen_wanted(argv, tty=None, env=None):
    """Whether agy runs for its screen, the one the bar goes under: not for a subcommand (`agy conversations
    list`), a print (-p), its help, with a pipe for its input or output, or with SPEEDY_AGY_PLAIN set."""
    if (os.environ if env is None else env).get('SPEEDY_AGY_PLAIN'):
        return False
    if not (sys.stdin.isatty() and sys.stdout.isatty() if tty is None else tty):
        return False
    if argv and not argv[0].startswith('-'):
        return False
    return not any(arg.split('=', 1)[0] in PLAIN_FLAGS for arg in argv)


def real_agy(path=None, shim_dir=None, own=None):
    """agy's own program: where its installer puts it (`own`), else the first on the PATH that is not the
    launcher in `shim_dir`, which runs this host."""
    if own is None:
        own = (os.path.join(os.environ.get('LOCALAPPDATA', ''), 'agy', 'bin', 'agy.exe') if sys.platform == 'win32'
               else os.path.join(os.path.expanduser('~'), '.local', 'bin', 'agy'))
    if own and os.path.isfile(own):
        return own
    skip = os.path.normcase(os.path.abspath(SHIM_DIR if shim_dir is None else shim_dir))
    folders = [folder for folder in (os.environ.get('PATH', '') if path is None else path).split(os.pathsep)
               if folder and os.path.normcase(os.path.abspath(folder)) != skip]
    return shutil.which('agy', path=os.pathsep.join(folders)) or 'agy'


def run_plain(argv):
    """agy alone, with `argv`: its exit code."""
    agy = real_agy()
    if sys.platform != 'win32':
        os.execv(agy, [agy] + argv)
    import subprocess
    try:
        return subprocess.call([agy] + argv)
    except KeyboardInterrupt:
        return 130


def short_path(path):
    """`path` with no spaces, as agy's status line command takes it (agy hands it to cmd, which a quote
    trips): its short name on Windows when it has a space."""
    if ' ' not in path or sys.platform != 'win32':
        return path
    import ctypes
    buffer = ctypes.create_unicode_buffer(1024)
    return buffer.value if ctypes.windll.kernel32.GetShortPathNameW(path, buffer, 1024) else path


# The lines of agy's log the bar reads: the model with its effort, and the permission mode.
MODEL_LINE = re.compile(r'Propagating selected model override to backend: label="([^"]*)"')
MODE_LINE = re.compile(r'SetCycleMode called: ?(\S*)')
# The conversation agy shows: the one it streams, as it starts, opens a new one or resumes another.
CONVERSATION_LINE = re.compile(r'Streaming conversation ([0-9a-fA-F-]{36})')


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
            conversation = CONVERSATION_LINE.search(line)
            if conversation:
                self.state['conversation'] = conversation.group(1)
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

    # The window closed, the session logged off, Windows shutting down: the host has a few seconds left.
    CLOSE_EVENTS = (2, 5, 6)

    def on_close(self, release):
        """`release` runs when the window is closed, before Windows ends the host (no finally runs then)."""
        def handler(kind):
            if kind in self.CLOSE_EVENTS:
                release()
                return True
            return False
        # Kept on the console: a callback collected while Windows holds it would crash the host.
        self.handler = self.ctypes.WINFUNCTYPE(self.wintypes.BOOL, self.wintypes.DWORD)(handler)
        self.kernel32.SetConsoleCtrlHandler(self.handler, True)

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


class PosixConsole:
    """The terminal the host runs in on macOS, as WindowsConsole is the console on Windows: raw keys as VT
    sequences in, VT sequences out."""

    def __init__(self, input_fd=0, output_fd=1):
        import codecs
        self.input, self.output = input_fd, output_fd
        # A key's UTF-8 may come in two reads: the decoder keeps the half of it.
        self.decoder = codecs.getincrementaldecoder('utf-8')('replace')
        self.saved = None

    def raw(self):
        # No line editing, no echo, Ctrl+C and Ctrl+Z as keys, no output processing: what the window gets is
        # what the host writes.
        if os.isatty(self.input):
            import termios
            import tty
            self.saved = termios.tcgetattr(self.input)
            tty.setraw(self.input, termios.TCSANOW)

    def restore(self):
        if self.saved is not None:
            import termios
            termios.tcsetattr(self.input, termios.TCSANOW, self.saved)
            self.saved = None

    def on_close(self, release):
        """`release` runs when the terminal is closed (SIGHUP) or the host is asked to end (SIGTERM), then the
        host ends: no finally runs then."""
        def handler(number, frame):
            release()
            try:
                self.restore()
            finally:
                os._exit(128 + number)
        for number in (signal.SIGHUP, signal.SIGTERM):
            signal.signal(number, handler)

    def read(self):
        try:
            data = os.read(self.input, 4096)
        except InterruptedError:
            return ''
        except OSError:
            # The terminal is gone: nothing more will come, and the host is ending.
            time.sleep(0.2)
            return ''
        return self.decoder.decode(data, final=not data)

    def write(self, text):
        data = text.encode('utf-8')
        while data:
            data = data[os.write(self.output, data):]

    def size(self):
        size = os.get_terminal_size(self.output)
        return size.lines, size.columns


class PosixPty:
    """agy's pty on macOS (ptyprocess) with the interface winpty's has: the end of agy is an EOFError from
    read, whichever way the pty says it."""

    def __init__(self, process):
        self.process = process

    @classmethod
    def spawn(cls, argv, dimensions, cwd):
        import ptyprocess
        env = dict(os.environ)
        if env.get('TERM', 'dumb') == 'dumb':
            env['TERM'] = 'xterm-256color'
        return cls(ptyprocess.PtyProcessUnicode.spawn(argv, cwd=cwd, env=env, dimensions=dimensions))

    def read(self, size=1024):
        try:
            return self.process.read(size)
        except OSError as error:
            raise EOFError(str(error))

    def write(self, text):
        return self.process.write(text)

    def isalive(self):
        return self.process.isalive()

    def setwinsize(self, rows, cols):
        self.process.setwinsize(rows, cols)

    def kill(self, sig):
        self.process.kill(sig)


def tie_children():
    """Puts the host in a job of its own that Windows ends with it: agy, the voice, the popups and the
    clipboard's watcher end when the host does, however it ends (its window closed, the host killed)."""
    if sys.platform != 'win32':
        # macOS has no job: release() ends what the host started (speedy.spawn leads a process group of its own).
        return None
    import ctypes
    from ctypes import wintypes

    class Limits(ctypes.Structure):
        _fields_ = [('PerProcessUserTimeLimit', ctypes.c_int64), ('PerJobUserTimeLimit', ctypes.c_int64),
                    ('LimitFlags', wintypes.DWORD), ('MinimumWorkingSetSize', ctypes.c_size_t),
                    ('MaximumWorkingSetSize', ctypes.c_size_t), ('ActiveProcessLimit', wintypes.DWORD),
                    ('Affinity', ctypes.c_size_t), ('PriorityClass', wintypes.DWORD),
                    ('SchedulingClass', wintypes.DWORD)]

    class Extended(ctypes.Structure):
        _fields_ = [('BasicLimitInformation', Limits), ('IoInfo', ctypes.c_uint64 * 6),
                    ('ProcessMemoryLimit', ctypes.c_size_t), ('JobMemoryLimit', ctypes.c_size_t),
                    ('PeakProcessMemoryUsed', ctypes.c_size_t), ('PeakJobMemoryUsed', ctypes.c_size_t)]

    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel32.CreateJobObjectW.restype = wintypes.HANDLE
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    kernel32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    kernel32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    job = kernel32.CreateJobObjectW(None, None)
    limits = Extended()
    # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE: the job's last handle, the host's, closes as the host ends.
    limits.BasicLimitInformation.LimitFlags = 0x2000
    # 9: JobObjectExtendedLimitInformation.
    if not (job and kernel32.SetInformationJobObject(job, 9, ctypes.byref(limits), ctypes.sizeof(limits))
            and kernel32.AssignProcessToJobObject(job, kernel32.GetCurrentProcess())):
        debug('job', 'not tied: error %d' % ctypes.get_last_error())
    return job


# ---- The host -----------------------------------------------------------------------------------------


def clipboard_text():
    """The clipboard's text, read in this process (PowerShell's Get-Clipboard takes about 3 s to start);
    '' when it holds none or another program has it open; macOS's pbpaste."""
    if sys.platform == 'darwin':
        return speedy.run(['/usr/bin/pbpaste'], {'LC_CTYPE': 'UTF-8'}, timeout=5)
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


# agy's limits asked of `agy usage --json` this often, as OpenCode's speedy asks its server: agy runs the
# status line only when something happens in the session, and the quota it hands it then can be hours old.
USAGE_SECONDS = 60
USAGE_TIMEOUT = 30
# How often agy is asked which models it has: a new one is told on the bar.
MODELS_SECONDS = 3600
# How soon it is asked again when agy gave no list (no network yet, agy slow): not an hour later.
MODELS_RETRY_SECONDS = 300


def usage_quota(text):
    """The limits in `agy usage --json`'s answer, by id, as the status line's JSON names them (`gemini-5h`:
    {remaining_fraction, reset_time}); {} when the answer holds none."""
    try:
        groups = json.loads(text)['command']['data']['groups']
        quota = {}
        for group in groups:
            for bucket in group.get('buckets') or []:
                if bucket.get('id') and bucket.get('remaining_fraction') is not None:
                    quota[bucket['id']] = {key: bucket[key] for key in ('remaining_fraction', 'reset_time')
                                           if bucket.get(key) is not None}
        return quota
    except (ValueError, KeyError, TypeError, AttributeError):
        return {}


def status_module():
    """status.py, which draws the status line from agy's JSON."""
    import status
    return status


def explorer_module():
    """The explorer's module, read when its panel first opens."""
    import explorer
    return explorer


def debug(kind, text):
    """With SPEEDY_AGY_DEBUG set to a file, each read of both sides goes there, to see what agy got."""
    path = os.environ.get('SPEEDY_AGY_DEBUG')
    if path:
        with open(path, 'a', encoding='utf-8') as file:
            file.write('%.3f %s %r\n' % (time.time(), kind, text))


class Host:
    # What tells the popups whether the person is in this terminal: from the host's start to its end.
    here = None

    def __init__(self, argv):
        self.argv, self.yolo, self.start_mode = launch_mode(argv)
        # The folder the terminal is in: the host moves with its conversation, the shell stays.
        self.launched = os.getcwd()
        self.console = WindowsConsole() if sys.platform == 'win32' else PosixConsole()
        self.lock = threading.Lock()
        self.filter = OutputFilter()
        self.splitter = InputSplitter()
        self.log = LogReader(os.path.join(state_dir(), 'agy-%d.log' % os.getpid()))
        self.placed, self.bars = [], []
        self.flashed = None
        self.note = ''
        self.restart = False
        # 📍 of the explorer: agy starts again in another folder, on a new conversation.
        self.fresh = False
        # The conversation agy names as it ends, so 🔄 opens it again.
        self.conversation = None
        self.done = threading.Event()
        self.rows, self.cols = self.console.size()
        self.pty = None
        self.settings = speedy.Settings(state_dir())
        self.status_on = self.settings.status
        self.notices_on = self.settings.notices
        self.mirror = Mirror(self.agy_rows(), self.cols)
        # The explorer's panel (None while closed), at the right of agy, and the viewer popup of a file it opened.
        self.explorer = None
        self.viewer = None
        # Each agy started (🔄 starts another) has its own loops: one of an agy gone ends.
        self.generation = 0
        self.narrator_on = self.settings.narrator
        self.narrator = speedy.Narrator(self.voice_changed, self.say, self.sign,
                                        lambda: self.here is not None and self.here.away())
        self.narrator.on_step = self.step_commit
        # 🎙: the dictation, what it still guesses at by phrase (shown over agy's last row), and the
        # microphones ▾ offers (None until listed).
        self.dictation = speedy.Dictation(self.refresh, self.heard_now, self.dictated,
                                          lambda why: self.say('el micrófono falló: %s' % why))
        self.heard = {}
        self.mics = None
        # The voice menu: the voices edge-tts has (None until read), its tab, gender and page, and the ▶ sounding.
        self.voices = None
        self.voice_tab = None
        self.voice_gender = 'Female'
        self.voice_page = 0
        self.sampler = speedy.Sampler(lambda: self.show_menu('voice'), self.narrator.stop, self.narrator.read_waiting)
        # A sample, and a sound or a video opened, take the place of what is read, and the answers wait for them.
        self.viewer_sounds = False
        self.narrator.others = [lambda: bool(self.sampler.voice), lambda: self.viewer_sounds]
        self.narrator.press = self.end_other_sounds
        self.voice = speedy.voice_now()
        # Redes: the accounts kept in Claude Code's ⚙ → Redes Sociales that make a link.
        self.socials = speedy.linked_accounts(speedy.claude_settings().get('socials') or {})
        # The bar's ⋯: what did not fit.
        self.dropped = []
        # The images attached to agy's prompt, as the host knows them (agy only counts them), and the files
        # of those the host is pasting, which agy has not counted yet.
        self.attached = []
        self.attaching = []
        self.answers = speedy.Answers()
        self.menu = None
        self.shooting = self.polishing = False
        # The popup of images copied, the captures' previews, and the clipboard's watcher.
        self.copies = None
        self.previews = []
        self.watcher = None
        self.signed = None
        # The keys the person types while a button types in agy's prompt (holding counts the buttons doing so).
        self.hold_lock = threading.Lock()
        self.holding = 0
        self.held = []
        # One reader of the window's keys for the whole session, through every agy 🔄 starts: it ends when
        # the host closes, not when an agy does.
        self.reading = False
        self.closing = threading.Event()
        # The end of agy's last read, for the line naming the conversation that comes cut in two reads.
        self.tail = ''
        self.cleaned = False
        # When the session started, for the time the status line shows.
        self.started = time.time()
        # speedy's status line, drawn by the host over the bar from the JSON agy hands status.py (left in
        # status_file); and the notices' row under the bar. Each as ⚙ has it.
        self.status_file = os.path.join(state_dir(), 'status-%d.json' % os.getpid())
        self.status_stamp, self.status_data = None, None
        # The limits `agy usage` gave last (follow_usage).
        self.usage = {}
        self.version = ''
        # The models agy listed so far (None: not read yet), and when it was last asked.
        self.models = None
        self.models_asked = None
        self.models_wait = MODELS_SECONDS
        self.noted = 0

    def agy_argv(self, conversation=None, fresh=False):
        """agy as it starts: YOLO_FLAG while YOLO is on, else the mode it had (its log's, or the one it was asked
        for), flags before the person's arguments. With a `conversation` it goes on with that one, and `fresh` opens
        a new one: either way the conversation the person's arguments name is left out, so none is named twice."""
        mode = self.log.state.get('cycle_mode') or self.start_mode
        own = [YOLO_FLAG] if self.yolo else (['--mode', mode] if mode and mode != 'default' else [])
        return ([real_agy(), '--settings', agy_settings(self.started, self.status_file), '--log-file', self.log.path]
                + own + (speedy.without_conversation(self.argv) if conversation or fresh else self.argv)
                + (['--conversation', conversation] if conversation else []))

    def restart_argv(self):
        """agy as 🔄 (or a mode, or 📍) starts it again: on the conversation it named as it ended, or else the one
        its log named; a new one after 📍's Nuevo Chat."""
        fresh, self.fresh = self.fresh, False
        self.moved_from = None
        conversation = None if fresh else self.conversation or self.log.state.get('conversation')
        return self.agy_argv(conversation, fresh)

    def start_folder(self):
        """As the host starts: a conversation the command line names goes on in the folder it was last moved to
        (the host moves there before anything reads the folder); else its folder is recorded. The note to say,
        '' when the host did not move."""
        named = speedy.conversation_in(getattr(self, 'argv', []))
        if not named:
            return ''
        note = ''
        there = speedy.recorded_folder(state_dir(), named)
        if there and not same_folder(there, os.getcwd()):
            try:
                os.chdir(there)
                note = 'esta conversación sigue en %s' % there
            except OSError:
                pass
        speedy.record_folder(state_dir(), named, os.getcwd())
        self.known = getattr(self, 'known', set()) | {named}
        return note

    def know(self, conversation):
        """A conversation agy names (its log, or its exit line): the folder it is in now is recorded, unless the
        host knew it already."""
        known = getattr(self, 'known', None)
        if known is None:
            known = self.known = set()
        if not conversation or conversation in known or not CONVERSATION_ID.fullmatch(conversation):
            return
        # Named on the exit line of 📍's move, it worked in the folder before it; recorded, it is not asked again.
        folder = getattr(self, 'moved_from', None) or os.getcwd()
        if speedy.record_folder(state_dir(), conversation, folder, overwrite=False):
            known.add(conversation)

    def mode_now(self):
        if getattr(self, 'yolo', False):
            return 'yolo'
        return self.log.state.get('cycle_mode') or getattr(self, 'start_mode', '') or 'default'

    def bar_state(self):
        """agy's state as its log gives it, the mode YOLO while agy runs with YOLO_FLAG."""
        if not getattr(self, 'yolo', False):
            return self.log.state
        return dict(self.log.state, cycle_mode='yolo')

    def spawn(self, argv):
        self.filter = OutputFilter()
        self.mirror = Mirror(self.agy_rows(), self.agy_cols())
        with self.hold_lock:
            self.agy_ready, self.early = False, []
        if sys.platform == 'win32':
            import winpty
            self.pty = winpty.PtyProcess.spawn(argv, dimensions=(self.agy_rows(), self.agy_cols()), cwd=os.getcwd())
        else:
            self.pty = PosixPty.spawn(argv, (self.agy_rows(), self.agy_cols()), os.getcwd())
        # Should agy never say it took its keys raw, its answers go all the same.
        timer = threading.Timer(READY_WAIT, self.ready_up, args=(self.pty,))
        timer.daemon = True
        timer.start()

    def ready_up(self, pty=None):
        """agy has taken its keys raw (or waited long enough): the answers kept for it go, in their order."""
        with self.hold_lock:
            if self.agy_ready or pty is not None and pty is not self.pty:
                return
            self.agy_ready, early, self.early = True, self.early, []
        if early:
            self.send(in_asked_order(''.join(early)))

    def answer(self, text):
        """An answer to agy's questions: kept until agy reads its keys raw, else it goes now. Sooner, agy (which
        asks before it turns raw) would write it in its prompt as typed (`26;2$y`, `rgb:0c0c/...`)."""
        with self.hold_lock:
            if not getattr(self, 'agy_ready', True):
                self.early.append(text)
                return
        self.send(text)

    # -- Drawing

    def region(self):
        return '\x1b[1;%dr' % (self.agy_rows())

    def footer(self):
        """The rows under agy: the bar, the status line above it and the notices under it, each when on."""
        return 1 + bool(getattr(self, 'status_on', False)) + bool(getattr(self, 'notices_on', False))

    def agy_rows(self):
        return self.rows - self.footer()

    def bar_row(self):
        return self.rows - bool(getattr(self, 'notices_on', False))

    def redraw(self):
        """Draws the footer again: the status line, the bar and the notice; called with the lock held."""
        self.placed, self.bars = lay_out(buttons(self.bar_state(), self.icons(), self.live()), self.cols)
        self.dropped = next((one.dropped for one in self.placed if one.key == 'more'), [])
        debug('bar', 'row:%d ' % self.bar_row() + ' '.join('%s:%d' % (one.key, one.start) for one in self.placed))
        notices = getattr(self, 'notices_on', False)
        # A notice's emojis drawn as the bar's glyphs, when the bar has them.
        note = nerd_text(self.note) if self.note and self.icons() == 'nerd' else self.note
        self.console.write(draw(self.placed, self.bars, self.bar_row(), self.flashed, '' if notices else note))
        if getattr(self, 'status_on', False):
            self.console.write(self.status_line())
        if notices:
            self.console.write(notice_line(note, self.rows, self.cols))
        hovered = getattr(self, 'hovered', None)
        if hovered is not None and self.menu is None:
            one = next((one for one in self.placed if one.key == hovered), None)
            if one is not None:
                self.console.write(label_line(one, self.bar_row() - 1, self.cols))

    def hover(self, x, y):
        """The button under the pointer, its name shown over it (⚙ → Etiquetas); the name taken away when the
        pointer leaves it."""
        settings = getattr(self, 'settings', None)
        one = hit(self.placed, x) if y == self.bar_row() and (settings is None or settings.labels) else None
        key = one.key if one is not None else None
        if key == getattr(self, 'hovered', None):
            return
        with self.lock:
            self.hovered = key
            row = self.bar_row() - 1
            if getattr(self, 'status_on', False):
                self.console.write(self.status_line())
            elif self.menu is None:
                self.console.write(self.mirror.paint(row, row))
            if one is not None and self.menu is None:
                self.console.write(label_line(one, row, self.cols))

    def icons(self):
        """'nerd' or 'emoji': as picked in ⚙, else as Claude Code's bar has them."""
        settings = getattr(self, 'settings', None)
        return settings.icons if settings is not None else icon_set()

    def status_line(self):
        """The text that draws speedy's status line on its row, centered in the whole window, from the JSON agy
        last gave status.py ('' until it gave one)."""
        row = self.bar_row() - 1
        data = self.status_view()
        text = status_module().centered(data, self.cols, self.started, self.icons(), app=getattr(self, 'version', '')) if data else ''
        return '\x1b7\x1b[%d;1H\x1b[0m\x1b[2K%s\x1b[0m\x1b8' % (row, text)

    def status_view(self):
        """agy's JSON for the status line with the limits `agy usage` gave last over the ones agy had."""
        usage = getattr(self, 'usage', None)
        if not usage:
            return self.status_data
        data = dict(self.status_data or {})
        data['quota'] = dict(data.get('quota') or {}, **usage)
        return data

    def ask_usage(self):
        """`agy usage --json`, hidden: its limits kept and the line drawn again when they changed."""
        options = {'creationflags': speedy.NO_WINDOW} if sys.platform == 'win32' else {}
        try:
            done = subprocess.run([real_agy(), 'usage', '--json'], capture_output=True, text=True, encoding='utf-8',
                                  errors='replace', stdin=subprocess.DEVNULL, timeout=USAGE_TIMEOUT, **options)
        except (OSError, subprocess.SubprocessError) as error:
            debug('usage', repr(error))
            return
        quota = usage_quota(done.stdout)
        if quota and quota != self.usage:
            self.usage = quota
            self.refresh()

    def follow_usage(self):
        while not self.closing.is_set():
            self.ask_version()
            self.ask_usage()
            self.follow_models()
            self.closing.wait(USAGE_SECONDS)

    def follow_models(self):
        """Asks for agy's models at the start and then every MODELS_SECONDS (it is a request of agy's own), and
        sooner after a request that got no list: a session of minutes hears of a new model too."""
        now = time.monotonic()
        if self.models_asked is None or now - self.models_asked >= getattr(self, 'models_wait', MODELS_SECONDS):
            self.models_asked = now
            self.models_wait = MODELS_SECONDS if self.ask_models() else MODELS_RETRY_SECONDS

    def ask_models(self):
        """`agy models`, hidden: a model agy did not list before is told on the bar, once. The model menu is agy's
        own (`/model`) and has it already; this only says that it is there. The names seen are kept for every
        host, and read again at each look: a model another host told is not told here. The first list ever is
        remembered in silence, with nothing to compare it with. False when agy gave no list."""
        options = {'creationflags': speedy.NO_WINDOW} if sys.platform == 'win32' else {}
        try:
            done = subprocess.run([real_agy(), 'models'], capture_output=True, text=True, encoding='utf-8',
                                  errors='replace', stdin=subprocess.DEVNULL, timeout=USAGE_TIMEOUT, **options)
        except (OSError, subprocess.SubprocessError) as error:
            debug('models', repr(error))
            return False
        names = speedy.model_names(done.stdout) if done.returncode == 0 else []
        if not names:
            debug('models', 'no list, exit %s' % done.returncode)
            return False
        kept = speedy.read_models(state_dir())
        if self.models is None and kept is None:
            self.models = names
            speedy.keep_models(state_dir(), names)
            return True
        known = self.models or []
        self.models = known + [name for name in kept or [] if name not in known]
        new = [name for name in names if name not in self.models]
        if new and not getattr(self, 'notices_on', False) and getattr(self, 'settings', None) is not None:
            # The notices are off in ⚙ (flash draws no note): not kept as told, so it is told once they are on.
            return True
        if new:
            self.models = self.models + new
            speedy.keep_models(state_dir(), new)
            self.say(speedy.new_models_note(new))
        return True

    def ask_version(self):
        """speedy-code's version from git, the one Claude Code and OpenCode show too; the line drawn again when
        it changed."""
        label = speedy.version_now()
        if label and label != self.version:
            self.version = label
            self.refresh()

    def read_status(self):
        """agy's newest JSON for the status line, when status.py left a new one; whether it changed."""
        try:
            stamp = os.stat(self.status_file).st_mtime
            if stamp == self.status_stamp:
                return False
            with open(self.status_file, encoding='utf-8') as file:
                data = json.load(file)
        except (OSError, ValueError):
            return False
        self.status_stamp, self.status_data = stamp, data
        return True

    def live(self):
        return {'narrator': self.narrator_on, 'speech': self.narrator.state, 'playable': bool(self.answers.last),
                'shooting': self.shooting, 'polishing': self.polishing, 'listen': self.dictation.state,
                'socials': bool(self.socials), 'voice': self.voice, 'place': speedy.folder_label(os.getcwd()),
                'branch': self.sign().get('SPEEDY_BRANCH', ''), 'exploring': self.exploring(), 'focus': self.focus_now()}

    def refresh(self):
        with self.lock:
            self.redraw()

    def say(self, note):
        """A note on the bar, as Claude Code's speedy shows a toast."""
        debug('say', note)
        self.flash(None, 'speedy: %s' % note)

    def flash(self, key, note=''):
        """A button lit green for a moment; `note`, what is being done, on the notices' row (or over the bar
        with the notices' row off: there for a moment only), long enough to read it."""
        notices = getattr(self, 'notices_on', False)
        if not notices and note and getattr(self, 'settings', None) is not None:
            # Notices off in ⚙: none shown; the button still lights up.
            note = ''
        self.flashed = key
        if note:
            self.note = note
            self.noted = getattr(self, 'noted', 0) + 1
        self.refresh()
        mine = getattr(self, 'noted', 0)

        def unlight():
            time.sleep(1.0)
            if self.flashed == key:
                self.flashed = None
                self.refresh()

        def forget():
            time.sleep(max(NOTICE_SECONDS, len(note) * NOTICE_PER_CHAR) if notices else max(1.5, len(note) / 30))
            if self.noted == mine:
                self.note = ''
                self.refresh()
        threading.Thread(target=unlight, daemon=True).start()
        if note:
            threading.Thread(target=forget, daemon=True).start()

    # -- Loops

    def pump_output(self):
        # Whatever ends the loop, an error included, ends this agy: the host then gives the window back.
        try:
            self.copy_output()
        finally:
            self.done.set()

    def copy_output(self):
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
            named = resume_id(self.tail, text)
            if named:
                self.conversation = named
                self.know(named)
            self.tail = text[-120:]
            out, again = self.filter.feed(text)
            if getattr(self, 'frozen', False):
                # 🗑 emptying the prompt: agy's line-by-line redraw is kept off the window; thaw() draws the
                # end of it at once.
                self.mirror.feed(out)
                continue
            with self.lock:
                self.console.write(fenced(out, self.agy_cols() + 1) if self.exploring() else out)
                if again:
                    # Setting the region puts the cursor home: saved and put back, as agy goes on drawing
                    # from where it left it (an agy that clears below as its status line comes, mid-draw).
                    self.console.write('\x1b7' + self.region() + '\x1b8')
                    self.redraw()
                if self.menu is not None:
                    self.console.write(self.menu.draw())
                elif self.heard:
                    self.console.write(self.heard_line())
                # agy's clearing of a line or of the screen takes the panel's columns too: it is drawn again.
                self.console.write(self.panel())
            if not getattr(self, 'agy_ready', True) and RAW_SIGNS.search(text):
                self.ready_up()
            if self.filter.answers:
                self.answer(''.join(self.filter.answers))
                self.filter.answers = []
            # After the window has it, so agy's words are never late for the copy.
            self.mirror.feed(out)
            # The panel above was drawn with agy's prompt where the copy had it before this read: one that
            # moved the prompt has the panel drawn again, down to where the prompt is now.
            if self.exploring() and self.mirror.prompt_box() != getattr(self, 'boxed', None):
                self.draw_explorer()

    def pump_input(self):
        while not self.closing.is_set():
            text = self.console.read()
            if not text:
                continue
            debug('window', text)
            for kind, value in moves_merged(self.splitter.feed(text)):
                if kind == 'keys':
                    value = self.follow_focus(value)
                    if not value:
                        continue
                    if self.menu is not None:
                        self.menu_keys(value)
                    elif getattr(self, 'explorer', None) is not None and (
                            self.explorer.focused or self.explorer.menu is not None):
                        self.explorer_keys(value)
                    else:
                        self.forward(value)
                else:
                    self.mouse(*value)

    def follow_focus(self, text):
        """What the window says of its focus in `text`, told to the popups; agy gets it only when it asked for it."""
        told = FOCUS.findall(text)
        if not told:
            return text
        if self.here is not None:
            self.here.tell(told[-1] == 'I')
        return text if self.filter.focus else FOCUS.sub('', text)

    def watch(self, generation):
        while not self.done.is_set() and generation == self.generation:
            rows, cols = self.console.size()
            if (rows, cols) != (self.rows, self.cols):
                with self.lock:
                    self.rows, self.cols = rows, cols
                    self.console.write('\x1b[r' + self.region())
                    self.pty.setwinsize(self.agy_rows(), self.agy_cols())
                    self.mirror.resize(self.agy_rows(), self.agy_cols())
                    self.redraw()
                    self.console.write(self.panel())
                if self.menu is not None:
                    self.show_menu()
            if self.log.poll() or getattr(self, 'status_on', False) and self.read_status():
                self.refresh()
            self.follow_answers()
            self.follow_attached()
            time.sleep(0.15)

    def follow_answers(self):
        """Each answer agy ends is the one ⏵ reads again, and the narrator, on, reads it: as it ends, or once the
        audio that sounds is over."""
        had = bool(self.answers.last)
        self.know(self.log.state.get('conversation'))
        self.answers.follow(self.log.state.get('conversation'))
        said = self.answers.poll()
        for answer in said:
            debug('answer', answer[:200])
        if said and self.narrator_on:
            self.narrator.answer(said[-1])
        if said or had != bool(self.answers.last):
            self.refresh()

    # -- Input

    def send(self, text):
        debug('to-agy', text)
        try:
            self.pty.write(text)
        except (EOFError, OSError):
            pass

    def mouse(self, button, x, y, pressed, raw):
        whole = button
        explorer = getattr(self, 'explorer', None)
        if button & 32:
            # The pointer moving: over the bar it names the button under it; agy gets the move only when it
            # asked for moves (the host asks for them all, for the names). Over the explorer's panel it fills
            # the row under it (and, held on its scroll bar, moves the tree).
            self.hover(x, y)
            if explorer is not None and explorer.pointer(*((x, y) if self.menu is None else (0, 0)),
                                                         left_down=button & 3 == 0):
                self.draw_explorer()
            modes = self.filter.mouse
            if (y <= self.agy_rows() and x <= self.agy_cols() and self.menu is None
                    and ('1003' in modes or '1002' in modes and button & 3 != 3)):
                self.send(raw)
            return
        # Ctrl with a press opens a row's menu in the explorer; the modifiers are not part of the button.
        ctrl = bool(button & 16)
        button &= ~28
        if not pressed and explorer is not None:
            explorer.release()
        # A press the host took is its own with its release: agy never gets a release of no press of its.
        if not pressed and button in (0, 1, 2) and getattr(self, 'took', False):
            self.took = False
            return
        if pressed and button in (0, 1, 2):
            self.took = not (y <= self.agy_rows() and self.menu is None and x <= self.agy_cols())
        if explorer is not None and y <= self.agy_rows() and x > self.agy_cols() and self.menu is None:
            # Over the explorer's panel: presses and the wheel are its own.
            if pressed and button in (0, 2, 64, 65):
                self.explorer_did(explorer.click(x, y, button, ctrl))
            return
        if explorer is not None and explorer.focused and pressed and button == 0:
            # A click away from the panel gives the keys back to agy.
            explorer.focused = False
            self.draw_explorer()
        if y > self.agy_rows():
            if y != self.bar_row():
                # The status line and the notices' row: nothing to press there.
                return
            # Only a left press is a click; moves and wheels over the bar go nowhere.
            if pressed and button == 0:
                one = hit(self.placed, x)
                if one is not None:
                    self.press(one)
            return
        if self.menu is not None:
            # Over agy while a menu is open: a click on a row does its work, a click away closes it.
            if pressed and button == 0:
                where = self.menu.hit(x, y)
                if where == 'outside':
                    # A click away closes the menu and is done where it fell: on agy, on the explorer.
                    self.close_menu()
                    return self.mouse(whole, x, y, pressed, raw)
                if where == 'close':
                    self.close_menu()
                elif isinstance(where, tuple):
                    threading.Thread(target=where[1], daemon=True).start()
                elif where is not None:
                    self.menu_pick(where)
            return
        if pressed and button == 0 and self.attached:
            found = self.mirror.attached()
            if found and y == found[1] and found[2] - 3 <= x <= found[3]:
                # agy's `🖼 2 media attached`: the images it holds, in the popup of images.
                self.took = True
                threading.Thread(target=self.open_attached, daemon=True).start()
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

    def command(self, key, text):
        """A slash command, typed in agy's prompt and sent once agy shows it there whole; whether it was. Text
        the person had in the prompt is kept, the prompt emptied for the command, and the text put back once
        agy gives the prompt back (its panel closed); nothing of the person's is ever sent by a button."""
        # The person's keys wait until the command is sent or taken back: typed in between, they would be
        # cleared with it or sent with it.
        with self.holding_keys():
            if not self.free_prompt(key):
                return False
            draft = self.mirror.draft()
            if draft and not self.clear_prompt():
                self.flash(key, 'speedy: agy no dejó vaciar el prompt para %s' % text)
                return False
            self.type_keys(text)
            if not self.wait_draft(text, 2.0):
                # Not shown as typed (agy busy, a key lost): taken back, never sent.
                debug('command', 'not shown: %r' % self.mirror.draft())
                self.clear_prompt()
                if draft:
                    self.paste(draft)
                self.flash(key, 'speedy: agy no tomó %s; probá de nuevo' % text)
                return False
            # agy lists the commands that match as the text comes; an Enter before the list is up was lost.
            time.sleep(0.4)
            self.send(ENTER)
        if draft:
            threading.Thread(target=self.put_back, args=(draft, text), daemon=True).start()
        return True

    def put_back(self, kept, text, seconds=900, pause=0.1):
        """The person's text, kept while a command ran, pasted again once agy's prompt is back and empty (a
        moment in a row, its panel closed). Should the person have written something else there meanwhile, it
        goes to the history of texts (▾ of 📥) instead, and the bar says so."""
        end = time.monotonic() + seconds
        still = 0
        # After /exit (🔄, 📍) the text goes to the agy that starts next, not to the one ending.
        ending, generation = text == '/exit', getattr(self, 'generation', 0)
        while time.monotonic() < end and not self.closing.is_set():
            time.sleep(pause)
            if ending:
                ending = getattr(self, 'generation', 0) == generation
                continue
            draft = self.mirror.draft()
            if draft == '' and not self.mirror.panel_open():
                still += 1
                if still >= 3:
                    self.paste(kept)
                    return
                continue
            still = 0
            if draft and draft != text:
                break
        speedy.keep_text(kept)
        self.say('tu texto quedó en el historial de textos (▾ de 📥): el prompt ya tenía otro')

    @contextlib.contextmanager
    def holding_keys(self):
        """While a button types in agy's prompt, the keys the person types wait, and go to agy after it."""
        with self.hold_lock:
            self.holding += 1
        try:
            yield
        finally:
            with self.hold_lock:
                self.holding -= 1
                if not self.holding:
                    held, self.held = ''.join(self.held), []
                    if held:
                        self.send(held)

    def forward(self, keys):
        """The person's keys to agy, or kept for it while a button types there. The window's answers to agy's
        questions go at once: held, they would come after agy stopped waiting for them, and agy would write
        them in its prompt as typed (`6;30;9t`)."""
        answers = REPORTS.findall(keys)
        for answer in answers:
            self.answer(answer)
        rest = REPORTS.sub('', keys) if answers else keys
        if not rest:
            return
        with self.hold_lock:
            if self.holding:
                self.held.append(rest)
            else:
                self.send(rest)

    def clear_prompt(self):
        """Empties agy's prompt whatever its lines and its cursor: each round empties a line (Ctrl+K and
        Ctrl+U) and joins it with the one before (Backspace) and the one after (Delete). Whether it is empty:
        not when agy leaves the text as it was for some rounds (busy, or the copy reads it wrong)."""
        before, still = None, 0
        self.frozen = True
        try:
            for _ in range(200):
                draft = self.mirror.draft()
                if draft in ('', None):
                    return True
                still = still + 1 if draft == before else 0
                if still >= CLEAR_TRIES:
                    debug('clear', 'gave up on %r' % draft)
                    return False
                before = draft
                # A round for each line it shows, in one go: the window sees none of them (frozen).
                self.send(CLEAR_ROUND * (draft.count('\n') + 1 + cells(draft) // max(20, self.agy_cols())))
                self.wait_draft('', 0.15)
            return False
        finally:
            self.thaw()

    def thaw(self):
        """agy's rows drawn again as the copy has them, its cursor where agy left it, after a freeze."""
        time.sleep(0.05)
        with self.lock:
            self.frozen = False
            self.console.write(self.mirror.paint(1, self.agy_rows()))
            self.console.write(self.mirror.cursor_at())
            if self.menu is not None:
                self.console.write(self.menu.draw())
            self.console.write(self.panel())

    def type_keys(self, keys):
        """Keys one by one, as typed: agy drops the rest of a burst that opens its list of commands."""
        for one in KEY.findall(keys):
            self.send(one)
            time.sleep(0.02)

    def open_repo(self):
        """The page of this folder's repository, in the browser; a click on the same one right after it opened, as the
        second of a double click, opens nothing."""
        folder, now = os.getcwd(), time.monotonic()
        last, asked = getattr(self, 'repo_asked', (None, 0))
        if folder == last and now - asked < REPO_PAUSE:
            return
        mine = self.repo_asked = folder, now
        page = speedy.repo_page_in(folder)
        if page:
            speedy.open_link(page)
        else:
            # The next click asks again at once, unless a newer one, on another folder, has the pause by now.
            if self.repo_asked is mine:
                self.repo_asked = None, 0
            self.flash('branch', 'speedy: ' + ('no pude leer los remotos de este repo' if page is None
                                               else 'este repo no tiene una página web'))

    def press(self, one):
        """A button's work, away from the thread reading the keys, so they keep coming while it waits on agy.
        A menu of the host's open goes first (but the button's own, which its press closes)."""
        if self.menu is not None and self.menu.key != one.key:
            self.close_menu()
        self.flash(one.key)
        threading.Thread(target=self.act, args=(one.key,), daemon=True).start()

    def act(self, key):
        commands = {'copy': '/copy', 'model': '/model', 'effort': '/effort',
                    'compact': '/compact', 'new': '/new', 'agyconfig': '/config'}
        keys = {'send': ENTER}
        own = {'image': self.press_image, 'shot': self.take_shot, 'texts': lambda: self.open_menu('texts'), 'images': self.open_images,
               'switch': self.press_switch, 'play': self.press_play, 'clip': lambda: self.open_menu('clip'),
               'polish': self.polish, 'mic': self.press_mic, 'mics': lambda: self.open_menu('mics'),
               'socials': lambda: self.open_menu('socials'), 'voice': lambda: self.open_menu('voice'),
               'more': lambda: self.open_menu('more'), 'closeall': self.close_all, 'place': self.toggle_explorer,
               'branch': self.open_repo, 'settings': lambda: self.open_menu('settings'),
               'mode': lambda: self.open_menu('mode'), 'focus': lambda: self.open_menu('focus'),
               'sessions': self.press_sessions}
        if key in own:
            own[key]()
        elif key in commands:
            self.command(key, commands[key])
        elif key in keys:
            # agy's keys go to its prompt, never to a list of agy's (Enter there would pick a row).
            if self.free_prompt(key):
                self.send(keys[key])
        elif key == 'paste':
            text = clipboard_text()
            if text and self.prompt_ready(key):
                self.paste(text)
        elif key == 'clear':
            if self.free_prompt(key) and not self.clear_prompt():
                self.flash(key, 'speedy: agy no dejó borrar el prompt')
        elif key in ('reload', 'exit'):
            # /exit ends agy; 🔄 then starts it again on the same conversation.
            self.restart = key == 'reload'
            if not self.command(key, '/exit'):
                self.restart = False

    # -- What the buttons do apart from agy's keys

    def prompt_ready(self, key=None):
        """Whether agy's prompt is there to take a paste, its panels closed; else the bar says why."""
        return self.free_prompt(key)

    def free_prompt(self, key=None):
        """agy's prompt back for a button, as the person would get it: Esc closes each list or panel of agy's
        open over it, one at a time. A question of agy's that waits on the person (a permission) is left
        for them. Whether the prompt is there; else the bar says why."""
        for pressed in range(PANEL_ESCAPES + 1):
            if self.mirror.draft() is not None and not self.mirror.panel_open():
                return True
            if self.mirror.asking():
                self.flash(key, 'speedy: agy espera tu respuesta; contestala y probá de nuevo')
                return False
            if pressed == PANEL_ESCAPES:
                break
            self.send(ESC)
            end = time.monotonic() + PANEL_WAIT
            while time.monotonic() < end and (self.mirror.draft() is None or self.mirror.panel_open()):
                time.sleep(0.05)
        self.flash(key, 'speedy: agy no cerró su panel con Esc')
        return False

    def paste(self, text):
        """`text` into agy's prompt where its cursor is, as a paste: its lines stay lines, nothing is sent."""
        self.send(bracketed(text))

    def sign(self):
        """What the popups sign their bottom line with: agy, this folder and its branch (read once)."""
        if self.signed is None:
            self.signed = speedy.sign_env(os.getcwd())
        return self.signed

    def voice_changed(self):
        self.refresh()
        if self.menu is not None and self.menu.key == 'clip':
            self.show_menu()

    # The menus

    def open_menu(self, key):
        """▾ of the texts or 📎: its menu over agy's last rows; pressed again, it closes."""
        if self.menu is not None and self.menu.key == key:
            self.close_menu()
            return
        self.close_menu()
        if key == 'mics':
            self.menu = Menu('mics', '🎙️ Micrófonos', MICS_COLOR, self.mic_rows)
            threading.Thread(target=self.load_mics, daemon=True).start()
        elif key == 'socials':
            self.socials = speedy.linked_accounts(speedy.claude_settings().get('socials') or {})
            self.menu = Menu('socials', 'Redes', SOCIALS_COLOR, self.social_rows)
        elif key == 'voice':
            self.voice_tab, self.voice_page = self.voice[0], 0
            self.voice_gender = self.gender_of(self.voice[1])
            self.menu = Menu('voice', self.voice_title(), self.language_color(self.voice[0]), self.voice_rows)
            if self.voices is None:
                threading.Thread(target=self.load_voices, daemon=True).start()
        elif key == 'more':
            self.menu = Menu('more', 'Más', GRAY, self.more_rows)
        elif key == 'mode':
            self.menu = Menu('mode', 'Modo de Permisos', MODE_COLOR, self.mode_rows, wide=True)
        elif key == 'focus':
            self.menu = Menu('focus', 'Modo Foco', FOCUS_COLOR, self.focus_rows, wide=True)
        elif key == 'settings':
            self.menu = Menu('settings', '⚙️ Configuración de speedy', '#4dabf7', self.settings_rows, wide=True)
            if self.settings_tab == 'setup':
                self.start_checks()
        elif key == 'sessions':
            self.menu = Menu('sessions', 'Historial de Chats', SESSIONS_COLOR, self.sessions_rows)
        elif key == 'texts':
            self.menu = Menu('texts', 'Historial De Textos', TEXTS_COLOR, self.texts_rows)
        else:
            self.commits_open = False
            self.menu = Menu('clip', '📎 Historial de Audios', CLIPS_COLOR, self.clip_rows)
        self.show_menu()

    def show_menu(self, key=None):
        """Draws the open menu again (only when it is `key`'s, if given), its rows read anew; agy's rows it no
        longer covers come back."""
        menu = self.menu
        if menu is None or key is not None and menu.key != key:
            return
        with self.lock:
            was = menu.top
            menu.lay_out(self.agy_rows(), self.agy_cols(), self.icons())
            if was and was < menu.top:
                self.console.write(self.mirror.paint(was, menu.top - 1))
            self.console.write(menu.draw())

    def close_menu(self):
        if self.menu is not None and self.menu.key == 'voice':
            self.sampler.stop()
        with self.lock:
            menu, self.menu = self.menu, None
            if menu is not None and menu.key == 'settings':
                self.stop_editing()
            if menu is not None and menu.top:
                self.console.write(self.mirror.paint(menu.top, menu.bottom))

    def menu_pick(self, index):
        menu = self.menu
        if menu is None or not (0 <= index < len(menu.rows)) or menu.rows[index].action is None:
            return
        menu.selected = index
        self.show_menu()
        threading.Thread(target=menu.rows[index].action, daemon=True).start()

    def menu_keys(self, text):
        """Keys while a menu is open: ↑ ↓ mark a row, Enter does it, Esc closes; any other closes it and goes to agy."""
        for key in KEY.findall(text):
            menu = self.menu
            if menu is None:
                self.forward(key)
            elif key in ('\x1b[I', '\x1b[O') or REPORT.fullmatch(key):
                # The window taking or losing the focus, or answering agy (where its cursor is, after a
                # resize): agy's, and the menu stays.
                self.forward(key)
            elif self.editing and menu.key == 'settings':
                self.edit_key(key)
            elif key == '\x1b':
                self.close_menu()
            elif key in ('\x1b[A', '\x1bOA', '\x1b[B', '\x1bOB'):
                menu.move(-1 if key[-1] == 'A' else 1)
                self.show_menu()
            elif key == '\r':
                if menu.selected is not None:
                    self.menu_pick(menu.selected)
            else:
                self.close_menu()
                self.forward(key)

    def press_sessions(self):
        """☰: the conversations of the project worked in, as Claude Code's speedy lists them; agy's own list, of
        every folder, when they cannot be read. An agy with a panel open gives its prompt back first."""
        if self.menu is not None and self.menu.key == 'sessions':
            self.close_menu()
            return
        self.chats = speedy.list_conversations(speedy.folder_worked_in(), state_dir())
        if self.chats is None:
            self.command('sessions', '/resume')
        else:
            self.open_menu('sessions')

    def sessions_rows(self, width):
        """The project's conversations, newest first, as many as fit: the one open marked, each with when it last
        changed; a click goes back to one. Last, agy's own list, of every folder."""
        now = self.conversation or self.log.state.get('conversation')
        rows = []
        # The frame's two rows and the last one apart.
        for one in self.chats[:max(1, self.agy_rows() - 3)]:
            is_open = one['id'] == now
            stamp = time.strftime(' %d/%m %H:%M', time.localtime(one['updated']))
            rows.append(Row([(' ● ' if is_open else ' ○ ', GREEN if is_open else MUTED, True),
                             (fit(one['title'], max(10, width - 3 - cells(stamp))), '#e9ecef', is_open),
                             (stamp, SESSIONS_COLOR, False)],
                            lambda conversation=one['id'], is_open=is_open: self.open_chat(conversation, is_open)))
        if not rows:
            rows.append(Row([(text_line('Todavía no hay chats de este proyecto.', width), MUTED, False)]))
        rows.append(Row([(' Ver los de todas las carpetas (/resume) ', MUTED, False)], lambda: self.open_chat('', False)))
        return rows

    def open_chat(self, conversation, is_open):
        """Goes back to a conversation, as the person typing /resume with its id (agy's own list, with none); the
        one open stays."""
        self.close_menu()
        if not is_open:
            self.command('sessions', ('/resume %s' % conversation).strip())

    def texts_rows(self, width):
        """The texts copied, newest first: number, when, lines, and the text on one line; 🗑 forgets them."""
        texts = speedy.read_history()['texts']
        if not texts:
            return [Row([(text_line('Todavía no copiaste ningún texto.', width), MUTED, False)])]
        metas = [speedy.copied_meta(one.get('text', ''), one.get('at', '')) for one in texts]
        meta_width = max(cells(meta) for meta in metas)
        room = max(10, width - 2 - 3 - meta_width)
        rows = []
        for index, (one, meta) in enumerate(zip(texts, metas)):
            text = one.get('text', '')
            rows.append(Row([(speedy.copied_number(index), TEXTS_COLOR, True),
                             (' %s  ' % (meta + ' ' * (meta_width - cells(meta))), MUTED, False),
                             (text_line(text, room), '#e9ecef', False)],
                            lambda text=text: self.paste_copied(text)))
        rows.append(Row([]))
        rows.append(Row([(TRASH, '#ff6b6b', True, True)], self.clear_texts))
        return rows

    # -- 🎙 Dictation, as Claude Code's speedy dictates

    def press_mic(self):
        """🎙: starts dictating, the narration paused (the microphone would hear it); pressed again, stops."""
        if self.dictation.state != 'off':
            self.dictation.stop()
            return
        if self.narrator.state == 'playing':
            self.narrator.pause()
        self.dictation.start(speedy.voice_now()[0], self.settings.mic)

    def dictated(self, words):
        """Words the model wrote, into agy's prompt as they come: listen.py sets their spaces, but none is
        put at the prompt's start or after one there."""
        draft = self.mirror.draft()
        self.paste(words.lstrip() if not draft or draft[-1].isspace() else words)

    def heard_now(self, number, text):
        """The words of phrase `number` still guessed at (None once written), over agy's last row."""
        if text is None:
            self.heard.pop(number, None)
        else:
            self.heard[number] = text
        with self.lock:
            if self.menu is not None:
                return
            if self.heard:
                self.console.write(self.heard_line())
            else:
                row = self.agy_rows()
                self.console.write(self.mirror.paint(row, row))

    def heard_line(self):
        """Draws what dictation still guesses at on agy's last row, as Claude Code's speedy shows it above
        the prompt."""
        text = ' '.join(self.heard[number] for number in sorted(self.heard))
        line = '🎙️ ' + text_line(text, max(10, self.agy_cols() - 7))
        return '\x1b7\x1b[%d;1H\x1b[0m%s %s\x1b[3m%s\x1b[0m\x1b8' % (
            self.agy_rows(), ' ' * self.agy_cols() + '\x1b[%d;1H' % (self.agy_rows()),
            hex_color(MICS_COLOR), line)

    def load_mics(self):
        self.mics = speedy.list_mics()
        if self.menu is not None and self.menu.key == 'mics':
            self.show_menu()

    def mic_rows(self, width):
        """▾ of 🎙: the system's default, then each microphone connected; the one in use marked."""
        if self.mics is None:
            return [Row([('Buscando micrófonos…', MUTED, False)])]
        picked = self.settings.mic
        chosen = picked if picked in self.mics else ''
        rows = []
        for name in [''] + self.mics:
            mark = '●' if name == chosen else '○'
            label = speedy.mic_name(name) if name else 'Predeterminado de Windows'
            rows.append(Row([(' %s %s ' % (mark, text_line(label, width - 4)), MICS_COLOR, name == chosen)],
                            lambda name=name: self.pick_mic(name)))
        return rows

    def pick_mic(self, name):
        """Saves the microphone picked; while dictating, the capture goes on with it at once, as the red 🎙 says."""
        changed = name != self.settings.mic
        self.settings.mic = name
        if changed and self.dictation.state != 'off':
            self.dictation.restart(speedy.voice_now()[0], name)
        self.close_menu()
        self.say('dicto con %s' % (speedy.mic_name(name) if name else 'el micrófono predeterminado de Windows'))

    # -- The explorer, as Claude Code's speedy has it, in a panel at the right of agy

    def exploring(self):
        return getattr(self, 'explorer', None) is not None

    def agy_cols(self):
        """The columns agy has: the window's, but the explorer's when its panel is open."""
        if getattr(self, 'explorer', None) is None:
            return self.cols
        return max(20, self.cols - explorer_module().panel_width(self.cols))

    def panel(self):
        """The text that draws the explorer's panel ('' while closed); called with the lock held."""
        explorer = self.explorer
        if explorer is None:
            return ''
        left = self.agy_cols() + 1
        width = self.cols - left + 1
        explorer.icons = self.icons()
        settings = getattr(self, 'settings', None)
        explorer.labels, explorer.tip_case = getattr(settings, 'labels', True), label_case
        # As Claude Code's explorer: down to agy's prompt, whose box goes on under it to the window's edge, so
        # the prompt, the status line and the bar read as wide as the window.
        box = self.boxed = self.mirror.prompt_box() if getattr(self, 'mirror', None) is not None else None
        height = self.agy_rows() if box is None else max(1, box[0] - 1)
        out = [explorer.draw(left, height, width)]
        if box is not None:
            top, rules, color = box
            rule = '%s%s\x1b[0m' % (hex_color('#' + color) if color else '\x1b[2m', RULE * width)
            out.append('\x1b7' + ''.join('\x1b[%d;%dH\x1b[0m%s' % (row, left, rule if row in rules else ' ' * width)
                                          for row in range(top, self.agy_rows() + 1)) + '\x1b8')
        return ''.join(out)

    def new_explorer(self, folder):
        """The explorer on `folder`: it draws again through the host and tells it what it says."""
        return explorer_module().Explorer(folder, self.draw_explorer, self.say)

    def open_explorer(self):
        """The explorer is open from the session's start, as Claude Code's is: agy starts narrowed to the rest."""
        explorer = self.new_explorer(os.getcwd())
        with self.lock:
            self.explorer = explorer
            self.fit_agy()

    def draw_explorer(self):
        with self.lock:
            self.console.write(self.panel())

    def toggle_explorer(self):
        """The folder on the bar: the explorer opens at the right, agy narrowed to the rest; pressed again, closes."""
        if self.explorer is not None:
            self.close_explorer()
            return
        self.close_menu()
        explorer = self.new_explorer(os.getcwd())
        with self.lock:
            self.explorer = explorer
            self.fit_agy()
            self.redraw()
            self.console.write(self.panel())

    def close_explorer(self):
        explorer = self.explorer
        if explorer is None:
            return
        explorer.close()
        with self.lock:
            left = self.agy_cols() + 1
            self.explorer = None
            # The panel's cells cleared; agy, as wide as the window again, draws itself over them.
            self.console.write('\x1b7\x1b[0m' + ''.join('\x1b[%d;%dH\x1b[K' % (row, left)
                                                         for row in range(1, self.agy_rows() + 1)) + '\x1b8')
            self.fit_agy()
            self.redraw()

    def fit_agy(self):
        """agy's screen and its copy to the columns it has now; called with the lock held."""
        if self.pty is not None:
            try:
                self.pty.setwinsize(self.agy_rows(), self.agy_cols())
            except (OSError, EOFError):
                pass
        self.mirror.resize(self.agy_rows(), self.agy_cols())

    def explorer_keys(self, text):
        explorer = self.explorer
        for key in KEY.findall(text):
            if (explorer is None or not (explorer.focused or explorer.menu is not None)
                    or key in ('\x1b[I', '\x1b[O') or REPORT.fullmatch(key)):
                self.forward(key)
                continue
            action = explorer.key(key)
            if action and action[0] == 'agy':
                # A key while a menu is open that is not Esc: agy's.
                self.forward(key)
            else:
                self.explorer_did(action)
        self.draw_explorer()

    def explorer_did(self, action):
        """What the explorer asks of the host: a file to view, its row menu, its folder in Windows' Explorer..."""
        if action:
            debug('explorer', repr(action))
            what, args = action[0], action[1:]
            work = {'view': self.view_file, 'run': self.explorer_tool, 'reveal': self.reveal,
                    'close': self.close_explorer, 'mention': self.mention, 'path': self.give_path,
                    'workspace': self.change_workspace, 'info': lambda path: self.show_info(path),
                    'insert': self.insert_text, 'say': self.say}.get(what)
            if work is not None:
                threading.Thread(target=work, args=args, daemon=True).start()
        self.draw_explorer()

    def explorer_tool(self, key, path):
        """A tool of a row's menu, pressed: it is done here, off the input thread (it can wait for a dialog)."""
        explorer = self.explorer
        if explorer is not None:
            self.explorer_did(explorer.run_tool(key, path))

    def end_other_sounds(self):
        """A reading asked for takes the place of a voice's sample, and of a sound or a video opened."""
        self.sampler.stop()
        if self.viewer_sounds:
            speedy.kill(self.viewer)

    def viewer_heard(self, sounds):
        """Whether the file opened is one that sounds, and has not come to its end."""
        was, self.viewer_sounds = self.viewer_sounds, sounds
        if sounds and not was:
            self.sampler.stop()
            self.narrator.stop()
        elif not sounds:
            self.narrator.read_waiting()

    def view_file(self, path, among=None, over=None):
        """A file of the explorer in the viewer popup (view_file.ps1), the one before it closed: its arrows go
        through the others of its kind in its folder (or those the filter found); Copiar puts text or a picture
        in agy's prompt, Info shows what is known of it. An arrow to a file of another kind opens it in a popup of
        that kind, which takes the place of the one before (`over`): that one stays up until this one is."""
        # Let go of before it ends: its end says nothing of the voice, which the file opened now has.
        before, self.viewer = self.viewer, None
        if before is not over:
            speedy.kill(before)
        # A file of another machine is shown as the copy of it fetched here, among none of its folder's.
        remote = explorer_module().is_remote(path)
        local = path
        if remote:
            local = self.explorer.fetch(path) if self.explorer is not None else ''
            if not local:
                self.viewer_heard(False)
                return
            among = None
        env = dict(self.sign(), SPEEDY_FILE=local, SPEEDY_IMAGE=local, SPEEDY_PYTHON=speedy.python(),
                   SPEEDY_VOICE=self.voice[1], SPEEDY_SPEED=str(speedy.SPEED), SPEEDY_HAS_INFO='1')
        if not remote:
            env['SPEEDY_SIBLINGS'] = '1'
        if among:
            env['SPEEDY_AMONG'] = base64.b64encode('\n'.join(os.path.basename(one) for one in among).encode('utf-8')).decode('ascii')
        try:
            process = self.viewer = speedy.spawn(speedy.script('view_file.ps1'), env)
        except OSError as error:
            speedy.kill(over)
            self.viewer_heard(False)
            self.say('no pude abrir %s: %s' % (os.path.basename(path), error))
            return
        self.viewer_heard(explorer_module().is_played(local))
        showing = path
        for line in speedy.lines_of(process):
            word, _, value = line.strip().partition(' ')
            if word != '.':
                debug('viewer', line)
            if word == 'shown' and over is not None:
                speedy.kill(over)
                over = None
            if word in ('shown', 'viewing', 'next'):
                shown = speedy.from_base64(value) if value else path
                if shown and not remote:
                    showing = shown
                    if self.explorer is not None:
                        self.explorer.mark_viewed(shown)
                        self.draw_explorer()
                if word == 'next' and value and self.viewer is process:
                    threading.Thread(target=self.view_file, args=(shown, among, process), daemon=True).start()
            elif word == 'media':
                if self.viewer is process:
                    self.viewer_heard(value != 'ended')
            elif word == 'copied':
                text = speedy.from_base64(value)
                if text and self.prompt_ready():
                    self.paste(text)
            elif word == 'attach':
                shown = speedy.from_base64(value)
                if shown:
                    self.mention(shown)
            elif word == 'info':
                shown = speedy.from_base64(value)
                if shown:
                    # Another machine's file: the file there, not its copy here.
                    threading.Thread(target=self.show_info, args=(path if remote else shown,), daemon=True).start()
        # Never up: the one it was to take the place of goes too.
        speedy.kill(over)
        if self.viewer is process:
            self.viewer = None
            self.viewer_heard(False)
        # The popup closed: its file is no more the one looked at, and the folder it is in is the row selected.
        if self.explorer is not None and self.viewer is None:
            self.explorer.unmark_viewed(showing)

    def reveal(self, folder):
        speedy.run(speedy.script('open_folder.ps1'), {'SPEEDY_FOLDER': folder}, timeout=20)

    def mention(self, path):
        """A file into agy's prompt as agy names one: `@` and its path."""
        if self.prompt_ready():
            self.paste('@%s ' % path)
            self.say('%s está en el prompt' % os.path.basename(path.rstrip('\\/')))

    def insert_text(self, text, note):
        """A text into agy's prompt, and what it says of it."""
        if self.prompt_ready():
            self.paste(text)
        self.say(note)

    def give_path(self, path):
        copied = speedy.put_text(path)
        if self.prompt_ready():
            self.paste(path)
        self.say('la ruta %s está en el prompt%s' % (path, ' y en el portapapeles' if copied else ''))

    def change_workspace(self, folder, keep=None):
        """📍: agy starts again in `folder`, the explorer following it. With a conversation under way it asks, as
        Claude Code's 📍 does, whether to go on with it there (`keep`) or start a new one; with none, a new one."""
        if not os.path.isdir(folder):
            return
        conversation = self.conversation or self.log.state.get('conversation')
        if keep is None and conversation:
            self.workspace_to = folder
            self.close_menu()
            self.menu = Menu('workspace', '📍 Trabajar en', '#51cf66', self.workspace_rows)
            self.show_menu()
            return
        # Only a conversation left behind (Nuevo Chat) worked in the folder before; the one followed is in the new.
        self.moved_from = None if keep else os.getcwd()
        os.chdir(folder)
        self.signed = None
        self.fresh = not keep
        if keep and speedy.record_folder(state_dir(), conversation, os.getcwd()):
            self.known = getattr(self, 'known', set()) | {conversation}
        if self.explorer is not None:
            self.explorer.close()
            self.explorer = self.new_explorer(folder)
        self.restart = True
        if not self.command('reload', '/exit'):
            self.restart = self.fresh = False

    def workspace_rows(self, width):
        """📍's question, as Claude Code's: its two buttons, Nuevo Chat (a new conversation in the folder) and Seguir
        esta (this one goes on there)."""
        folder = getattr(self, 'workspace_to', '')
        return [Row([(text_line(' Trabajar en: %s' % folder, width), '#e9ecef', False)]),
                Row([(' Nuevo Chat ', '#51cf66', True)], lambda: self.pick_workspace(False)),
                Row([(' Seguir esta ', '#74c0fc', True)], lambda: self.pick_workspace(True))]

    def pick_workspace(self, keep):
        folder, self.workspace_to = getattr(self, 'workspace_to', ''), ''
        self.close_menu()
        if folder:
            self.change_workspace(folder, keep)

    # -- Redes, as Claude Code's speedy has them

    def social_rows(self, width):
        """Each account kept: its badge, its network and its user name, in as many columns as fit (three at
        most); a click opens its profile in the browser."""
        if not self.socials:
            return [Row([(text_line('Todavía no hay redes: cargalas en Claude Code, ⚙️ → Redes Sociales.', width),
                          MUTED, False)])]
        badge, name, user = 5, 11, 26
        cell = badge + name + user
        columns = max(1, min(3, (width + 2) // (cell + 2)))
        rows = []
        for first in range(0, len(self.socials), columns):
            parts, actions = [], {}
            for number, (label, network, color, who, link) in enumerate(self.socials[first:first + columns]):
                if number:
                    parts.append(('  ', None, False))
                actions[len(parts)] = lambda link=link: self.open_social(link)
                parts.append(((' %s' % label).ljust(badge) + network.ljust(name), color, True))
                actions[len(parts)] = lambda link=link: self.open_social(link)
                parts.append((fit(who, user), '#e9ecef', False))
            rows.append(Row(parts, actions=actions))
        return rows

    def open_social(self, link):
        self.close_menu()
        speedy.open_link(link)

    # -- 🗣 The voice menu, as Claude Code's speedy has it

    @staticmethod
    def language_color(code):
        return next((color for one, _, color in speedy.VOICE_LANGUAGES if one == code), GRAY)

    @staticmethod
    def language_name(code):
        return next((name for one, name, _ in speedy.VOICE_LANGUAGES if one == code), code)

    def voice_title(self):
        """` Voz: Tomas (Español - Argentina)`: the voice narrating, its language and its country."""
        lang, ident = self.voice
        voice = speedy.voice_of(ident, 'Female')
        if voice is None:
            return 'Voz'
        return 'Voz: %s (%s - %s)' % (voice['name'], self.language_name(lang), voice['country'])

    def gender_of(self, ident):
        """The gender of a voice, as edge-tts lists it (women's until the voices are read)."""
        return next((one['gender'] for one in self.voices or [] if one['value'] == ident), self.voice_gender)

    def load_voices(self):
        picks = self.settings.picks
        found = speedy.load_voices(tuple(value for key, value in picks.items() if key != 'active'))
        self.voices = found or None
        if not found:
            self.say('no pude leer las voces de Microsoft (edge-tts)')
        else:
            # The menu opens on the gender of the voice in use, as its tab is its language.
            self.voice_gender = self.gender_of(self.voice[1])
        self.show_menu('voice')

    def voice_rows(self, width):
        """The language tabs (▶ the one narrated in), the gender switch with its counts, the pager, then the
        voices of the tab: ▶ sounds a voice's sample, its name picks it; the one in use filled in green."""
        tab, gender = self.voice_tab or self.voice[0], self.voice_gender
        rows = []
        # The tabs, in as many rows as they take.
        parts, actions, used = [], {}, 0
        for code, name, color in speedy.VOICE_LANGUAGES:
            label = ' %s%s ' % (name, ' ▶' if code == self.voice[0] else '')
            if used + cells(label) > width and parts:
                rows.append(Row(parts, actions=actions))
                parts, actions, used = [], {}, 0
            actions[len(parts)] = lambda code=code: self.voice_view(tab=code)
            parts.append((label, '#000000' if code == tab else color, True, False, color if code == tab else None))
            used += cells(label)
        rows.append(Row(parts, actions=actions))
        if self.voices is None:
            rows.append(Row([('Cargando voces…', MUTED, False)]))
            return rows
        mine = [one for one in self.voices if one['lang'] == tab]
        counts = {kind: sum(1 for one in mine if one['gender'] == kind) for kind in ('Female', 'Male')}
        shown = [one for one in mine if one['gender'] == gender]
        columns = max(1, min(4, width // 30))
        per_page = columns * 8
        pages = max(1, -(-len(shown) // per_page))
        page = min(self.voice_page, pages - 1)
        switch = Row([], actions={})
        for kind, sign, color in (('Female', '♀\ufe0e Mujeres', '#f783ac'), ('Male', '♂\ufe0e Hombres', '#74c0fc')):
            switch.actions[len(switch.parts)] = lambda kind=kind: self.voice_view(gender=kind)
            switch.parts.append((' %s  %d ' % (sign, counts[kind]), '#000000' if kind == gender else color, True, False,
                                 color if kind == gender else None))
            switch.parts.append(('  ', None, False))
        if pages > 1:
            switch.actions[len(switch.parts)] = lambda: self.voice_view(page=(page - 1) % pages)
            switch.parts.append((' ◀ ', GRAY, True))
            switch.parts.append(('%d/%d' % (page + 1, pages), MUTED, False))
            switch.actions[len(switch.parts)] = lambda: self.voice_view(page=(page + 1) % pages)
            switch.parts.append((' ▶ ', GRAY, True))
        rows.append(switch)
        rows.append(Row([]))
        picked = self.settings.picks.get(tab, '')
        cell = width // columns
        chunk = shown[page * per_page:(page + 1) * per_page]
        for first in range(0, len(chunk), columns):
            row = Row([], actions={})
            for voice in chunk[first:first + columns]:
                sounding = self.sampler.voice == voice['value']
                row.actions[len(row.parts)] = lambda voice=voice: self.sampler.press(voice)
                row.parts.append((' ⏸︎ ' if sounding else ' ▶ ', '#ffd43b' if sounding else GREEN, True, True))
                mark = '●' if voice['value'] == picked else '♪'
                text = ' %s %s  %s%s' % (mark, voice['name'], voice['country'], ' ' + voice['tag'] if voice['tag'] else '')
                row.actions[len(row.parts)] = lambda voice=voice: self.pick_voice(voice)
                chosen = voice['value'] == picked
                text = text if cells(text) <= cell - 4 else text_line(text, cell - 4)
                row.parts.append((text + ' ' * max(0, cell - 4 - cells(text)), '#ffffff' if chosen else '#e9ecef', chosen, False,
                                  '#2b8a3e' if chosen else None))
            rows.append(row)
        if not chunk:
            rows.append(Row([('No hay voces de este idioma.', MUTED, False)]))
        return rows

    def voice_view(self, tab=None, gender=None, page=None):
        if tab is not None:
            self.voice_tab, self.voice_page = tab, 0
        if gender is not None:
            self.voice_gender, self.voice_page = gender, 0
        if page is not None:
            self.voice_page = page
        self.show_menu('voice')

    def pick_voice(self, voice):
        """A voice picked: the one of its language, and its language the one narrated in."""
        picks = dict(self.settings.picks)
        picks[voice['lang']] = voice['value']
        picks['active'] = voice['lang']
        self.settings.picks = picks
        self.voice = (voice['lang'], voice['value'])
        self.close_menu()
        self.say('el narrador ahora habla en %s, con %s · %s' % (self.language_name(voice['lang']), voice['name'],
                                                                 voice['country']))

    # -- The images attached to agy's prompt

    def follow_attached(self):
        """Keeps the list of images attached as agy counts them: one more counted is the file the host pasted,
        else the image last copied (what a paste of the clipboard took); fewer, the last ones go; none, all
        (the prompt was sent or emptied). Each new one is told, by its name."""
        found = self.mirror.attached()
        count = found[0] if found else 0
        if count < len(self.attached):
            self.attached = self.attached[:count]
            if not count:
                self.attaching = []
            return
        while len(self.attached) < count:
            path = self.attaching.pop(0) if self.attaching else self.newest_image()
            if not path:
                break
            self.attached.append(path)
            self.say('adjunté la imagen %d: %s · un clic en «media attached» las muestra' % (
                len(self.attached), self.image_name(path)))

    @staticmethod
    def newest_image():
        """The file of the image last copied, the one a paste of the clipboard attaches."""
        images = speedy.read_history()['images']
        if not images:
            return ''
        path = os.path.normpath(os.path.join(speedy.CLIPBOARD_DIR, images[0].get('file', '')))
        return path if os.path.exists(path) else ''

    @staticmethod
    def image_name(path):
        """How an image attached is named: a capture by its file, an image copied by its size and when."""
        for one in speedy.read_history()['images']:
            if os.path.normpath(os.path.join(speedy.CLIPBOARD_DIR, one.get('file', ''))) == os.path.normpath(path):
                return 'imagen copiada a las %s · %s×%s' % (one.get('at', '')[11:16], one.get('width', '?'),
                                                          one.get('height', '?'))
        return os.path.basename(path)

    def attached_folder(self):
        """A folder that holds the images attached as a history of their own (history.json and images/), so
        the popup of the images copied shows them: number 1 the first one attached."""
        folder = os.path.join(state_dir(), 'attached-%d' % os.getpid())
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(os.path.join(folder, 'images'))
        known = {os.path.normpath(os.path.join(speedy.CLIPBOARD_DIR, one.get('file', ''))): one
                 for one in speedy.read_history()['images']}
        images = []
        for number, path in enumerate(self.attached, 1):
            name = 'images/%d%s' % (number, os.path.splitext(path)[1] or '.png')
            try:
                shutil.copyfile(path, os.path.join(folder, name))
            except OSError:
                continue
            one = known.get(os.path.normpath(path), {})
            at = one.get('at') or time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(path)))
            images.append({'id': number, 'file': name, 'at': at})
        with open(os.path.join(folder, 'history.json'), 'w', encoding='utf-8') as file:
            json.dump({'next': len(self.attached) + 1, 'texts': [], 'images': images}, file)
        return folder, [one['id'] for one in images]

    def open_attached(self):
        """A click on agy's `media attached`: the images attached, in the popup of images (copies.ps1), each
        checked. A card pressed shows it in the viewer; its ⓘ, what it is."""
        if self.copies is not None and self.copies.poll() is None:
            speedy.kill(self.copies)
            self.copies = None
        folder, numbers = self.attached_folder()
        if not numbers:
            self.say('no encuentro los archivos de las imágenes adjuntas')
            return
        env = dict(self.sign(), SPEEDY_COPIES=folder, SPEEDY_CHECKED=','.join(map(str, numbers)),
                   SPEEDY_TITLE='Imágenes Adjuntas')
        try:
            process = speedy.spawn(speedy.script('copies.ps1'), env)
        except OSError as error:
            self.say('no pude mostrar las imágenes adjuntas: %s' % error)
            return
        self.copies = process
        try:
            for line in speedy.lines_of(process):
                word, _, value = line.strip().partition(' ')
                path = self.attached[int(value) - 1] if value.isdigit() and 0 < int(value) <= len(self.attached) else ''
                if word == 'pick' and path:
                    threading.Thread(target=self.view_file, args=(path,), daemon=True).start()
                elif word == 'info' and path:
                    threading.Thread(target=self.show_info, args=(path,), daemon=True).start()
                elif word in ('unpaste', 'delete', 'clear'):
                    self.say('agy no deja sacar del prompt una imagen ya adjunta; 🗑 borra el prompt entero')
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    # -- ⚙ speedy's own settings, as Claude Code's ⚙ has them (register.tsx: settingsMenu)

    # The tabs: key, name, color, the short name where the menu is narrow.
    SETTINGS_TABS = [('setup', 'Instalación', '#51cf66', 'Instalar'), ('bar', 'Barra de Estado', '#4dabf7', 'Barra'),
                     ('socials', 'Redes Sociales', '#f783ac', 'Redes'), ('agy', 'agy', MODEL_COLOR, 'agy')]
    LEVELS = [('contextYellow', 'Contexto usado · amarillo desde', ''), ('contextRed', 'Contexto usado · rojo desde',
                                                                         '⚠  compactar, y el aviso'),
              ('limitYellow', 'Límite usado · amarillo desde', ''), ('limitRed', 'Límite usado · rojo desde',
                                                                     '⚠  y el aviso')]
    # The tab open, the account whose user name is being typed ('' when none) with what is typed, and the page of
    # accounts shown.
    settings_tab = 'bar'
    editing = ''
    edit_value = ''
    social_page = 0

    def setup_state(self):
        """What the Instalación tab shows: each step's check, the log, and whether the setup (or its checks) runs."""
        return self.__dict__.setdefault('setup', {'checks': {}, 'log': [], 'running': False, 'checking': False,
                                                  'asked': None})

    def settings_rows(self, width):
        """The tabs, then the open one: the setup, the bar (status line, icons, labels, notices, font, colors,
        priority), the networks, agy's own."""
        inside = max(20, width)
        narrow = inside < SOCIAL_PLUS_WIDTH + SOCIAL_BADGE_WIDTH + SOCIAL_NAME_WIDTH + SOCIAL_FIELD_WIDTH + MIN_LINK_WIDTH
        open_tab = self.settings_tab
        pager = []
        if open_tab == 'setup':
            body = self.setup_rows(inside, narrow)
        elif open_tab == 'bar':
            body = self.bar_rows(inside, narrow)
        elif open_tab == 'socials':
            body, pager = self.accounts_table(inside)
        else:
            row = Row([(' 🔧 Configuración de agy ', '#000000', True, True, MODEL_COLOR)], actions={})
            row.actions[0] = self.open_agy_config
            body = [row, Row([(text_line('  Abre /config de agy: sus propias opciones. También con 🔧 en la barra.',
                                         inside), MUTED, False)]), Row([]),
                    Row([('Claude Desktop · su terminal', '#ffa94d', True)])]
            for index, line in enumerate(DESKTOP_FONT_LINES):
                if index != 1:
                    body.append(Row([(text_line(line, inside), MUTED, False)]))
                    continue
                # The name and Copiar after it copy the name; where the line is too long, they go under the rest.
                name = [(DESKTOP_FONT, '#ffa94d', True), (' ', None, False), (' Copiar ', '#000000', True, False, '#51cf66')]
                lead = [(DESKTOP_FONT_WHERE, MUTED, False)]
                if cells(DESKTOP_FONT_WHERE + DESKTOP_FONT + '  Copiar ') > inside:
                    body.append(Row([(text_line(DESKTOP_FONT_WHERE.rstrip(), inside), MUTED, False)]))
                    lead = [('  ', None, False)]
                body.append(Row(lead + name, actions={1: self.copy_desktop_font, 3: self.copy_desktop_font}))
        tabs = Row([], actions={})
        for key, label, color, short in self.SETTINGS_TABS:
            tabs.actions[len(tabs.parts)] = lambda key=key: self.settings_view(key)
            tabs.parts.append((' %s%s ' % ('▸ ' if key == open_tab else '', short if narrow else label),
                               '#000000' if key == open_tab else color, True, False, color if key == open_tab else None))
            tabs.parts.append((' ' * (1 if narrow else 2), None, False))
        if pager:
            tabs.parts.append(('  ', None, False))
            for text, color, work in pager:
                if work:
                    tabs.actions[len(tabs.parts)] = work
                tabs.parts.append((text, color, True))
        return [tabs, Row([])] + body

    def settings_view(self, tab):
        self.stop_editing()
        self.settings_tab = tab
        self.show_menu('settings')
        if tab == 'setup':
            self.start_checks()

    def copy_desktop_font(self):
        """The font Claude Desktop's terminal needs, on the clipboard to paste in Desktop's settings; apart from
        the screen, as PowerShell takes a moment."""
        def put():
            if speedy.put_text(DESKTOP_FONT):
                self.say('«%s» copiado; pegalo en Claude Desktop, en Configuración → Apariencia → Code font family'
                         % DESKTOP_FONT)
            else:
                self.say('no pude copiar; el nombre es %s' % DESKTOP_FONT)
        threading.Thread(target=put, daemon=True).start()

    def open_agy_config(self):
        self.close_menu()
        self.command('agyconfig', '/config')

    # -- ⚙ → Barra de Estado

    def setting_rows(self, inside, narrow, name, tint, state, on, items, last=False):
        """A setting as a table's row: a name of 28 cells, what is in use in 27, then what changes it (`items`, see
        wrap_items), going on to the next line where the room ends; with too little room, under the name."""
        room = inside - NAME_WIDTH - STATE_WIDTH
        stacked = narrow or room < cells(' Usar barra speedy-code ')
        color = '#51cf66' if on else '#868e96'
        if stacked:
            # The state goes on a line of its own where the name and it do not fit one.
            if cells(name) + 2 + cells(state) <= inside:
                rows = [Row([(name + '  ', tint, True), (state, color, True)])]
            else:
                rows = [Row([(name, tint, True)]), Row([(' ' + state, color, True)])]
            rows += [item_row([(' ', None, False)], line) for line in wrap_items(items, inside - 1)]
        else:
            lead = [(name + ' ' * (NAME_WIDTH - cells(name)), tint, True),
                    (state + ' ' * (STATE_WIDTH - cells(state)), color, True)]
            lines = wrap_items(items, room)
            rows = [item_row(lead, lines[0])] + [item_row([(' ' * (NAME_WIDTH + STATE_WIDTH), None, False)], line)
                                                  for line in lines[1:]]
        if stacked or last:
            rows.append(Row([]))
        return rows

    def bar_rows(self, inside, narrow):
        nerd = self.settings.icons == 'nerd'
        stored = speedy.claude_settings()
        try:
            size = int(stored.get('fontSize') or 0)
        except (TypeError, ValueError):
            size = 0
        family = stored.get('fontFamily') if stored.get('fontFamily') in [one[0] for one in FONT_FAMILIES] else 'jetbrains'
        family_name = next(one[1] for one in FONT_FAMILIES if one[0] == family)
        room = inside - NAME_WIDTH - STATE_WIDTH
        rows = []
        rows += self.setting_rows(inside, narrow, ' ▤  Barra speedy-code ', '#4dabf7',
                                  '● activa' if self.status_on else '○ inactiva', self.status_on,
                                  [action(' Ocultar la barra ' if self.status_on else ' Usar barra speedy-code ',
                                          '#868e96' if self.status_on else '#4dabf7', self.switch_status)])
        icons = [action(' Volver a los emojis ' if nerd else ' Usar Nerd Fonts ', '#868e96' if nerd else '#b197fc',
                        self.switch_icons),
                 # The glyphs themselves, whatever the set: they tell whether the terminal's font has them.
                 (NERD_PROOF, '#b197fc', False, None, None)]
        if not narrow and room >= cells(NERD_HINT) + 1:
            icons.append((NERD_HINT, MUTED, False, None, None))
        rows += self.setting_rows(inside, narrow, ' ◈  Iconos ', '#b197fc', '● Nerd Fonts' if nerd else '○ emojis', nerd,
                                  icons)
        labels = self.settings.labels
        language = self.settings.commits
        commits = [action(' ‹ ', COMMITS_COLOR, lambda: self.step_commits(-1)),
                   action(' › ', COMMITS_COLOR, lambda: self.step_commits(1))]
        if not narrow and room >= cells(COMMITS_HINT) + 1:
            commits.append((COMMITS_HINT, MUTED, False, None, None))
        rows += self.setting_rows(inside, narrow, ' ≡  Commits ', COMMITS_COLOR,
                                  ('○ %s' if language == 'narrator' else '● %s') % speedy.commit_language_name(language),
                                  language != 'narrator', commits)
        rows += self.setting_rows(inside, narrow, ' ⓘ  Ver labels ', LABEL_FILL,
                                  '● al pasar el mouse' if labels else '○ ocultas', labels,
                                  [action(' Ocultar labels ' if labels else ' Mostrar labels ',
                                          '#868e96' if labels else LABEL_FILL, self.switch_labels)])
        rows += self.setting_rows(inside, narrow, ' ▣  Avisos ', '#ffd43b',
                                  '● debajo de la barra' if self.notices_on else '○ apagados', self.notices_on,
                                  [action(' Apagar ' if self.notices_on else ' Encender ',
                                          '#868e96' if self.notices_on else '#ffd43b', self.switch_notices)])
        rows += self.setting_rows(
            inside, narrow, ' Aa  Fuente de la terminal ', '#ffa94d',
            '● %s · %d pt' % (family_name, size) if size else '○ la de tu terminal', size > 0,
            [action(' %s ' % name, '#51cf66' if size and family == one else '#ffa94d',
                    lambda one=one: self.set_font(one, size or DEFAULT_FONT_SIZE)) for one, name, _ in FONT_FAMILIES])
        rows += self.setting_rows(
            inside, narrow, '     Tamaño en puntos ', '#ffa94d', '', False,
            [action(' %2d ' % one, '#51cf66' if size == one else '#ffa94d',
                    lambda one=one: self.set_font(family, one)) for one in FONT_SIZES], True)
        rows += self.tables_rows(inside, narrow)
        return rows

    def level_row(self, key, label, note, levels, narrow, side):
        color = LEVEL_COLORS[key]
        text = label.replace(' usado', '').replace(' desde', '') if narrow else label
        number = '%d%%' % levels[key]
        before = (6 - len(number)) // 2
        parts = [(text + ' ' * ((22 if narrow else 38) - cells(text)), color, True),
                 (' − ', '#000000', True, False, color),
                 (' ' * before + number + ' ' * (6 - before - len(number)), color, True),
                 (' + ', '#000000', True, False, color)]
        if not (narrow or side or not note):
            parts.append(('  ' + note, color, False))
        return Row(parts, actions={1: lambda: self.step_level(key, -5), 3: lambda: self.step_level(key, 5)})

    def priority_row(self, key, index, total, name_width):
        parts = [('%2d ' % (index + 1), PRIORITY_COLOR, True),
                 (fit(next(name for part, name in BAR_PARTS if part == key), name_width) + ' ', None, False)]
        actions = {}
        for glyph, delta, on in ((' ▲ ', -1, index > 0), (' ▼ ', 1, index < total - 1)):
            if on:
                actions[len(parts)] = lambda delta=delta: self.move_part(key, delta)
                parts.append((glyph, '#000000', True, False, PRIORITY_COLOR))
            else:
                parts.append((glyph, DISABLED, False))
            if delta < 0:
                parts.append((' ', None, False))
        return Row(parts, actions=actions)

    def tables_rows(self, inside, narrow):
        """COLORES and PRIORIDAD AL ACHICARSE: side by side where the width holds both, else one over the other,
        and the button that puts them back as they start."""
        levels, order = self.levels(), self.bar_order()
        name_width = min(26, max(10, inside - 12))
        side = not narrow and inside >= 38 + 12 + 4 + 3 + name_width + 1 + 7
        priority_width = 3 + name_width + 1 + 7
        two = side and inside >= 38 + 12 + 4 + 2 * priority_width + 3
        reset = (' Restaurar los valores por defecto ', '#000000', True, False, '#4dabf7')
        colors = [self.level_row(key, label, note, levels, narrow, side) for key, label, note in self.LEVELS]
        priorities = [self.priority_row(key, index, len(order), name_width) for index, key in enumerate(order)]
        title = Row([('COLORES', MUTED, True)])
        priority_title = Row([('PRIORIDAD AL ACHICARSE', MUTED, True)])
        if side:
            title = Row([('COLORES', MUTED, True), ('  ', None, False), reset], actions={2: self.reset_levels})
            if two:
                half = (len(priorities) + 1) // 2
                priorities = beside(priorities[:half], priorities[half:], priority_width, 3)
            return beside([title] + colors, [priority_title] + priorities, 50, 4)
        return ([title] + colors + [Row([]), priority_title] + priorities + [Row([])] +
                [Row([reset], actions={0: self.reset_levels})])

    def set_font(self, family, size):
        """The terminal's font, `family` at `size` points, by terminal_font.py: a program in a terminal has none
        of its own, so the terminal's settings are changed. What it said is told; what was set is kept in Claude
        Code's store, where its ⚙ reads it."""
        name = next((one[1] for one in FONT_FAMILIES if one[0] == family), family)
        self.say('poniendo %s a %d pt en tu terminal…' % (name, size))
        code, said = speedy.run_status([sys.executable, os.path.join(PLUGIN_ROOT, 'setup', 'terminal_font.py'),
                                        '--family', family, '--size', str(size)], {'PYTHONIOENCODING': 'utf-8'},
                                       timeout=900)
        said = said.strip()
        if code != 0:
            self.say(said or 'no pude cambiar la fuente: falta instalar')
            return
        speedy.claude_store_write('fontSize', size)
        speedy.claude_store_write('fontFamily', family)
        self.say(said)
        self.show_menu('settings')

    def relayout(self):
        """The footer's rows changed (the status line or the notices switched): agy gets the rows left."""
        with self.lock:
            self.console.write('\x1b7\x1b[r\x1b[0m' + ''.join('\x1b[%d;1H\x1b[2K' % row for row in
                                                                range(self.rows - 2, self.rows + 1)) + '\x1b8')
            self.console.write('\x1b7' + self.region() + '\x1b8')
            self.fit_agy()
            self.redraw()
            self.console.write(self.panel())

    def switch_status(self):
        self.status_on = self.settings.status = not self.status_on
        self.relayout()
        self.show_menu('settings')

    def switch_notices(self):
        self.notices_on = self.settings.notices = not self.notices_on
        self.relayout()
        self.show_menu('settings')

    def switch_labels(self):
        self.settings.labels = not self.settings.labels
        self.show_menu('settings')

    def step_commits(self, delta):
        self.settings.commits = speedy.step_commit_language(self.settings.commits, delta)
        self.show_menu('settings')

    def switch_icons(self):
        self.settings.icons = 'emoji' if self.settings.icons == 'nerd' else 'nerd'
        self.refresh()
        self.show_menu('settings')

    @staticmethod
    def levels_path():
        return os.path.join(os.path.expanduser('~'), '.claude', 'speedy-code', 'levels.json')

    def levels(self):
        return status_module().claude_line.load_levels(self.levels_path())[0]

    def bar_order(self):
        """The status line's parts in their priority: as Claude Code's store has them, else as the status line's file."""
        saved = speedy.claude_settings().get('barOrder')
        if not isinstance(saved, list):
            saved = status_module().claude_line.load_levels(self.levels_path())[1]
        return bar_order_of(saved)

    def write_bar_file(self, levels=None, order=None):
        """The file the status line reads: the levels and the priority given, every other key as it was."""
        path = self.levels_path()
        try:
            with open(path, encoding='utf-8-sig') as file:
                saved = json.load(file)
        except (OSError, ValueError):
            saved = {}
        saved = saved if isinstance(saved, dict) else {}
        if levels is not None:
            saved.update(levels)
        if order is not None:
            saved['priority'] = order
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as file:
            json.dump(saved, file, indent=2)
            file.write('\n')

    def save_levels(self, levels):
        """The levels, in the file the status line reads and in Claude Code's store, so both have the same."""
        self.write_bar_file(levels=levels)
        speedy.claude_store_write('barLevels', levels)
        self.refresh()
        self.show_menu('settings')

    def save_order(self, order):
        self.write_bar_file(order=order)
        speedy.claude_store_write('barOrder', order)
        self.refresh()
        self.show_menu('settings')

    def step_level(self, key, step):
        """A color's level, 5 points up or down: yellow stays 5 under red, red 5 over yellow, within 5 and 100
        (register.tsx: adjustLevel)."""
        levels = dict(self.levels())
        other = levels[LEVEL_PAIR[key]]
        yellow = 'Yellow' in key
        low, high = (5, other - 5) if yellow else (other + 5, 100)
        value = min(high, max(low, levels[key] + step))
        if value == levels[key]:
            if yellow and step > 0 or not yellow and step < 0:
                self.say('el amarillo va antes que el rojo')
            return
        levels[key] = value
        self.save_levels({one: levels[one] for one in DEFAULT_LEVELS})

    def move_part(self, key, delta):
        """One part a place up (-1) or down (+1) in the priority, swapping with the one there."""
        order = self.bar_order()
        at = order.index(key)
        to = at + delta
        if not 0 <= to < len(order):
            return
        order[at], order[to] = order[to], order[at]
        self.save_order(order)

    def reset_levels(self):
        """The status line's levels and priority back to the defaults."""
        self.write_bar_file(levels=DEFAULT_LEVELS, order=DEFAULT_ORDER)
        speedy.claude_store_write('barOrder', list(DEFAULT_ORDER))
        speedy.claude_store_write('barLevels', dict(DEFAULT_LEVELS))
        self.refresh()
        self.show_menu('settings')

    # -- ⚙ → Redes Sociales, shared with Claude Code's store

    def social_users(self):
        """The accounts: Claude Code's store has them, as ⚙ there keeps them; kept here only until it has a store."""
        found = speedy.claude_settings().get('socials')
        if isinstance(found, dict):
            return {str(key): str(value or '') for key, value in found.items()}
        return dict(self.__dict__.get('social_memory') or {})

    def save_users(self, users):
        """The accounts kept, in the store and in the Redes ▾ menu."""
        self.social_memory = dict(users)
        speedy.claude_store_write('socials', users)
        self.socials = speedy.linked_accounts(users)

    def save_social(self, key, value):
        users = self.social_users()
        users[key] = value.strip()
        self.save_users(users)

    def add_account(self, network):
        """The + button: another account of a network, empty, its field open to type in. One already empty is
        opened instead."""
        users = self.social_users()
        extra = accounts_of(users, network)[1:]
        empty = next((key for key in extra if not users.get(key, '').strip()), None)
        if not empty:
            numbers = [int(key.split('#')[1]) for key in extra if key.split('#')[1].isdigit()]
            empty = '%s#%d' % (network, max([1] + numbers) + 1)
            users[empty] = ''
            self.save_users(users)
        self.start_edit(empty)

    def remove_account(self, key):
        """The − button: an added account goes, whatever it holds. A network's first account always stays."""
        if '#' not in key:
            return
        users = self.social_users()
        users.pop(key, None)
        self.save_users(users)
        if self.editing == key:
            self.editing, self.edit_value = '', ''
        self.show_menu('settings')

    def start_edit(self, key):
        self.editing, self.edit_value = key, self.social_users().get(key, '')
        self.show_menu('settings')

    def drop_if_empty(self, key):
        """An added account left empty when its field is done with: it goes."""
        users = self.social_users()
        if '#' in key and not users.get(key, '').strip():
            users.pop(key, None)
            self.save_users(users)

    def drop_empty_accounts(self):
        """Every added account still empty goes, as when the tab changes or the settings close with nothing typed."""
        users = self.social_users()
        rest = {key: value for key, value in users.items() if '#' not in key or value.strip()}
        if len(rest) != len(users):
            self.save_users(rest)

    def stop_editing(self):
        """The field of an account is left without keeping what was typed; the empty accounts added go."""
        self.editing, self.edit_value = '', ''
        self.drop_empty_accounts()

    def save_edit(self):
        """Enter: what was typed is kept, trimmed, and the field is text again."""
        key, value = self.editing, self.edit_value
        self.editing, self.edit_value = '', ''
        if key:
            self.save_social(key, value)
            self.drop_if_empty(key)
        self.show_menu('settings')

    def edit_key(self, key):
        """A key while an account's field is open: typed signs go in it, Backspace takes one out, Enter keeps it,
        Esc leaves it (the menu stays); the other keys do nothing."""
        if key == '\x1b':
            self.stop_editing()
        elif key == '\r':
            self.save_edit()
            return
        elif key in ('\x7f', '\b'):
            self.edit_value = self.edit_value[:-1]
        elif len(key) == 1 and key >= ' ':
            self.edit_value += key
        else:
            return
        self.show_menu('settings')

    def turn_page(self, to, pages):
        self.stop_editing()
        self.social_page = min(max(to, 0), pages - 1)
        self.show_menu('settings')

    def accounts_table(self, inside):
        """The table Red / Usuario / Link: every network's accounts, + to add one, − to remove an added one, a click
        on the user name to type it. In pages where the rows are more than the room; two tables where the width
        holds them. Returns the rows and the pager's parts for the tabs' row."""
        users = self.social_users()
        fixed = SOCIAL_PLUS_WIDTH + SOCIAL_BADGE_WIDTH + SOCIAL_NAME_WIDTH + SOCIAL_FIELD_WIDTH
        half = (inside - TABLE_GAP) // 2 - fixed
        count = 2 if half >= MIN_LINK_WIDTH else 1
        link_width = half if count == 2 else max(MIN_LINK_WIDTH, inside - fixed)
        # Narrow: the network's name and the link go; the badge names the network and the field takes the room.
        narrow = inside < fixed + MIN_LINK_WIDTH
        field_width = max(12, inside - SOCIAL_PLUS_WIDTH - SOCIAL_BADGE_WIDTH) if narrow else SOCIAL_FIELD_WIDTH
        room = field_width - 2
        keys, rows = [], []
        for network, name, badge, color, _ in speedy.SOCIALS:
            for index, key in enumerate(accounts_of(users, network)):
                first = index == 0
                keys.append(key)
                user = users.get(key, '')
                tint = color if first else dimmed(color)
                actions = {0: (lambda network=network: self.add_account(network)) if first
                           else (lambda key=key: self.remove_account(key))}
                parts = [(' + ' if first else ' − ', color if first else '#ff6b6b', True),
                         (' ' * (SOCIAL_PLUS_WIDTH - 3), None, False),
                         (fit(badge + (key.split('#')[1] if '#' in key else ''), SOCIAL_BADGE_WIDTH), tint, True)]
                if not narrow:
                    parts.append((pad(name if first else '  cuenta %d' % (index + 1), SOCIAL_NAME_WIDTH), tint, first))
                if self.editing == key:
                    # The user name as a field: what is typed and a block where the next sign goes; the hint when empty.
                    typed = self.edit_value[-(room - 1):]
                    hint = '' if typed else text_line(SOCIAL_HINTS.get(network, 'usuario'), room - 1)
                    parts += [(typed, '#e9ecef', False), ('█', '#e9ecef', False), (hint, MUTED, False),
                              (' ' * (field_width - cells(typed) - 1 - cells(hint)), None, False)]
                else:
                    actions[len(parts)] = lambda key=key: self.start_edit(key)
                    parts.append((fit(user or 'usuario ✎', room), '#e9ecef' if user else MUTED, False))
                    parts.append(('  ', None, False))
                link = speedy.social_link(network, user)
                if not narrow:
                    parts.append((fit(link or '—', link_width), color if link else MUTED, False))
                rows.append(Row(parts, actions=actions))
        header = Row([(pad(' Red', SOCIAL_PLUS_WIDTH + SOCIAL_BADGE_WIDTH + (0 if narrow else SOCIAL_NAME_WIDTH)) +
                       pad('Usuario', field_width) + ('' if narrow else pad('Link', link_width)),
                       '#000000', True, False, '#f783ac')])
        per_page = max(3, self.agy_rows() - 5) * count
        pages = max(1, -(-len(rows) // per_page))
        at = keys.index(self.editing) // per_page if self.editing in keys else min(self.social_page, pages - 1)
        shown = rows[at * per_page:(at + 1) * per_page]
        per_table = -(-len(shown) // count) or 1
        tables = [[header] + shown[number * per_table:(number + 1) * per_table] for number in range(count)]
        body = beside(tables[0], tables[1], fixed + link_width, TABLE_GAP) if count == 2 else tables[0]
        pager = []
        if pages > 1:
            pager = [(' ◀ ', GRAY if at > 0 else DISABLED, lambda: self.turn_page(at - 1, pages)),
                     (' %d/%d ' % (at + 1, pages), GRAY, None),
                     (' ▶ ', GRAY if at < pages - 1 else DISABLED, lambda: self.turn_page(at + 1, pages))]
        return body, pager

    # -- ⚙ → Instalación

    def set_check(self, name, state, detail=''):
        self.setup_state()['checks'][name] = (state, detail)
        self.show_menu('settings')

    def setup_rows(self, inside, narrow):
        """Each setup step with its mark and what was found, in two columns where the width holds them; the buttons
        that run the setup, and its last lines."""
        state = self.setup_state()
        two = not narrow and inside >= 2 * (STEP_WIDTH + 20) + 2
        column = (inside - 2) // 2 if two else inside

        def step(name, label):
            found, detail = state['checks'].get(name, ('', ''))
            glyph, tint = SETUP_MARKS[found]
            lead = (' %s  ' % glyph, tint, True)
            name_color = tint if found == 'fail' else '#74c0fc'
            if narrow:
                return [Row([lead, (text_line(label, inside - 4), name_color, True)]),
                        Row([('    ' + text_line(detail, inside - 4), tint if found else MUTED, False)]), Row([])]
            return [Row([lead, (fit(label, STEP_WIDTH - 4), name_color, True),
                         (fit(detail, column - STEP_WIDTH), tint if found else MUTED, False)])]

        half = (len(SETUP_STEPS) + 1) // 2
        if two:
            rows = beside([row for one in SETUP_STEPS[:half] for row in step(*one)],
                          [row for one in SETUP_STEPS[half:] for row in step(*one)], column, 2)
        else:
            rows = [row for one in SETUP_STEPS for row in step(*one)]
        rows.append(Row([]))
        buttons = [action(' Instalando… ' if state['running'] else ' Instalar / reparar todo ',
                          '#ffd43b' if state['running'] else '#51cf66', lambda: self.run_setup('all')),
                   action(' Instalar sin dictado (750 MB menos) ', '#74c0fc', lambda: self.run_setup('lean')),
                   action(' Desinstalar ', '#ff6b6b', lambda: self.run_setup('remove'))]
        rows += [item_row([], line) for line in wrap_items(buttons, inside)]
        rows += [Row([('   ' + text_line(line, inside - 3), MUTED, False)]) for line in state['log']]
        return rows

    def start_checks(self):
        threading.Thread(target=self.check_setup, daemon=True).start()

    def check_setup(self):
        """Checks what is in place without the network and without installing: the Python environment, its packages,
        the dictation model, the microphones, the fonts, ffmpeg, git, the accessibility and the Groq key
        (register.tsx: checkSetup). uv, the Edge voices, the other machines and the preferences are told by the
        setup itself."""
        state = self.setup_state()
        if state['checking']:
            return
        state['checking'] = True
        try:
            python = venv_python()
            has_python = os.path.exists(python)
            self.set_check('python', 'ok' if has_python else 'fail', 'listo' if has_python else 'falta')
            has_packages = has_python and speedy.run_status(
                [python, '-c', 'import edge_tts, transcribe_cpp, sounddevice, numpy'], timeout=120)[0] == 0
            self.set_check('packages', 'ok' if has_packages else 'fail', 'listos' if has_packages else 'faltan')
            # The model loaded as a dictation loads it: "ok es-US", or "fail" and why.
            answer = speedy.run([python, os.path.join(speedy.HOOKS, 'listen.py'), '--check', speedy.voice_now()[0]],
                                {'PYTHONIOENCODING': 'utf-8'}, timeout=300).strip() if has_packages else ''
            self.set_check('model', 'ok' if answer.startswith('ok ') else 'fail',
                           answer[3:] if answer.startswith('ok ') else answer[5:] if answer.startswith('fail ')
                           else 'faltan los paquetes')
            found = len(speedy.list_mics()) if has_packages else 0
            self.set_check('mics', 'ok' if found else 'fail',
                           '%d conectado(s)' % found if found else 'ninguno conectado' if has_python
                           else 'se buscan al instalar')
            fonts = fonts_folder()
            has_font = os.path.exists(os.path.join(fonts, 'SymbolsNerdFontMono-Regular.ttf'))
            self.set_check('font', 'ok' if has_font else 'fail', 'instalada' if has_font else 'falta')
            missing = [name for _, name, start in FONT_FAMILIES
                       if not all(os.path.exists(os.path.join(fonts, '%s-%s.ttf' % (start, style)))
                                  for style in ('Regular', 'Bold', 'Italic', 'BoldItalic'))]
            self.set_check('fonts', 'fail' if missing else 'ok',
                           'falta %s' % ' y '.join(missing) if missing else 'instaladas')
            for name in ('ffmpeg', 'git', 'access'):
                said = speedy.run([python, os.path.join(PLUGIN_ROOT, 'setup', 'extras.py'), name],
                                  {'PYTHONIOENCODING': 'utf-8'}, timeout=120).strip() if has_python else ''
                self.set_check(name, 'ok' if said.startswith('ok ') else 'fail',
                               said[3:] if said.startswith('ok ') else said[5:] if said.startswith('fail ')
                               else 'sin revisar')
            has_key = bool(os.environ.get('GROQ_API_KEY'))
            self.set_check('groq', 'ok' if has_key else 'fail', 'presente' if has_key else 'falta GROQ_API_KEY')
        finally:
            state['checking'] = False

    def setup_line(self, line):
        """A line the setup printed: `step|ok|fail <name> <detail>` is a step's state, `info <text>` a line of the
        log."""
        word, _, rest = line.partition(' ')
        name, _, detail = rest.partition(' ')
        state = self.setup_state()
        if word == 'step':
            self.set_check(name, 'working', detail)
        elif word in ('ok', 'fail'):
            self.set_check(name, word, detail)
        elif word == 'info' and len(line) > 5:
            state['log'] = (state['log'] + [line[5:]])[-SETUP_LOG_LINES:]
            self.show_menu('settings')

    def run_setup(self, what='all'):
        """Runs the setup, each line it prints shown as it comes; then checks again. `all` is install, `lean` the
        same without the dictation's model (750 MB less); `remove` is uninstall, asked twice, the second press
        within ten seconds (register.tsx: runSetup)."""
        state = self.setup_state()
        if state['running']:
            return
        now = time.monotonic()
        if what == 'remove' and (state['asked'] is None or now - state['asked'] > REMOVE_ASK_SECONDS):
            state['asked'], state['log'] = now, list(ASK_REMOVE)
            self.show_menu('settings')
            return
        state['asked'], state['running'], state['log'] = None, True, []
        self.show_menu('settings')
        script = 'uninstall' if what == 'remove' else 'install'
        if speedy.MAC:
            argv = ['/bin/bash', os.path.join(PLUGIN_ROOT, 'setup', script + '.sh')]
        else:
            argv = [speedy.powershell(), '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File',
                    os.path.join(PLUGIN_ROOT, 'setup', script + '.ps1')]
        try:
            process = speedy.spawn(argv, {'SPEEDY_NO_DICTATION': '1'} if what == 'lean' else None)
            for line in speedy.lines_of(process):
                self.setup_line(line)
            process.wait()
        except OSError as error:
            self.say('no pude correr el instalador: %s' % error)
        finally:
            state['running'] = False
            self.show_menu('settings')
            self.check_setup()

    # -- ⋯ and 🧹

    def more_rows(self, width):
        """The buttons that did not fit the bar, each with what it does."""
        rows = []
        most = max((cells(one.label.strip()) for one in self.dropped), default=0)
        for one in self.dropped:
            label = one.label.strip()
            if one.parts:
                spans = [(text.strip() if index == len(one.parts) - 1 else text, tint, one.bold, True)
                         for index, (text, tint) in enumerate(one.parts) if text.strip() != '▾']
                spans.append((' ' * (most - cells(label) + 1), one.color, False, True))
                rows.append(Row(spans + [('  ' + one.tip, '#e9ecef', False)], lambda one=one: self.more_pick(one)))
                continue
            rows.append(Row([(' ' + label + ' ' * (most - cells(label)), one.color, one.bold, True),
                             ('  ' + one.tip, '#e9ecef', False)], lambda one=one: self.more_pick(one)))
        return rows or [Row([('Todos los botones están en la barra.', MUTED, False)])]

    # -- The permission modes, as Claude Code's speedy has them

    def mode_rows(self, width):
        """Each mode, ● on the one in use, and what it lets agy do under it; a click on either picks it."""
        now = self.mode_now()
        rows = []
        for key, name, _, color, about in MODES:
            used = key == now
            pick = lambda key=key: self.pick_mode(key)
            rows.append(Row([('● ' if used else '○ ', '#51cf66' if used else MUTED, False), (name, color, True),
                             ('  (en uso)' if used else '', '#e9ecef', False)], pick))
            rows.append(Row([('  ' + text_line(about, width - 3), '#e9ecef', False)], actions={0: pick}))
        rows.append(Row([('', MUTED, False)]))
        rows.append(Row([(text_line('shift+tab también lo cambia, salvo YOLO. Entrar o salir de YOLO abre agy de nuevo '
                                    'en la misma conversación.', width - 1), MUTED, False)]))
        return rows

    def pick_mode(self, key):
        """The mode picked: YOLO, or out of it, opens agy again (YOLO_FLAG counts only as agy starts), on the same
        conversation; the others are agy's shift+tab, pressed until its log names the one picked."""
        self.close_menu()
        if key == self.mode_now():
            return
        if key == 'yolo' or self.yolo:
            was = self.yolo, self.start_mode, dict(self.log.state)
            self.yolo, self.start_mode = key == 'yolo', '' if key == 'yolo' else key
            if key != 'yolo':
                self.log.state['cycle_mode'] = key
            self.restart = True
            if not self.command('mode', '/exit'):
                self.restart = False
                self.yolo, self.start_mode = was[0], was[1]
                self.log.state.clear()
                self.log.state.update(was[2])
            return
        seen = {self.mode_now()}
        while True:
            before = self.log.state.get('cycle_mode')
            self.send(SHIFT_TAB)
            end = time.monotonic() + MODE_WAIT
            while self.log.state.get('cycle_mode') == before and time.monotonic() < end:
                time.sleep(0.05)
            now = self.mode_now()
            if now == key:
                return
            if now in seen:
                # agy did not move, or went round without it (Auto off for this account).
                self.say('agy no tiene el modo %s en esta sesión' % mode_of(key)[1])
                return
            seen.add(now)

    # -- Foco, as Claude Code's /focus: agy's verbosity

    def verbosity_now(self):
        try:
            with open(getattr(self, 'settings_file', AGY_SETTINGS), encoding='utf-8') as file:
                return verbosity_of(file.read())
        except OSError:
            return 'medium'

    def focus_now(self):
        return focus_of(self.verbosity_now())

    def focus_rows(self, width):
        """Off and on, as Claude Code's menu lists them, each title in its color and what it shows; a click picks it."""
        now = self.focus_now()
        rows = []
        for key, name, about in FOCUS_STATES:
            used = key == now
            pick = lambda key=key: self.pick_focus(key)
            rows.append(Row([('● ' if used else '○ ', '#51cf66' if used else MUTED, False),
                             ('%s (%s)' % (name, key), FOCUS_COLORS[key], True),
                             ('  (en uso)' if used else '', '#e9ecef', False)], pick))
            rows.append(Row([('  ' + text_line(about, width - 3), '#e9ecef', False)], actions={0: pick}))
        rows.append(Row([('', MUTED, False)]))
        if now == 'medium':
            rows.append(Row([(text_line('Ahora está en medio (verbosity medium): agrupa los pasos.', width - 1),
                              FOCUS_COLORS['medium'], False)]))
        rows.append(Row([(text_line('agy lo guarda en su configuración (/config → Verbosity); Ctrl+O despliega un paso.',
                                    width - 1), MUTED, False)]))
        return rows

    def screen_rows(self):
        """agy's rows as the copy of its screen has them."""
        with self.mirror.lock:
            screen = self.mirror.screen
            return [''.join(screen.buffer[y][x].data for x in range(screen.columns)) for y in range(screen.lines)]

    def wait_rows(self, found, seconds=FOCUS_WAIT):
        """What `found` makes of agy's rows once it makes something of them, else None when the time is up."""
        end = time.monotonic() + seconds
        while True:
            said = found(self.screen_rows())
            if said or time.monotonic() >= end:
                return said
            time.sleep(0.05)

    def pick_focus(self, key):
        """Foco on or off: agy's /config, Verbosity found by its search, low or high picked and saved, the settings
        closed. agy reads its settings file only as it starts, so its own panel is what changes it now."""
        self.close_menu()
        want = FOCUS_TARGET[key]
        if self.verbosity_now() == want:
            return
        picked = re.compile(r'^\s*> (high|medium|low)\b')
        ok = False
        if self.command('focus', '/config') and self.wait_rows(lambda rows: any('Search:' in one for one in rows)):
            self.type_keys('verbos')
            if self.wait_rows(lambda rows: any('Verbosity' in one for one in rows)):
                self.send(ENTER)
                for _ in range(len(VERBOSITIES) + 1):
                    now = self.wait_rows(lambda rows: next((found.group(1) for found in map(picked.match, rows) if found), None))
                    if now is None:
                        break
                    if now == want:
                        self.send(ENTER)
                        end = time.monotonic() + FOCUS_WAIT
                        while self.verbosity_now() != want and time.monotonic() < end:
                            time.sleep(0.05)
                        ok = self.verbosity_now() == want
                        break
                    self.send(UP)
                    self.wait_rows(lambda rows, now=now: next((found.group(1) for found in map(picked.match, rows)
                                                               if found and found.group(1) != now), None), 1.0)
            # agy's settings closed, its prompt back.
            self.free_prompt('focus')
        self.refresh()
        if not ok:
            self.say('no pude cambiar el foco; en agy: /config → Verbosity → %s' % want)

    def more_pick(self, one):
        self.close_menu()
        self.act(one.key)

    def close_all(self):
        """🧹: every popup and menu the host has open goes (the narration's player, the images', the captures',
        the viewer's); the explorer stays, as in Claude Code."""
        self.close_menu()
        self.narrator.silence()
        self.sampler.stop()
        for process in [self.copies] + self.previews + [self.viewer]:
            speedy.kill(process)
        self.copies, self.previews, self.viewer = None, [], None

    def paste_copied(self, text):
        """A text of the history into agy's prompt at its cursor, as Claude Code's menu inserts it."""
        self.close_menu()
        if self.prompt_ready('texts'):
            self.paste(text)

    def clear_texts(self):
        speedy.clipboard_command('clear', 'texts')
        self.show_menu()

    # What 📎 shows instead of the audios once ≡ leer los últimos commits is pressed: `commits`, the list read at
    # that moment (None: the folder is no repository).
    commits, commits_open = None, False

    def commit_rows(self, width):
        """📎 showing the working folder's commits: a way back, then one row per commit, newest first, each with
        its ▶ (⏸︎ while it reads, ⏵ paused) and its subject, short hash and date as the audios' rows have theirs."""
        state, source = self.narrator.state, self.narrator.source
        busy_signs = {'thinking': '⏸︎', 'playing': '⏸︎', 'paused': '⏵'}
        rows = [Row([(' ‹ volver al historial', CLIPS_COLOR, True)], self.close_commits)]
        if self.commits is speedy.COMMITS_UNREADABLE:
            rows.append(Row([('  No se pudieron leer los commits de esta carpeta.', MUTED, False)]))
            return rows
        if self.commits is None:
            rows.append(Row([('  Esta carpeta no es un repositorio git.', MUTED, False)]))
        elif not self.commits:
            rows.append(Row([('  Esta carpeta no tiene commits.', MUTED, False)]))
        stamp_width = 18
        for one in self.commits or []:
            here = source == 'commit:' + one['hash']
            busy = here and state in ('playing', 'thinking')
            rows.append(Row([(' %s ' % ('⏸︎' if busy else '⏵' if here and state == 'paused' else '▶'),
                              CLIPS_COLOR if busy else '#63e6be', True, True),
                             (' %s %s %s' % (fit(one['subject'], max(10, width - 5 - stamp_width - 8)), one['hash'],
                                             one['stamp']), '#e9ecef', False)],
                            lambda one=one: self.commit_press(one)))
        return rows

    def open_commits(self):
        """≡ leer los últimos commits: 📎 lists the commits of the folder the explorer shows."""
        self.commits = speedy.commit_list(os.getcwd())
        self.commits_open = True
        self.show_menu()

    def close_commits(self):
        self.commits_open = False
        self.show_menu()

    def commit_press(self, one):
        """▶ of a commit: reads its whole message, translated to the language commits are read in when it is in
        another; pressed while it reads, it pauses, goes on, or ends what is being made."""
        narrator, source = self.narrator, 'commit:' + one['hash']
        if narrator.source == source and narrator.state != 'idle':
            self.toggle(narrator)
        else:
            self.read_commit(one)

    def read_commit(self, one, hold=False):
        """A commit read whole, in the language set for commits (`Commits` in ⚙: None is the narrator's), its popup
        titled with its hash and subject and with the arrows to the commits before and after."""
        language = self.settings.commits
        self.narrator.narrate(one['message'], 'commit', 'commit:' + one['hash'], lang=None if language == 'narrator' else language,
                              title='%s  %s' % (one['hash'], text_line(one['subject'], 200)), hold=hold)

    def step_commit(self, delta):
        """An arrow of the popup of the commit being read: the one `delta` places after it in the list shown (round
        past the ends) is read, the waiting popup staying up until its own is; with none to go to, it closes."""
        commits = self.commits if isinstance(self.commits, list) else []
        hashes = [one['hash'] for one in commits]
        source = self.narrator.source
        current = source[len('commit:'):] if source.startswith('commit:') else ''
        if current not in hashes:
            self.narrator.stop()
            return
        self.read_commit(commits[(hashes.index(current) + delta) % len(hashes)], hold=True)

    def clip_rows(self, width):
        """📎: the rows that read what was copied, then the narrations kept, newest first; 🗑 forgets them. The
        row playing shows ⏸ in yellow, ⏵ when paused."""
        if self.commits_open:
            return self.commit_rows(width)
        state, source = self.narrator.state, self.narrator.source
        busy_signs = {'thinking': '⏸︎', 'playing': '⏸︎', 'paused': '⏵'}
        rows = []
        for row, idle, name in (('clipboard', '▶', 'leer portapapeles'), ('summary', '✦', 'resumir portapapeles')):
            here = source == row
            rows.append(Row([(' %s ' % (busy_signs.get(state, idle) if here else idle),
                              CLIPS_COLOR if here and state in ('playing', 'thinking') else '#63e6be', True, True),
                             (' ' + name, CLIPS_COLOR, True)], lambda row=row: self.read_row(row)))
        rows.append(Row([(' ≡ ', '#63e6be', True, True), (' leer los últimos commits', CLIPS_COLOR, True),
                         ('  ' + text_line('muestra los commits de esta carpeta, del último al primero', max(10, width - 32)),
                          MUTED, False)], self.open_commits))
        clips = speedy.list_clips()
        if not clips:
            rows.append(Row([(text_line('  Todavía no hay audios de este proyecto. Se guardan cada vez que se lee una '
                                        'respuesta o el portapapeles.', width), MUTED, False)]))
        stamp_width = 18
        for path in clips:
            here = source == path
            busy = here and state in ('playing', 'thinking')
            description, stamp = speedy.history_split(os.path.basename(path))
            rows.append(Row([(' %s ' % ('⏸︎' if busy else '⏵' if here and state == 'paused' else '▶'),
                              CLIPS_COLOR if busy else '#63e6be', True, True),
                             (' %s %s' % (fit(description, max(10, width - 5 - stamp_width)), stamp), '#e9ecef', False)],
                            lambda path=path: self.clip_press(path)))
        rows.append(Row([]))
        rows.append(Row([(TRASH, '#ff6b6b', True, True)], self.clear_clips))
        return rows

    def read_row(self, row):
        """📎's ▶ leer portapapeles reads what was last copied whole, ✦ tells it in a few sentences; pressed
        while it reads, it pauses, goes on, or ends what is being made."""
        narrator = self.narrator
        if narrator.source == row and narrator.state != 'idle':
            self.toggle(narrator)
            return
        text = clipboard_text().replace('\r\n', '\n').strip()
        if not text:
            self.say('el portapapeles no tiene texto para leer')
            return
        narrator.narrate(text, 'whole' if row == 'clipboard' else 'summary', row)

    def clip_press(self, path):
        narrator = self.narrator
        if narrator.source == path and narrator.state != 'idle':
            self.toggle(narrator)
        else:
            narrator.play_clip(path)

    def clear_clips(self):
        if self.narrator.source.startswith(speedy.AUDIO_DIR):
            self.narrator.stop()
        speedy.clear_clips()
        self.show_menu()

    @staticmethod
    def toggle(narrator):
        if narrator.state == 'thinking':
            narrator.stop()
        elif narrator.state == 'playing':
            narrator.pause()
        elif narrator.state == 'paused':
            narrator.resume()

    # The narrator

    def press_switch(self):
        """🔊/🔇: whether each answer is read as it ends. Off pauses what plays (on again, it goes on) and ends
        what is being made."""
        self.narrator_on = not self.narrator_on
        self.settings.narrator = self.narrator_on
        narrator = self.narrator
        if not self.narrator_on:
            # Off, the answers are not read on their own: the ones waiting neither.
            narrator.forget_waiting()
            if narrator.state == 'playing':
                narrator.pause()
                narrator.paused_by_off = True
            elif narrator.state == 'thinking':
                narrator.stop()
        else:
            if narrator.paused_by_off and narrator.state == 'paused':
                narrator.resume()
            narrator.paused_by_off = False
        self.refresh()

    def press_play(self):
        """⏵ reads the last answer again (its narration kept, when there is one), ⏸ pauses, ⏵ goes on, and ⧗
        ends what is being made."""
        narrator = self.narrator
        if narrator.state != 'idle':
            self.toggle(narrator)
        elif self.answers.last:
            kept = narrator.kept_for(self.answers.last)
            if kept:
                narrator.play_clip(kept, 'answer')
            else:
                narrator.narrate(self.answers.last)
        else:
            self.say('todavía no hay ninguna respuesta para leer')

    # The images

    def press_image(self):
        """🖼️: the clipboard's image into agy's prompt, by agy's own paste. A GIF file copied goes in by the
        history, which keeps it moving for the images attached."""
        gif = speedy.keep_gif()
        if gif:
            self.paste_copied_image(gif)
        elif self.free_prompt('image'):
            self.send(PASTE)

    def open_images(self):
        """▾ of the images: the popup of the images copied (copies.ps1). A card pressed or checked goes into
        agy's prompt; pressed again, the popup closes."""
        if self.copies is not None and self.copies.poll() is None:
            speedy.kill(self.copies)
            self.copies = None
            return
        try:
            process = speedy.spawn(speedy.script('copies.ps1'), dict(self.sign(), SPEEDY_COPIES=speedy.CLIPBOARD_DIR))
        except OSError as error:
            self.say('no pude abrir el historial de imágenes: %s' % error)
            return
        self.copies = process
        for line in speedy.lines_of(process):
            if line.strip() != '.':
                debug('copies', line)
            word, _, value = line.strip().partition(' ')
            if word in ('pick', 'paste'):
                self.paste_copied_image(value)
            elif word == 'unpaste':
                self.say('agy no deja sacar del prompt una imagen ya adjunta')
            elif word == 'delete':
                speedy.clipboard_command('forget', 'images', value)
            elif word == 'clear':
                speedy.clipboard_command('clear', 'images')
            elif word == 'info':
                path = self.copied_image(value)
                if path:
                    threading.Thread(target=self.show_info, args=(path,), daemon=True).start()

    def copied_image(self, ident):
        for one in speedy.read_history()['images']:
            if str(one.get('id')) == ident.strip():
                return os.path.normpath(os.path.join(speedy.CLIPBOARD_DIR, one.get('file', '')))
        return ''

    def paste_copied_image(self, ident):
        """An image of the history into agy's prompt, as 🖼️ pastes: on the clipboard, then agy's paste."""
        path = self.copied_image(ident)
        if not path or not os.path.exists(path):
            self.say('esa imagen ya no está en el historial')
            return
        if not self.prompt_ready('images'):
            return
        if speedy.put_image(path):
            self.attaching.append(path)
            self.send(PASTE)
        else:
            self.say('no pude pegar la imagen')

    def show_info(self, path, brief=False):
        """ℹ: what is known of a file, in the dialog over the popups; Copiar puts it in the prompt and on the clipboard.
        Of one on another machine, what that machine says; the explorer holds still while the dialog is up."""
        explorer = getattr(self, 'explorer', None)
        name = explorer_module().name_of(path)
        rows = explorer.info_rows(path, brief) if explorer is not None else speedy.file_info(path, brief)
        if not rows:
            self.say('no pude leer la info de %s' % name)
            return
        with explorer.holding() if explorer is not None else contextlib.nullcontext():
            answer = speedy.info_dialog(path, rows, self.sign())
        if answer != 'copy':
            return
        text = '\n'.join('%s: %s' % row for row in rows)
        copied = speedy.put_text(text)
        if self.prompt_ready():
            self.paste('\n%s\n' % text)
            self.say('la info de %s está en el prompt%s' % (name, ' y en el portapapeles' if copied else ''))

    # The capture

    def take_shot(self):
        """📸: Windows' snipping bar; the capture goes on the clipboard and into agy's prompt, and its preview
        comes up (shot.ps1 and view.ps1, as in Claude Code)."""
        if self.shooting:
            self.say('ya espero una captura: marcala en la pantalla, o Escape para dejarla')
            return
        self.shooting = True
        self.refresh()
        name = 'captura_%s.png' % speedy.stamp_of(datetime.datetime.now())
        path = os.path.join(speedy.SHOTS_DIR, name)
        try:
            out = speedy.run(speedy.script('shot.ps1', sta=True), {'SPEEDY_SHOT': path, 'SPEEDY_WAIT': str(speedy.SHOT_WAIT)},
                             timeout=speedy.SHOT_WAIT + 15)
        finally:
            self.shooting = False
            self.refresh()
        kind, said = speedy.shot_said(out)
        if kind == 'none':
            self.say('no se tomó ninguna captura')
            return
        if kind == 'error':
            self.say('no pude tomar la captura%s' % (': ' + said if said else ''))
            return
        if self.free_prompt('shot'):
            self.attaching.append(path)
            self.send(PASTE)
            self.say('captura (%s) copiada al portapapeles y adjunta al prompt' % said)
        else:
            self.say('captura (%s) copiada al portapapeles; pegala en el prompt con 🖼️' % said)
        # Its preview; none with the popup of images up: the capture comes into it as its newest card.
        if self.copies is None or self.copies.poll() is not None:
            self.preview(path, name)

    def preview(self, path, name):
        self.previews = [one for one in self.previews if one.poll() is None]
        env = dict(self.sign(), SPEEDY_IMAGE=path, SPEEDY_FILE=path, SPEEDY_PYTHON=speedy.python(), SPEEDY_SAVE=name,
                   SPEEDY_SHIFT=str(len(self.previews)), SPEEDY_HAS_INFO='1')
        try:
            process = speedy.spawn(speedy.script('view.ps1'), env)
        except OSError:
            return
        self.previews.append(process)
        for line in speedy.lines_of(process):
            if line.strip() != '.':
                debug('preview', line)
            if line.startswith('saved '):
                self.say('guardé la captura en %s' % speedy.from_base64(line[len('saved '):]))
            elif line.strip() == 'save-failed':
                self.say('no pude guardar la captura')
            elif line.startswith('info '):
                shown = speedy.from_base64(line[len('info '):])
                if shown:
                    threading.Thread(target=self.show_info, args=(shown, True), daemon=True).start()

    # The pen

    def polish(self):
        """🖋: Groq corrects what the prompt holds, and it is put in its place; nothing is touched when the
        prompt changed while Groq answered."""
        if self.polishing:
            return
        if not self.free_prompt('polish'):
            return
        draft = self.mirror.draft()
        if not draft.strip():
            self.say('el prompt está vacío')
            return
        self.polishing = True
        self.refresh()
        try:
            text, error = speedy.ask_groq(speedy.POLISH_SYSTEM, draft)
        finally:
            self.polishing = False
            self.refresh()
        if not text:
            self.say(error or 'Groq no devolvió texto')
            return
        # The person's keys wait while the prompt is swapped, so none lands between emptying it and the paste.
        with self.holding_keys():
            if self.mirror.draft() != draft:
                self.say('cambiaste el prompt mientras lo corregía; no lo toqué')
                return
            if not self.clear_prompt():
                self.say('agy no dejó borrar el prompt; no pegué la corrección')
                return
            self.paste(text)

    # -- Run

    def run(self):
        self.console.raw()
        # Closing the window ends the host without its finally: what it started ends with it all the same.
        tie_children()
        self.console.on_close(self.release)
        # Every popup started from here is told whether the person is in this terminal, by its file.
        self.here = speedy.Here()
        os.environ['SPEEDY_HERE'] = self.here.file
        try:
            try:
                self.watcher = speedy.watch_clipboard()
            except OSError as error:
                debug('watcher', repr(error))
            moved = self.start_folder()
            argv = self.agy_argv()
            threading.Thread(target=self.follow_usage, daemon=True).start()
            # The explorer is open from the start, as Claude Code's is: agy is started already narrowed.
            self.open_explorer()
            if moved:
                self.say(moved)
            while True:
                self.done.clear()
                self.restart = False
                self.tail = ''
                with self.lock:
                    # The host's mouse, so a click on the bar comes even while agy asks for none, and the focus.
                    self.console.write('\x1b[?1000h\x1b[?1003h\x1b[?1006h\x1b[?1004h' + self.region())
                    self.redraw()
                    self.console.write(self.panel())
                self.spawn(argv)
                self.generation += 1
                threading.Thread(target=self.pump_output, daemon=True).start()
                threading.Thread(target=self.watch, args=(self.generation,), daemon=True).start()
                if not self.reading:
                    self.reading = True
                    threading.Thread(target=self.pump_input, daemon=True).start()
                self.done.wait()
                if not self.restart:
                    break
                # 🔄 starts agy again on the conversation it named as it ended, or else the one its log named.
                argv = self.restart_argv()
        finally:
            self.closing.set()
            self.release()
            # agy's last screen cleared; the shell's history above stays.
            self.console.write('\x1b[r\x1b[?1000l\x1b[?1002l\x1b[?1003l\x1b[?1006l\x1b[?1004l\x1b[?1049l\x1b[0m\x1b[?25h'
                               '\x1b[2J\x1b[H')
            # Then how to come back, written for the person, before the shell takes the window again.
            command = self.leave_command()
            self.console.write(goodbye(command))
            self.console.restore()
            # The same command on the clipboard: the shell's prompt comes back free, to paste it in.
            if command:
                try:
                    speedy.put_text(command)
                except Exception as error:
                    debug('leave', repr(error))
        return 0

    def leave_command(self):
        """What the window is left with as the host ends: the command back to the conversation, from the folder
        it works in now when that is not the terminal's."""
        try:
            here = os.getcwd()
        except OSError:
            here = ''
        return from_folder(self.resume_command(), here, getattr(self, 'launched', ''))

    def resume_command(self):
        """What runs this conversation again with the bar: `agy --conversation <id>` with the launcher installed,
        else speedy-agy.cmd by its whole path; '' with no id, or with an id that is not one."""
        conversation = self.conversation or self.log.state.get('conversation') or ''
        if not CONVERSATION_ID.fullmatch(conversation):
            return ''
        if os.path.isfile(os.path.join(SHIM_DIR, SHIM_NAME)):
            return 'agy --conversation %s' % conversation
        if sys.platform != 'win32':
            import shlex
            return '%s %s --conversation %s' % (shlex.quote(speedy.python()), shlex.quote(os.path.abspath(__file__)),
                                                 conversation)
        launcher = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'speedy-agy.cmd')
        # A path with a space or a sign a shell reads: quoted, and run with & (what PowerShell needs).
        launcher = '& "%s"' % launcher if re.search(r'[\s&|<>^;()]', launcher) else launcher
        return '%s --conversation %s' % (launcher, conversation)

    def release(self):
        """Ends what the host started (the voice, the popups, the clipboard's watcher) and removes agy's log:
        once, as the host ends or as its window is closed."""
        with self.hold_lock:
            if self.cleaned:
                return
            self.cleaned = True
        debug('release', 'agy alive: %s' % bool(self.pty and self.pty.isalive()))
        self.narrator.silence()
        self.dictation.close()
        self.sampler.stop()
        if self.explorer is not None:
            self.explorer.close()
        for process in [self.copies, self.watcher, self.viewer] + self.previews:
            speedy.kill(process)
        if self.here is not None:
            self.here.end()
        shutil.rmtree(os.path.join(state_dir(), 'attached-%d' % os.getpid()), ignore_errors=True)
        # agy keeps its log open while it runs (its window closed, it is ended with the host all the same).
        try:
            if self.pty is not None and self.pty.isalive():
                self.pty.kill(signal.SIGTERM)
        except OSError:
            pass
        try:
            os.remove(getattr(self, 'status_file', ''))
        except OSError:
            pass
        for _ in range(20):
            try:
                os.remove(self.log.path)
                return
            except FileNotFoundError:
                return
            except OSError:
                time.sleep(0.1)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    # agy's subcommands, prints and pipes, and agy where the host does not run (Linux): agy alone.
    if sys.platform not in ('win32', 'darwin') or not screen_wanted(argv):
        return run_plain(argv)
    # A thread's failure goes to the debug file: on the window it would be drawn over agy's screen.
    threading.excepthook = lambda found: debug('thread', ''.join(
        __import__('traceback').format_exception(found.exc_type, found.exc_value, found.exc_traceback)))
    return Host(argv).run()


if __name__ == '__main__':
    sys.exit(main())
