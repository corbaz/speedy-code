"""The file explorer of Claude Code's speedy, as a panel on the right of the agy terminal host.

It is Claude Code's explorer (hooks/register.tsx, tree.tsx, crumbs.tsx, scrollbar.tsx) drawn in ANSI: the same
header (disks, path, the one field and its rule), tree, scroll bar and row menu, the same filter and the same
disks of other machines reached by ssh (hooks/remote.py, run as Claude Code runs it).

The host narrows agy's pty and gives this panel the columns `left .. left+width-1` and the rows `1 .. height`.
It repaints the panel after every agy output chunk by calling `draw()`, which paints every cell of the
rectangle. Mouse presses reach `click()`, the pointer `pointer()` and `release()`, keys reach `key()` while the
field has the keyboard (`focused`) or a menu is open. What only the host can do (the popup viewer, the prompt)
comes back as an action tuple. The tools that write (mkdir, rename, trash, paste) run here, asking through
hooks/dialog.ps1 as Claude's does; what takes a while (a folder of another machine) runs in a thread that asks
the host to draw again (`changed`)."""
import contextlib
import importlib.util
import json
import os
import posixpath
import re
import shutil
import threading
import time
import unicodedata
import uuid

import speedy

EXPLORER_MOST = 500
DOUBLE_CLICK = 0.5
SEARCH_MOST = '50000'
CHANGED_EVERY = 0.25
WHEEL_STEP = 3
HEAD_ROWS = 5  # the cross, the disks, the path, the field and its rule: the tree starts under them
CLOSE_ROW, DISKS_ROW, PATH_ROW, FIELD_ROW = 1, 2, 3, 4  # the header's rows, as the window counts them
BAR_WIDTH = 2  # an empty cell and the scroll bar
FLASH_SECONDS = 1.0
MENU_EDGE = 8  # the cells a menu takes beside its texts: the frame's two, a space, the icon's two, two spaces, one

HINT = 'filtrar *.pdf o pegar una ruta'
MORE_MARK = ' ⋯ '

DIR_COLOR = '#74c0fc'
FILE_COLOR = '#ffd43b'
HERE_COLOR = '#5fd7ff'
FLASH_COLOR = '#51cf66'
VIEWED_COLOR = FLASH_COLOR
DIM_COLOR = '#adb5bd'
BETWEEN_COLOR = '#495057'
IDLE_COLOR = '#495057'
FRAME_COLOR = '#868e96'
TRACK_COLOR = '#3a3a3a'
JOIN_COLOR = '#a5d8ff'
CLOSE_COLOR = '#ff6b6b'
# ✕ closes the panel, alone on the first row at the right: grey, as Claude Code draws its explorer's.
CLOSE_MARK, CLOSE_MARK_COLOR = ' \u2715 ', '#999999'
UNFILTER_IDLE_COLOR = '#868e96'
LABEL_FILL = '#ffd43b'
DARK = '#1a1a1a'
MATCH_COLOR = '#ffffff'

# What a press on a row's tool does: key, emoji, color. The menu of a row is made of them (register.tsx).
EXPLORER_TOOLS = [
    ('open', '📂', '#ffd43b'),
    ('mkdir', '📁', '#ffd43b'),
    ('copy', '📋', '#74c0fc'),
    ('paste', '📥', '#ffa94d'),
    ('path', '🔗', '#63e6be'),
    ('rename', '✏', '#b197fc'),
    ('trash', '🗑', '#ff8787'),
    ('work', '📍', '#51cf66'),
    ('info', 'ℹ', '#a5d8ff'),
]
# Each tool's Nerd Fonts glyph, as Claude Code's explorer draws them with ⚙ → Usar Nerd Fonts.
TOOL_GLYPHS = {'open': '', 'mkdir': '\uea80', 'copy': '\uf0c5', 'paste': '\uf0ea', 'path': '\uf0c1',
               'rename': '\uf044', 'trash': '\uf1f8', 'work': '\uf041', 'info': '\uf05a'}
PASTE_IDLE_MARK = '↧'
DISK_IDLE_TOOLS = ('copy', 'rename', 'trash')
DISK_SAID = 'un disco no se copia, no se renombra ni se borra'

FILE_NAME_BAD = re.compile(r'[\\/:*?"<>|]')


class Listings(dict):
    """The folders read, by key: `version` counts its changes, so the rows made from them are made again."""
    version = 0

    def __setitem__(self, key, value):
        self.version += 1
        super().__setitem__(key, value)

    def pop(self, *args):
        self.version += 1
        return super().pop(*args)

    def clear(self):
        self.version += 1
        super().clear()


def panel_width(cols):
    """How many columns the host gives the panel."""
    return max(44, cols * 30 // 100)


# ---- Widths -------------------------------------------------------------------------------------------


def cell(sign):
    if ord(sign) >= 0x1F000 or unicodedata.east_asian_width(sign) in ('W', 'F'):
        return 2
    return 1


def cells(text):
    """How many cells a terminal gives `text`: a wide sign or an emoji two, a joiner or a selector none."""
    if text.isascii():
        return len(text)
    total = 0
    for index, sign in enumerate(text):
        code = ord(sign)
        if code in (0x200D, 0xFE0E) or unicodedata.combining(sign):
            continue
        if code == 0xFE0F:
            if index > 0 and cell(text[index - 1]) == 1:
                total += 1
            continue
        total += cell(sign)
    return total


def clip(text, room):
    """The start of `text` that fits `room` cells, and the cells it takes."""
    if text.isascii():
        shown = text[:max(0, room)]
        return shown, len(shown)
    used = 0
    for index in range(len(text)):
        # What this sign adds: a selector's width hangs on the sign before it only.
        before = text[max(0, index - 1):index]
        step = cells(before + text[index]) - cells(before)
        if used + step > room:
            return text[:index], used
        used += step
    return text, used


def fit(text, room):
    """`text` cut to `room` cells with a … when it was cut."""
    if cells(text) <= room:
        return text
    return clip(text, max(0, room - 1))[0] + '…' if room > 0 else ''


def fit_left(text, room):
    """The end of `text` that fits `room` cells, with a … before it when it was cut."""
    if cells(text) <= room:
        return text
    kept = ''
    for sign in reversed(text):
        if cells(sign + kept) > room - 1:
            break
        kept = sign + kept
    return '…' + kept if room > 0 else ''


def tool_label(icon, glyph=False):
    """A tool's icon on exactly two cells: an emoji, or a Nerd Fonts glyph with the cell it spills over."""
    text = icon + '\u00a0' if glyph else icon
    return text + ' ' * max(0, 2 - cells(text))


# ---- Painting -----------------------------------------------------------------------------------------


def rgb(color):
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def sgr(fg=None, bg=None, bold=False, dim=False, italic=False, reverse=False, underline=False):
    codes = ['0']
    if bold:
        codes.append('1')
    if dim:
        codes.append('2')
    if italic:
        codes.append('3')
    if underline:
        codes.append('4')
    if reverse:
        codes.append('7')
    if fg:
        codes.append('38;2;%d;%d;%d' % rgb(fg))
    if bg:
        codes.append('48;2;%d;%d;%d' % rgb(bg))
    return '\x1b[' + ';'.join(codes) + 'm'


def paint(parts, width, bg=None):
    """One row of the panel: the (text, style) parts cut at `width` cells and filled to it with spaces."""
    out = []
    used = 0
    for text, style in parts:
        text = ''.join(' ' if sign < ' ' else sign for sign in text)
        shown, taken = clip(text, width - used)
        if shown:
            out.append(sgr(**dict({'bg': bg}, **style)) + shown)
        used += taken
        if used >= width:
            break
    if used < width:
        out.append(sgr(bg=bg) + ' ' * (width - used))
    return ''.join(out) + '\x1b[0m'


def slice_parts(parts, start, end):
    """The cells `start` .. `end` of a row made of `parts`, as parts; a wide sign cut by an edge is spaces."""
    out = []
    at = 0
    for text, style in parts:
        piece = ''
        for sign in text:
            width = cells(sign)
            if width == 0:
                if start < at <= end:
                    piece += sign
                continue
            if at + width <= start or at >= end:
                at += width
                continue
            if at < start or at + width > end:
                piece += ' ' * (min(at + width, end) - max(at, start))
            else:
                piece += sign
            at += width
        if piece:
            out.append((piece, style))
    return out


def fill_parts(parts, width):
    """`parts` as exactly `width` cells: cut, or filled with spaces."""
    out = slice_parts(parts, 0, width)
    used = sum(cells(text) for text, _ in out)
    if used < width:
        out.append((' ' * (width - used), {}))
    return out


def splice(parts, left, width, inner, total):
    """A row of `total` cells with `inner` over its cells `left` .. `left+width`."""
    return slice_parts(parts, 0, left) + fill_parts(inner, width) + slice_parts(parts, left + width, total)


# ---- Paths --------------------------------------------------------------------------------------------
#
# A path of this machine is a Windows path (`C:\Users`), or on a Mac a plain one (`/Users/ana`) under its root `/`
# or a volume (`/Volumes/Data`); one of another machine, reached by ssh, is the
# machine as ssh knows it and its own path (`mac:/Users/ana`), as Claude Code's explorer writes them.

# The system's name for what opens a folder (register.tsx: systemTip).
POSIX = os.name != 'nt'
SYSTEM_NAME = 'Finder' if speedy.MAC else 'Explorer'
REMOTE = re.compile(r'^([A-Za-z][\w.-]+):(/.*)$')


def remote_of(path):
    """(machine, its path) for a path of another machine; None for one of this machine's."""
    found = REMOTE.match(path.replace('\\', '/')) if path else None
    return (found.group(1), found.group(2)) if found else None


def is_remote(path):
    return remote_of(path) is not None


def there_of(path):
    """A path of another machine as that machine writes it: one of Windows, `/C:/Users`, is `C:\\Users`."""
    if re.match(r'^/[A-Za-z]:', path):
        return path[1:] + '\\' if len(path) == 3 else path[1:].replace('/', '\\')
    return path


def drives(volumes=None, posix=None):
    """The disks of this machine, as `C:\\`; on a Mac `/` and each volume mounted (the Mac's own disk is under
    /Volumes as a link to `/`: it is `/` already)."""
    if POSIX if posix is None else posix:
        if volumes is None:
            volumes = [os.path.join('/Volumes', name) for name in sorted(os.listdir('/Volumes'))
                       if os.path.isdir(os.path.join('/Volumes', name)) and not os.path.islink(
                           os.path.join('/Volumes', name))] if os.path.isdir('/Volumes') else []
        return ['/'] + list(volumes)
    return [letter + ':\\' for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if os.path.exists(letter + ':\\')]


def drive_of(path, volumes=None, posix=None):
    """The root a path lies under: `C:\\`, a share's `\\\\host\\share\\`, or `mac:/` for another machine; on a
    Mac the volume it lies under, else `/`."""
    remote = remote_of(path)
    if remote:
        return remote[0] + ':/'
    if POSIX if posix is None else posix:
        for one in sorted(drives(volumes, True)[1:], key=len, reverse=True):
            if path == one or path.startswith(one + '/'):
                return one
        return '/'
    root = os.path.splitdrive(os.path.abspath(path))[0]
    return root + '\\'


def key_of(path):
    remote = remote_of(path)
    if remote:
        return '%s:%s' % (remote[0], remote[1].rstrip('/') or '/')
    return os.path.normcase(os.path.normpath(path))


def under(path, folder):
    """Whether `path` is `folder` or lies under it."""
    one, other = key_of(path), key_of(folder)
    sep = '/' if is_remote(folder) else os.sep
    return one == other or one.startswith(other if other.endswith(sep) else other + sep)


def join(parent, name):
    if is_remote(parent):
        return parent + name if parent.endswith('/') else parent + '/' + name
    return posixpath.join(parent, name) if POSIX else os.path.join(parent, name)


def folder_of(path):
    """The folder a file or a folder is in; a disk's root keeps its `/`, `mac:/`."""
    if is_remote(path):
        parent = path[:path.rfind('/')]
        if parent == '':
            return '/'
        return parent + '/' if re.fullmatch(r'[A-Za-z][\w.-]*:', parent) else parent
    return os.path.dirname(path)


def name_of(path):
    if is_remote(path):
        return path.rstrip('/').rsplit('/', 1)[-1]
    return os.path.basename(path.rstrip('\\/')) or path


def chain_of(path, drive):
    """Each folder from the disk down to `path`, both included; the disk alone for a path not on it."""
    if not under(path, drive):
        return [drive]
    chain = [drive]
    if is_remote(path):
        names = [part for part in path[len(drive):].split('/') if part]
    elif POSIX:
        names = [part for part in path[len(drive):].split('/') if part]
    else:
        names = [part for part in path[len(drive):].replace('/', '\\').split('\\') if part]
    for name in names:
        chain.append(join(chain[-1], name))
    return chain


def drive_label(drive):
    """A disk as its button names it: `C:`, the machine's name for another one."""
    remote = remote_of(drive)
    if remote and remote[1] == '/':
        return remote[0]
    if drive.startswith('/'):
        # A Mac's own disk is `/`, another volume its name (register.tsx: driveLabel).
        return '/' if drive == '/' else drive.rstrip('/').rsplit('/', 1)[-1]
    return drive[:2].upper() if re.match(r'^[A-Za-z]:\\?$', drive) else drive.rstrip('\\')


def root_label(drive):
    """The disk's own row: `C:\\`, or `mac:/`."""
    return drive_label(drive) + '\\' if re.match(r'^[A-Za-z]:\\?$', drive) else drive


def free_name(name, is_folder, taken):
    """The first name free in a folder for what 📥 pastes there: `informe (2).txt`, `fotos (2)`."""
    dot = -1 if is_folder else name.rfind('.')
    base, extension = (name[:dot], name[dot:]) if dot > 0 else (name, '')
    number = 2
    while True:
        one = '%s (%d)%s' % (base, number, extension)
        if one.lower() not in taken:
            return one
        number += 1


def name_key(name):
    """A name's order as the tree lists them: whatever the case or the accents, numbers by their value."""
    plain = ''.join(sign for sign in unicodedata.normalize('NFD', name.casefold()) if not unicodedata.combining(sign))
    return [int(part) if part.isdigit() else part for part in re.split(r'(\d+)', plain)]


def listing_of(entries):
    """A folder's entries as the tree lists them: ([(name, kind)], left, error); folders and links first."""
    found = [(one, kind) for one, kind in entries]
    found.sort(key=lambda one: (one[1] == 'file', name_key(one[0])))
    return found[:EXPLORER_MOST], max(0, len(found) - EXPLORER_MOST), False


def read_folder(path):
    """A folder's entries as the tree lists them: ([(name, kind)], left, error)."""
    entries = []
    try:
        with os.scandir(path) as listing:
            for entry in listing:
                try:
                    is_link = entry.is_symlink() or bool(getattr(entry, 'is_junction', lambda: False)())
                    is_dir = not is_link and entry.is_dir(follow_symlinks=False)
                except OSError:
                    is_link = is_dir = False
                entries.append((entry.name, 'link' if is_link else 'dir' if is_dir else 'file'))
    except OSError:
        return [], 0, True
    return listing_of(entries)


# ---- Another machine, by ssh (hooks/remote.py) ---------------------------------------------------------

_HOSTS = None
HOMES = {}


def ask_remote(mode, path='', more=None, timeout=90):
    """What remote.py answers (its last line, JSON) for `mode` about `path` on another machine; None when it
    said nothing it could read: the machine was not reached."""
    remote = remote_of(path) if path else None
    env = {'SPEEDY_HOST': remote[0] if remote else '', 'SPEEDY_PATH': remote[1] if remote else '',
           'PYTHONIOENCODING': 'utf-8'}
    env.update(more or {})
    out = speedy.run([speedy.python(), os.path.join(speedy.HOOKS, 'remote.py'), mode], env, timeout=timeout)
    lines = out.strip().splitlines()
    try:
        return json.loads(lines[-1]) if lines else None
    except ValueError:
        return None


def said_field(said, field):
    return said.get(field) if isinstance(said, dict) else None


def known_hosts():
    """The machines there are, as remote.py names them, asked once."""
    global _HOSTS
    if _HOSTS is None:
        said = ask_remote('hosts', timeout=30)
        if not isinstance(said, list):
            return []
        _HOSTS = [one for one in said if isinstance(one, str) and re.fullmatch(r'[A-Za-z][\w.-]+', one)]
    return _HOSTS


def remote_listing(path):
    """A folder of another machine as the tree lists it; an error when the machine was not reached."""
    entries = said_field(ask_remote('list', path), 'entries')
    if not isinstance(entries, list):
        return [], 0, True
    return listing_of([(one['name'], 'link' if one.get('isLink') else 'dir' if one.get('kind') == 'dir' else 'file')
                       for one in entries if isinstance(one, dict) and isinstance(one.get('name'), str)])


def remote_home(drive):
    """Where another machine's disk opens: its person's folder; `/` for one with Windows; '' when it did not say."""
    remote = remote_of(drive)
    if not remote:
        return ''
    if remote[0] in HOMES:
        return HOMES[remote[0]]
    home = said_field(ask_remote('home', drive), 'home')
    if not isinstance(home, str) or not home.startswith('/'):
        return ''
    HOMES[remote[0]] = home
    return home


def remote_said(mode, path, more=None):
    """The word remote.py says it did (`said`): `made`, `renamed`, `trashed`, `done`, `exists`..."""
    return str(said_field(ask_remote(mode, path, more, timeout=None), 'said') or '')


def kind_at(path):
    """What is at a path, here or on another machine: 'dir', 'file', or '' for nothing."""
    if is_remote(path):
        kind = said_field(ask_remote('stat', path), 'kind')
        return kind if kind in ('dir', 'file') else ''
    return 'dir' if os.path.isdir(path) else 'file' if os.path.exists(path) else ''


# ---- The filter's patterns (hooks/find_files.py, which runs the search) ----------------------------------

_FIND = None


def find_files():
    """hooks/find_files.py as a module: its patterns are the explorer's."""
    global _FIND
    if _FIND is None:
        spec = importlib.util.spec_from_file_location('speedy_find_files', os.path.join(speedy.HOOKS, 'find_files.py'))
        _FIND = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_FIND)
    return _FIND


def is_played(path):
    """Whether the viewer plays the file: a sound or a video (register.tsx: popupKind)."""
    find, name = find_files(), os.path.basename(path.replace('\\', '/')).lower()
    stem, dot, kind = name.rpartition('.')
    return bool(stem) and kind in find.VIDEOS | find.AUDIOS and not name.endswith(find.CODE_NOT_VIDEO)


def filter_pattern(text):
    """A pattern as typed in the field: its spaces and quotes off."""
    return re.sub(r'^["\']+|["\']+$', '', text.strip()).strip()


def folder_pattern(text):
    """The folder a pattern with `/` or `\\` before or after it looks for; None for one that looks for files."""
    return find_files().folder_name(filter_pattern(text))


def is_filter_expression(text):
    return bool(re.search(r'&&|\|\|', text))


def finds_folders_only(pattern):
    groups = find_files().terms(pattern)
    return bool(groups) and all(any(find_files().folder_name(term) is not None for term in group) for group in groups)


def pasted_path(text):
    """A path as pasted in the field, `D:\\Excel\\rand.xlsx` or `"C:/a b/c"`: its quotes, spaces and a mention's
    `@` off, `/` for `\\`, a disk's root ending in `/` and any other folder without one."""
    path = re.sub(r'^["\']+|["\']+$', '', re.sub(r'^@', '', text.strip())).strip().replace('\\', '/')
    if re.fullmatch(r'[A-Za-z]:/?', path):
        return path[:2] + '/'
    if re.fullmatch(r'[A-Za-z][\w.-]+:/*', path):
        return path[:path.index(':')] + ':/'
    return re.sub(r'/+$', '', path) if len(path) > 1 else path


def is_path_text(text):
    """Whether what was typed is a path to go to, not a pattern: a pattern matches names, which hold no `/`."""
    return not is_filter_expression(text) and folder_pattern(text) is None and '/' in pasted_path(text)


def joined_field(text, operator):
    """The field's text with `&&` or `||` at its end, a space at each side; an empty field takes none."""
    before = re.sub(r'\s*(&&|\|\|)\s*$', '', text).rstrip()
    return '%s %s ' % (before, operator) if before else text


def match_spans(pattern, name):
    """What of a name a pattern matched, as (start, end): each run of the pattern's own letters, not what `*`
    and `?` stood for; for a kind (`*.imagenes`) the extension. Nothing where the name does not match."""
    text = pattern.strip()
    if not text:
        return []
    types = find_files().kind_types(text)
    if types is not None:
        dot = name.rfind('.')
        if name.lower().endswith(find_files().CODE_NOT_VIDEO) or dot <= 0:
            return []
        return [(dot, len(name))] if name[dot + 1:].lower() in types else []
    if '*' not in text and '?' not in text:
        at = name.lower().find(text.lower())
        return [] if at < 0 else [(at, at + len(text))]
    pieces = [piece for piece in re.split(r'([*?])', text) if piece]
    body = ''.join('(.*?)' if piece == '*' else '(.)' if piece == '?' else '(%s)' % re.escape(piece)
                   for piece in pieces)
    found = re.fullmatch(body, name, re.IGNORECASE)
    if not found:
        return []
    spans = []
    at = 0
    for index, piece in enumerate(pieces):
        length = len(found.group(index + 1) or '')
        if piece not in ('*', '?') and length > 0:
            spans.append((at, at + length))
        at += length
    return spans


def pattern_spans(pattern, name, is_dir):
    """What of a name a filter's whole pattern matched: what each part of the `||` parts that match it matched,
    in order, those that touch made one."""
    ff = find_files()
    spans = []
    for group in ff.terms(pattern):
        if all(ff.term_test(term)(name, is_dir) for term in group):
            for term in group:
                spans.extend(match_spans(ff.folder_name(term) or term, name))
    joined = []
    for start, end in sorted(spans):
        if joined and start <= joined[-1][1]:
            joined[-1] = (joined[-1][0], max(joined[-1][1], end))
        else:
            joined.append((start, end))
    return joined


def thousands(number):
    """A count as es-AR writes it: `12.345`."""
    return '{:,}'.format(number).replace(',', '.')


def filter_note(flt):
    """What the rule under the filter says of it: the pattern, the files and the folders found, and the entries
    seen while it searches."""
    only_folders = finds_folders_only(flt['pattern'])
    folders = sum(1 for path in flt['paths'] if only_folders or path.endswith('/'))
    files = len(flt['paths']) - folders

    def count(number, one, many):
        return '%d %s' % (number, one if number == 1 else many)
    if folders == 0 and not only_folders:
        found = count(files, 'archivo', 'archivos')
    elif files == 0:
        found = count(folders, 'carpeta', 'carpetas')
    else:
        found = '%s y %s' % (count(files, 'archivo', 'archivos'), count(folders, 'carpeta', 'carpetas'))
    if not flt['done'] and not flt['paused']:
        return ' %s: %s, buscando… (%s vistos) ' % (flt['pattern'], found, thousands(flt['seen']))
    return ' %s: %s%s ' % (flt['pattern'], found, ', en pausa' if flt['paused'] and not flt['done'] else '')


def crumbs_of(path, drive, width):
    """The path's row: each folder from the disk down to `path`, ` › ` between them, after one empty cell. Where
    they do not fit: the disk, `…` for the folders left out, and the last ones that fit. [(text, path|None)]."""
    chain = chain_of(path, drive)
    names = [drive_label(drive)] + [name_of(one) for one in chain[1:]]
    between = ' › '
    lead = 1 + cells(names[0])

    def taken(tail):
        left = len(names) - 1 - tail
        return lead + (cells(between) + 1 if left > 0 else 0) + sum(cells(between) + cells(name)
                                                                    for name in names[len(names) - tail:])
    tail = len(names) - 1
    while tail > 1 and taken(tail) > width:
        tail -= 1
    left = len(names) - 1 - tail
    parts = []
    at = 0

    def add(text, target=None):
        nonlocal at
        parts.append({'text': text, 'width': cells(text), 'at': at, 'path': target})
        at += cells(text)
    add(' ')
    add(names[0], chain[0])
    if left > 0:
        add(between)
        add('…')
    for index in range(len(names) - tail, len(names)):
        add(between)
        name = names[index]
        add(fit(name, max(1, width - at)) if tail == 1 and taken(1) > width else name, chain[index])
    return parts


def thumb_of(total, top, room):
    """The rows of the room the scroll bar's thumb takes: (start, size); size 0 when all rows fit."""
    if room < 1 or total <= room:
        return 0, 0
    size = max(1, min(room, int(room * room / total + 0.5)))
    start = int(min(1, max(0, top / (total - room))) * (room - size) + 0.5)
    return start, size


def window_top(rows, top, room):
    """The first row shown: `top` kept within the tree; a negative one puts in the middle the path found, or
    else the session's folder."""
    last = max(0, len(rows) - room)
    if top >= 0:
        return min(last, top)
    found = next((index for index, row in enumerate(rows) if row.get('found')), -1)
    here = found if found >= 0 else next((index for index, row in enumerate(rows) if row.get('here')), -1)
    return min(last, max(0, here - room // 2))


# ---- The explorer -------------------------------------------------------------------------------------


class Explorer:
    """The panel's state: the disk shown, what is open, the row selected, the filter and the field."""

    def __init__(self, cwd, changed, notify=None, hosts=True):
        self.cwd = os.path.normpath(cwd)
        self.changed = changed
        self.notify = notify
        self.icons = 'emoji'
        # The names of the header's controls under the pointer (⚙ → Etiquetas), and how they are written.
        self.labels = True
        self.tip_case = str
        self.focused = False
        self.text = ''
        self.drives = drives()
        self.drive = drive_of(self.cwd)
        if self.drive not in self.drives:
            self.drives.append(self.drive)
        self.expanded = set()
        self.cache = Listings()
        self.rows_kept = (None, [])
        self.loading = set()
        # The row selected (the path's row shows it), the path found by the field, the file the viewer shows.
        self.selected = None
        self.found = None
        self.viewed = None
        self.clip = None
        self.scroll = 0
        # Drawn with the path found, or else the session's folder, in the middle, until the tree is moved.
        self.centered = True
        self.want_visible = False
        self.last_press = (0.0, None)
        self.left = 1
        self.width = 44
        self.height = 24
        self.filter = None
        self.generation = 0
        self.process = None
        self.thread = None
        self.lock = threading.Lock()
        # A dialog of the explorer is up: it holds still.
        self.holds = 0
        # The row whose menu is open: its path, whether it is a folder, the row it was asked at and the cell.
        self.menu = None
        # What is under the pointer: ('row' | 'crumb' | 'item', its index).
        self.hover = None
        # The scroll bar's thumb while held: where on it the pointer took it, in rows from its top.
        self.grab = None
        self.flashed = {}
        for one in chain_of(self.cwd, self.drive):
            self.expanded.add(key_of(one))
        if hosts:
            threading.Thread(target=self.read_hosts, daemon=True).start()

    # ---- The disks of other machines

    def read_hosts(self):
        names = known_hosts()
        added = False
        for name in names:
            drive = name + ':/'
            if drive not in self.drives:
                self.drives.append(drive)
                added = True
        if added:
            self.changed()

    # ---- What is shown

    def listing(self, path):
        """A folder's entries, or None while another machine's is being read."""
        one = key_of(path)
        if one in self.cache:
            return self.cache[one]
        if is_remote(path):
            self.load(path)
            return None
        self.cache[one] = read_folder(path)
        return self.cache[one]

    def load(self, path):
        """Reads a folder of another machine in a thread, and has the panel drawn when it came."""
        one = key_of(path)
        with self.lock:
            if one in self.loading:
                return
            self.loading.add(one)
        threading.Thread(target=self.read_remote, args=(path,), daemon=True).start()

    def read_remote(self, path):
        listed = remote_listing(path)
        with self.lock:
            self.cache[key_of(path)] = listed
            self.loading.discard(key_of(path))
        self.changed()

    def forget(self, path):
        self.cache.pop(key_of(path), None)

    def navigate(self, path):
        """Goes to `path`: its disk, every folder down to it open, the row selected and marked as found."""
        path = path if is_remote(path) else os.path.normpath(path)
        if is_remote(path):
            threading.Thread(target=self.go_remote, args=(path,), daemon=True).start()
            return None
        drive = self.drive_for(path)
        if drive is None:
            return ('say', '%s no está en ninguno de los discos del explorador' % path)
        kind = kind_at(path)
        if not kind:
            return ('say', 'no existe %s' % path)
        self.arrive(path, kind, drive)
        return None

    def go_remote(self, path):
        kind = kind_at(path)
        drive = self.drive_for(path)
        if not kind:
            said = 'no existe %s' % path
        elif drive is None:
            said = '%s no está en ninguno de los discos del explorador' % path
        else:
            self.arrive(path, kind, drive)
            return
        if self.notify:
            self.notify(said)

    def drive_for(self, path):
        holding = [one for one in self.drives if under(path, one)]
        return max(holding, key=len) if holding else None

    def arrive(self, path, kind, drive):
        """The tree opens down to `path` on `drive` and puts it in the middle, marked; for a file its folder opens
        and the file is the row marked."""
        is_folder = kind == 'dir' or key_of(path) == key_of(drive)
        folder = path if is_folder else folder_of(path)
        self.stop_search()
        self.filter = None
        self.text = ''
        self.drive = drive
        for one in chain_of(folder, drive):
            self.expanded.add(key_of(one))
            # Each folder down to it read afresh: what was pasted may be new.
            if is_remote(one):
                self.load(one)
            else:
                self.forget(one)
        if not is_folder and not is_remote(path):
            # A file past the entries a big folder shows is shown all the same: it is the one asked for.
            entries, left, error = self.listing(folder)
            if not error and not any(key_of(join(folder, name)) == key_of(path) for name, _ in entries):
                self.cache[key_of(folder)] = (entries + [(name_of(path), 'file')], max(0, left - 1), error)
        self.selected = path
        self.found = key_of(path)
        self.centered = True
        self.changed()

    def rows(self):
        """The rows of the tree, made again only when what they are made of changed: the pointer, the panel's
        drawing after each of agy's outputs and a press all ask for them, and a filter's tree of thousands of
        paths takes a fifth of a second to make."""
        flt = self.filter
        if flt is None:
            made_of = (None, self.drive, self.cwd, frozenset(self.expanded), self.found, self.cache.version)
        else:
            with self.lock:
                made_of = (id(flt), self.drive, self.cwd, flt['pattern'], len(flt['paths']), flt['done'],
                           flt['paused'], flt['cut'], frozenset(flt['closed']), frozenset(flt['opened']),
                           self.cache.version)
        kept, rows = self.rows_kept
        if kept != made_of:
            rows = self.tree_rows() if flt is None else self.filter_rows()
            self.rows_kept = (made_of, rows)
        return rows

    def tree_rows(self):
        """The tree of the disk shown, flat: the disk, then what each open folder holds under it."""
        rows = []
        here = key_of(self.cwd)

        def note(path, name, depth):
            rows.append({'path': '%s#%s' % (path, name), 'name': name, 'depth': depth, 'kind': 'note',
                         'open': False, 'here': False})

        def walk(path, name, kind, depth):
            one = key_of(path)
            is_open = kind == 'dir' and one in self.expanded
            rows.append({'path': path, 'name': name, 'depth': depth, 'kind': kind, 'open': is_open,
                         'here': kind == 'dir' and one == here, 'found': one == self.found})
            if not is_open:
                return
            listed = self.listing(path)
            if listed is None:
                return note(path, 'leyendo…', depth + 1)
            entries, left, error = listed
            if error:
                return note(path, '(sin conexión por ssh)' if depth == 0 and is_remote(path) else '(sin acceso)',
                            depth + 1)
            if not entries:
                return note(path, '(vacía)', depth + 1)
            for entry, entry_kind in entries:
                walk(join(path, entry), entry, entry_kind, depth + 1)
            if left:
                note(path, '… y %d más' % left, depth + 1)
        walk(self.drive, root_label(self.drive), 'dir', 0)
        return rows

    def filter_rows(self):
        """The tree of a filter, from the folder searched: only the folders that hold what was found, down to each
        one, all open but those closed by hand; folders first, then files, each by name. A folder found by its name shows closed, and a
        press opens it with all it holds."""
        flt = self.filter
        with self.lock:
            found = list(flt['paths'])
            closed, opened = set(flt['closed']), set(flt['opened'])
            busy, cut = not flt['done'] and not flt['paused'], flt['cut']
        only_folders = finds_folders_only(flt['pattern'])
        top = flt['folder']
        remote = is_remote(top)
        seen = lambda name: name if remote else name.casefold()  # noqa: E731

        def make(path, name=''):
            return {'path': path, 'name': name, 'folders': {}, 'files': {}, 'match': False}

        def child(node, name):
            one = seen(name)
            if one not in node['folders']:
                node['folders'][one] = make(join(node['path'], name), name)
            return node['folders'][one]
        root = make(top)
        for item in found:
            is_dir = only_folders or item.endswith('/')
            text = item[:-1] if item.endswith('/') else item
            path = text if remote else os.path.normpath(text)
            if not under(path, top):
                continue
            posix = remote or POSIX
            names = [part for part in (path[len(top):] if posix else path[len(top):].replace('/', '\\'))
                     .split('/' if posix else '\\') if part]
            file = None if is_dir else (names.pop() if names else None)
            if (is_dir and not names) or (not is_dir and file is None):
                continue
            node = root
            for name in names:
                node = child(node, name)
            if file is not None:
                node['files'][file] = True
            else:
                node['match'] = True
        here = key_of(self.cwd)
        rows = []

        def walk(node, name, depth):
            one = key_of(node['path'])
            is_opened = one in opened
            is_open = (depth == 0 or bool(node['folders'] or node['files']) or is_opened) and one not in closed
            rows.append({'path': node['path'], 'name': name, 'depth': depth, 'kind': 'dir', 'open': is_open,
                         'here': one == here, 'match': node['match'], 'found': False})
            if not is_open:
                return
            if is_opened:
                # Opened by a press: all it holds, as the disk lists it.
                listed = self.listing(node['path'])
                if listed is not None and not listed[2]:
                    for entry, kind in listed[0]:
                        if kind == 'dir':
                            child(node, entry)
                        elif entry not in node['files']:
                            node['files'][entry] = False
            for folder in sorted(node['folders'].values(), key=lambda one: name_key(one['name'])):
                walk(folder, folder['name'], depth + 1)
            for file in sorted(node['files'], key=name_key):
                rows.append({'path': join(node['path'], file), 'name': file, 'depth': depth + 1, 'kind': 'file',
                             'open': False, 'here': False, 'match': node['files'][file], 'found': False})
        walk(root, root_label(top) if key_of(top) == key_of(self.drive) else name_of(top), 0)

        def note(name):
            rows.append({'path': '%s#%s' % (top, name), 'name': name, 'depth': 1, 'kind': 'note',
                         'open': False, 'here': False})
        if len(rows) == 1:
            note('buscando…' if busy else '(nada coincide)' if not only_folders else '(ninguna carpeta coincide)')
        elif cut:
            note('… hay más: son los primeros %d' % len(found))
        return rows

    def room(self):
        return max(1, self.height - HEAD_ROWS)

    def tree_width(self):
        return max(1, self.width - BAR_WIDTH)

    def resolve_scroll(self, rows):
        room = self.room()
        top = window_top(rows, -1 if self.centered else self.scroll, room)
        if self.want_visible:
            self.want_visible = False
            chosen = key_of(self.selected) if self.selected else None
            where = next((i for i, row in enumerate(rows) if row['kind'] != 'note' and key_of(row['path']) == chosen),
                         None)
            if where is not None and not (top <= where < top + room):
                self.centered = False
                top = window_top(rows, max(0, where - room // 2), room)
        self.scroll = top

    def shown_path(self):
        """The path shown under the disks: the row selected, or else the session's folder, where it is on the
        disk shown; else the disk."""
        for one in (self.selected, self.cwd):
            if one and under(one, self.drive):
                return one
        return self.drive

    def filter_folder(self):
        """The folder a filter searches, with all under it: the one the path's row shows, where the person stands;
        a file selected, the folder it is in. A file the filter that is on found, or the row left selected as its
        popup closed or as one filter took the place of another (`rests`), is no place the person went to: the
        folder that filter searched stays."""
        shown = self.shown_path()
        key = key_of(shown)
        if key == key_of(self.drive):
            return self.drive
        flt = self.filter
        if flt and under(shown, flt['folder']) and self.is_resting(key):
            return flt['folder']
        listed = self.listing(folder_of(shown))
        is_file = listed is not None and any(kind != 'dir' and key_of(join(folder_of(shown), name)) == key
                                             for name, kind in listed[0])
        return folder_of(shown) if is_file else shown

    def is_resting(self, key):
        """Whether the row of `key` is selected only as something the filter that is on, or one before it, came to."""
        flt = self.filter
        if not flt:
            return False
        with self.lock:
            found = list(flt['paths'])
        return flt['rests'] == key or any(not one.endswith('/') and key_of(one) == key for one in found)

    def choose(self, path):
        """A row the person selects: the folder a popup left selected is one like any other from then on."""
        self.selected = path
        if self.filter:
            self.filter['rests'] = None

    # ---- Drawing

    def tabs(self, width):
        """The disks' buttons and the two at the right: (start, end, kind, argument, text), cells from 0."""
        collapse = ' \uf066 ' if self.icons == 'nerd' else ' ⊟ '
        right = [(collapse, 'collapse'), (' ↗ ', 'reveal')]
        taken = sum(cells(text) for text, _ in right)
        first = width - taken - 1
        out = []
        at = 0
        for drive in self.drives:
            text = ' %s ' % drive_label(drive)
            if at + cells(text) > first - 1:
                break
            out.append((at, at + cells(text), 'drive', drive, text))
            at += cells(text) + 1
        at = first
        for text, kind in right:
            out.append((at, at + cells(text), kind, None, text))
            at += cells(text) + 1
        return out

    def crumbs(self, width):
        return crumbs_of(self.shown_path(), self.drive, width)

    def is_flashed(self, key):
        return self.flashed.get(key, 0) > time.monotonic()

    def flash(self, key):
        """A press taken: green for a second."""
        self.flashed[key] = time.monotonic() + FLASH_SECONDS
        timer = threading.Timer(FLASH_SECONDS + 0.05, self.changed)
        timer.daemon = True
        timer.start()

    def head_lines(self, width):
        """The five rows over the tree: the cross that closes the panel, the disks, the path, the field and
        the rule that says what it found."""
        cross = paint([(' ' * (width - cells(CLOSE_MARK)), {}), (CLOSE_MARK, {'fg': CLOSE_MARK_COLOR})], width)
        parts = []
        at = 0
        for start, end, kind, argument, text in self.tabs(width):
            if kind == 'drive':
                shown = argument == self.drive
                style = {'fg': DARK, 'bg': HERE_COLOR, 'bold': True} if shown else {'dim': True}
            elif kind == 'collapse':
                style = {'fg': FLASH_COLOR if self.is_flashed('collapse') else DIR_COLOR, 'bold': True}
            else:
                style = {'fg': UNFILTER_IDLE_COLOR, 'bold': True}
            if start > at:
                parts.append((' ' * (start - at), {}))
            parts.append((text, style))
            at = end
        disks = paint(parts, width)
        crumbs = []
        pieces = self.crumbs(width)
        last = max((index for index, piece in enumerate(pieces) if piece['path'] is not None), default=-1)
        for index, piece in enumerate(pieces):
            if piece['path'] is None:
                style = {'fg': BETWEEN_COLOR}
            else:
                style = {'fg': HERE_COLOR, 'bold': True} if index == last else {'fg': DIM_COLOR}
                if self.hover == ('crumb', index):
                    style = {'fg': DIR_COLOR, 'underline': True}
            crumbs.append((piece['text'], style))
        if self.hover and self.hover[0] == 'tip':
            text = ' %s ' % self.tip_case(self.hover[1])
            end = min(width, self.hover[2])
            start = max(0, end - cells(text))
            crumbs = splice(fill_parts(crumbs, width), start, end - start,
                            [(text, {'fg': DARK, 'bg': LABEL_FILL, 'bold': True})], width)
        return [cross, disks, paint(crumbs, width), paint(self.field_parts(width), width), self.rule_row(width)]

    def field_geometry(self, width):
        """The field's row: the cells of the magnifier, of the field, where ⏎ && || stand, and ‖ then ×."""
        mark = tool_label('\uf002', True) if self.icons == 'nerd' else '🔎'
        mark = ' ' + mark
        paused = bool(self.filter and self.filter['paused'] and not self.filter['done'])
        pause = ' ▸ ' if paused else ' ‖ '
        tail = cells(pause) + cells(' × ') if self.filter else 0
        field = max(4, width - cells(mark) - tail)
        shown = self.text or HINT
        at = cells(mark) + max(0, min(cells(shown) + 1, field - 9))
        return mark, field, at, pause

    def field_parts(self, width):
        mark, field, at, pause = self.field_geometry(width)
        if self.text:
            shown = fit_left(self.text, field - 1 if self.focused else field)
            text = [(shown, {})] + ([(' ', {'reverse': True})] if self.focused else [])
        elif self.focused:
            text = [(' ', {'reverse': True}), (HINT, {'dim': True})]
        else:
            text = [(HINT, {'dim': True})]
        parts = [(mark, {'fg': FILE_COLOR})] + fill_parts(text, field)
        search = FLASH_COLOR if self.is_flashed('search') else FILE_COLOR
        controls = [(' ⏎ ', {'fg': search, 'bold': True}),
                    ('&& ', {'fg': FLASH_COLOR if self.is_flashed('and') else JOIN_COLOR, 'bold': True}),
                    ('|| ', {'fg': FLASH_COLOR if self.is_flashed('or') else JOIN_COLOR, 'bold': True})]
        parts = splice(parts, at, 9, controls, cells(mark) + field)
        if self.filter:
            flt = self.filter
            busy = not flt['done'] and not flt['paused']
            held = flt['paused'] and not flt['done']
            color = FLASH_COLOR if held else FILE_COLOR if busy else UNFILTER_IDLE_COLOR
            parts += [(pause, {'fg': color, 'bold': busy or held}), (' × ', {'fg': CLOSE_COLOR, 'bold': True})]
        return parts

    def rule_row(self, width):
        if self.filter is None:
            return paint([('─' * width, {'dim': True})], width)
        with self.lock:
            note = filter_note(self.filter)
        line = ('─' + fit(note, max(1, width - 2))).ljust(width, '─')
        return paint([(line, {'fg': FILE_COLOR})], width)

    def row_parts(self, row, selected, hovered, width):
        """A row of the tree as (text, style) parts of exactly `width` cells (tree.tsx and treeLine)."""
        indent = '  ' * row['depth']
        kind = row['kind']
        if kind == 'note':
            return fill_parts([(fit(indent + row['name'], width), {'dim': True, 'italic': True})], width)
        if kind == 'link':
            text = fit('%s↪ %s' % (indent, row['name']), width)
            style = {'fg': DARK, 'bg': FILE_COLOR, 'bold': True} if row.get('found') else {'dim': True}
            return fill_parts([(text, style)], width)
        is_dir = kind == 'dir'
        here = bool(row['here'])
        key = key_of(row['path'])
        label = ('%s%s %s%s' % (indent, '▾' if row['open'] else '▸', row['name'], ' ●' if here else '')) if is_dir \
            else '%s  %s' % (indent, row['name'])
        cut = fit(label, width)
        name_at = len(indent) + 2
        shown = len(cut) - 1 if len(cut) < name_at + len(row['name']) else len(cut)
        marks = []
        if self.filter and row.get('match'):
            marks = [(start + name_at, min(end + name_at, shown))
                     for start, end in pattern_spans(self.filter['pattern'], row['name'], is_dir)]
            marks = [(start, end) for start, end in marks if start < end]
        color = (HERE_COLOR if here else DIR_COLOR) if is_dir else FILE_COLOR
        fill = DIR_COLOR if is_dir else FILE_COLOR
        mark = FLASH_COLOR if self.is_flashed('row:' + key) or self.viewed == key \
            else FILE_COLOR if row.get('found') else None
        filled = mark is not None or selected
        hover = hovered and not filled and not self.holds
        background = fill if hover else mark or (fill if selected else None)
        bold = here and is_dir
        text = cut + ' ' * max(0, width - cells(cut))
        if marks:
            pieces, at = [], 0
            for start, end in marks:
                if start > at:
                    pieces.append((text[at:start], False))
                pieces.append((text[start:end], True))
                at = end
            if at < len(text):
                pieces.append((text[at:], False))
            parts = [(piece, {'fg': DARK if filled or hover else MATCH_COLOR if match else color, 'bg': background,
                              'bold': match or bold}) for piece, match in pieces]
        else:
            parts = [(text, {'fg': DARK if filled or hover else color, 'bg': background, 'bold': filled or bold})]
        if selected:
            parts = splice(parts, width - cells(MORE_MARK), cells(MORE_MARK),
                           [(MORE_MARK, {'fg': DARK, 'bg': mark or fill, 'bold': True})], width)
        return fill_parts(parts, width)

    def menu_box(self, rows):
        """Where the open menu stands, in the tree's cells: under its row, or over it where the room under is
        short, from the cell it was asked at, kept within the tree. None while no menu is open, or once its row
        is no longer where it was."""
        if self.menu is None or self.holds:
            return None
        at = self.menu['at']
        index = self.scroll + at
        if not (0 <= index < len(rows)) or rows[index]['kind'] == 'note' \
                or key_of(rows[index]['path']) != key_of(self.menu['path']):
            self.menu = None
            return None
        items = self.tool_rows(self.menu['path'], self.menu['dir'])
        tree = self.tree_width()
        longest = max(cells(item[3]) for item in items)
        width = min(tree, longest + MENU_EDGE)
        height = len(items) + 2
        room = self.room()
        top = at + 1 if at + 1 + height <= room else at - height if at - height >= 0 else max(0, room - height)
        left = max(0, min(tree - width, self.menu['x']))
        return {'items': items, 'left': left, 'top': top, 'width': width, 'height': height, 'longest': longest}

    def menu_lines(self, box):
        frame = {'fg': FRAME_COLOR}
        inner = box['width'] - 2
        lines = [[('╭' + '─' * inner + '╮', frame)]]
        for index, (tool, icon, color, label, enabled) in enumerate(box['items']):
            shown = TOOL_GLYPHS[tool] if self.icons == 'nerd' and tool != 'open' else icon
            glyph = self.icons == 'nerd' and tool != 'open'
            hover = enabled and self.hover == ('item', index)
            tone = color if enabled else IDLE_COLOR
            back = {'bg': color, 'fg': DARK} if hover else {}
            text = label + ' ' * (box['longest'] - cells(label)) + ' '
            body = [(' %s  ' % tool_label(shown, glyph), dict({'fg': tone, 'bold': True}, **back)),
                    (text, dict({'fg': None if enabled else IDLE_COLOR}, **back))]
            lines.append([('│', frame)] + fill_parts(body, inner) + [('│', frame)])
        lines.append([('╰' + '─' * inner + '╯', frame)])
        return lines

    def draw(self, left, height, width):
        """The whole rectangle of the panel, every cell of it."""
        self.left, self.height, self.width = left, height, width
        rows = self.rows()
        self.resolve_scroll(rows)
        room = self.room()
        tree = self.tree_width()
        lines = self.head_lines(width)
        chosen = key_of(self.selected) if self.selected else None
        start, size = thumb_of(len(rows), self.scroll, room)
        box = self.menu_box(rows)
        menu = self.menu_lines(box) if box else []
        for index in range(room):
            at = self.scroll + index
            if at < len(rows):
                row = rows[at]
                has_fill = row['kind'] in ('dir', 'file')
                parts = self.row_parts(row, has_fill and key_of(row['path']) == chosen,
                                       has_fill and self.hover == ('row', index), tree)
            else:
                parts = [(' ' * tree, {})]
            if box and box['top'] <= index < box['top'] + box['height']:
                parts = splice(parts, box['left'], box['width'], menu[index - box['top']], tree)
            thumb = size > 0 and start <= index < start + size
            parts = parts + [(' █', {'fg': DIR_COLOR if thumb else TRACK_COLOR})]
            lines.append(paint(parts, width))
        lines = lines[:height] + [paint([], width)] * max(0, height - len(lines))
        out = ['\x1b7']
        for index, line in enumerate(lines):
            out.append('\x1b[%d;%dH%s' % (index + 1, left, line))
        out.append('\x1b8')
        return ''.join(out)

    # ---- Mouse

    def drop_clip(self):
        """A control pressed lets go of what 📋 took: 📋 and 📥 go one right after the other."""
        self.clip = None

    def forget_found(self):
        """Any press takes the mark off the path the field found and off the file the viewer shows: the yellow
        fill is the pointer's alone from then on. The tree stays where it was drawn."""
        if self.found is not None:
            self.centered = False
        self.found = None
        self.viewed = None

    def scroll_by(self, by):
        rows = self.rows()
        room = self.room()
        # Never before the first row: a negative one asks for the session's folder in the middle.
        top = window_top(rows, max(0, window_top(rows, -1 if self.centered else self.scroll, room) + by), room)
        self.centered = False
        self.scroll = top

    def toggle(self, row):
        """A folder pressed: open, it closes; closed, it opens and is read afresh."""
        if row['kind'] != 'dir':
            return
        one = key_of(row['path'])
        if self.filter is not None:
            return self.toggle_filtered(row, one)
        if one in self.expanded:
            self.expanded.discard(one)
            return
        self.expanded.add(one)
        # Every folder still open under it read afresh: what came and went while it was closed shows. Another
        # machine's keeps what it had until the fresh one comes.
        remote = is_remote(row['path'])
        sep = '/' if remote else os.sep
        base = one if one.endswith(sep) else one + sep
        for key in [key for key in self.expanded if key == one or key.startswith(base)]:
            if remote:
                self.load(key)
            else:
                self.cache.pop(key, None)

    def toggle_filtered(self, row, one):
        flt = self.filter
        if row['open']:
            flt['closed'].add(one)
            flt['opened'].discard(one)
            return
        flt['closed'].discard(one)
        if any(other['kind'] == 'dir' and other['open'] and key_of(other['path']) == one
               for other in self.filter_rows()):
            return
        # A folder that holds nothing found: it opens there with all it holds, read afresh; the filter stays on.
        self.forget(row['path'])
        flt['opened'].add(one)

    def among(self, path):
        """The files the filter found in the folder of `path`, for the viewer's arrows; None when it did not find it."""
        if self.filter is None:
            return None
        with self.lock:
            found = [one for one in self.filter['paths'] if not one.endswith('/')]
        found = [one if is_remote(one) else os.path.normpath(one) for one in found]
        if key_of(path) not in {key_of(one) for one in found}:
            return None
        folder = key_of(folder_of(path))
        return [one for one in found if key_of(folder_of(one)) == folder]

    def click(self, x, y, button, ctrl=False):
        """A press at the terminal cell (x, y), 1-based. Returns what the host must do, or None."""
        col = x - self.left
        if y < 1 or y > self.height or col < 0 or col >= self.width:
            return None
        if self.holds:
            return None
        if button in (64, 65):
            self.scroll_by(-WHEEL_STEP if button == 64 else WHEEL_STEP)
            return None
        if button not in (0, 2):
            return None
        if y != FIELD_ROW:
            self.focused = False
        if y <= HEAD_ROWS:
            if button != 0:
                return None
            if y == CLOSE_ROW:
                return ('close',) if col >= self.width - cells(CLOSE_MARK) else None
            if y == DISKS_ROW:
                return self.press_tab(col)
            if y == PATH_ROW:
                return self.press_crumb(col)
            if y == FIELD_ROW:
                return self.press_field(col)
            return None
        if col >= self.tree_width():
            self.press_bar(y - HEAD_ROWS - 1)
            return None
        return self.press_row(col, y - HEAD_ROWS - 1, button == 2 or ctrl)

    def press_tab(self, col):
        for start, end, kind, argument, _ in self.tabs(self.width):
            if start <= col < end:
                self.drop_clip()
                self.forget_found()
                if kind == 'reveal':
                    shown = self.shown_path()
                    if is_remote(shown):
                        return ('say', '%s está en otra máquina: %s no la abre desde acá' % (shown, SYSTEM_NAME))
                    return ('reveal', shown if os.path.isdir(shown) else os.path.dirname(shown))
                if kind == 'collapse':
                    self.flash('collapse')
                    self.collapse()
                else:
                    self.switch_drive(argument)
                return None
        return None

    def collapse(self):
        """Collapses every disk: the session's stays open down to its folder, the others close but their root."""
        home = self.drive_for(self.cwd)
        chain = [key_of(one) for one in chain_of(self.cwd, home)] if home else []
        root = key_of(self.drive)
        self.expanded = set(chain if root in chain else chain + [root])
        self.centered = self.drive == home
        self.scroll = 0
        self.found = None

    def switch_drive(self, drive):
        """A disk pressed: its tree is shown, its root open; each disk keeps what was open in it. The session's
        disk shows the session's folder in the middle again; another, its top. Another machine's opens down to
        its person's folder."""
        previous = self.drive
        pattern = self.filter['pattern'] if self.filter is not None else None
        self.centered = self.drive_for(self.cwd) == drive
        self.scroll = 0
        self.expanded.add(key_of(drive))
        self.drive = drive
        if pattern and drive != previous:
            self.text = pattern
            self.search(pattern)
        elif is_remote(drive) and pattern is None:
            threading.Thread(target=self.open_home, args=(drive,), daemon=True).start()

    def open_home(self, drive):
        home = remote_home(drive)
        if home and home != '/' and self.drive == drive and self.filter is None:
            self.navigate(drive[:-1] + home)

    def press_crumb(self, col):
        for piece in self.crumbs(self.width):
            if piece['path'] is not None and piece['at'] <= col < piece['at'] + piece['width']:
                self.drop_clip()
                self.forget_found()
                return self.navigate(piece['path'])
        return None

    def press_field(self, col):
        mark, field, at, pause = self.field_geometry(self.width)
        if self.filter and col >= self.width - 3:
            self.drop_clip()
            self.forget_found()
            self.clear()
            return None
        if self.filter and col >= self.width - 6:
            self.drop_clip()
            self.forget_found()
            self.pause()
            return None
        if at <= col < at + 9 and col >= cells(mark):
            self.drop_clip()
            self.forget_found()
            if col < at + 3:
                self.flash('search')
                return self.submit()
            operator = '&&' if col < at + 6 else '||'
            self.flash('and' if operator == '&&' else 'or')
            self.text = joined_field(self.text, operator)
        self.focused = True
        return None

    def press_bar(self, index):
        """The scroll bar: a press on its track brings the thumb's middle there, and held it follows the pointer."""
        rows = self.rows()
        room = self.room()
        start, size = thumb_of(len(rows), self.scroll, room)
        if size == 0:
            return
        y = index + 0.5
        self.grab = y - start if start <= y < start + size else size / 2
        self.drag_bar(index)

    def drag_bar(self, index):
        rows = self.rows()
        room = self.room()
        start, size = thumb_of(len(rows), self.scroll, room)
        if size == 0 or self.grab is None:
            return
        span = room - size
        place = max(0, min(span, index + 0.5 - self.grab))
        top = int(place / span * (len(rows) - room) + 0.5) if span > 0 else 0
        self.centered = False
        self.scroll = max(0, min(len(rows) - room, top))

    def press_row(self, col, index, asks_menu):
        rows = self.rows()
        box = self.menu_box(rows)
        if box:
            if box['left'] <= col < box['left'] + box['width'] and box['top'] <= index < box['top'] + box['height']:
                # On a tool: it is done, and the menu closes. On the frame, nothing.
                item = index - box['top'] - 1
                if not 0 <= item < len(box['items']) or asks_menu or col in (box['left'], box['left'] + box['width'] - 1):
                    return None
                tool, path = box['items'][item][0], self.menu['path']
                self.menu = None
                return ('run', tool, path)
            if not asks_menu:
                self.menu = None
                return None
        at = self.scroll + index
        row = rows[at] if 0 <= at < len(rows) else None
        if row is None or row['kind'] not in ('dir', 'file'):
            # Only a file or a folder is selected: a press on a note, a link or the room left under the tree lets go.
            self.selected = None
            self.menu = None
            self.forget_found()
            return None
        path = row['path']
        if asks_menu or (self.selected and key_of(self.selected) == key_of(path) and col >= self.tree_width() - cells(MORE_MARK)):
            self.choose(path)
            self.menu = {'path': path, 'dir': row['kind'] == 'dir', 'at': index,
                         'x': col if asks_menu else self.tree_width()}
            self.forget_found()
            return None
        self.choose(path)
        self.menu = None
        self.forget_found()
        if row['kind'] == 'dir' and 2 * row['depth'] <= col < 2 * row['depth'] + 2:
            self.toggle(row)
            return None
        before, was = self.last_press
        now = time.monotonic()
        if was == key_of(path) and now - before <= DOUBLE_CLICK:
            self.last_press = (0.0, None)
            if row['kind'] == 'file':
                return self.view(path)
            self.toggle(row)
            return None
        self.last_press = (now, key_of(path))
        return None

    def view(self, path):
        """A file pressed twice: the viewer shows it, and its row is green while the popup is up."""
        self.viewed = key_of(path)
        return ('view', path, self.among(path))

    def pointer(self, x, y, left_down=False):
        """The pointer at the terminal cell (x, y): what is under it is filled, a crumb underlined, and the
        scroll bar's thumb follows it while held. True when the panel has to be drawn again."""
        if self.grab is not None:
            if not left_down:
                self.grab = None
                return True
            before = self.scroll
            self.drag_bar(y - HEAD_ROWS - 1)
            return self.scroll != before
        found = None
        col = x - self.left
        if 1 <= y <= self.height and 0 <= col < self.width and not self.holds:
            if y in (CLOSE_ROW, DISKS_ROW, FIELD_ROW) and self.labels:
                found = self.tip_at(col, y)
            elif y == PATH_ROW:
                for index, piece in enumerate(self.crumbs(self.width)):
                    if piece['path'] is not None and piece['at'] <= col < piece['at'] + piece['width']:
                        found = ('crumb', index)
            elif y > HEAD_ROWS and col < self.tree_width():
                index = y - HEAD_ROWS - 1
                rows = self.rows()
                box = self.menu_box(rows)
                if box and box['left'] < col < box['left'] + box['width'] - 1 and box['top'] < index < box['top'] + box['height'] - 1:
                    item = index - box['top'] - 1
                    found = ('item', item) if box['items'][item][4] else None
                elif not (box and box['left'] <= col < box['left'] + box['width'] and box['top'] <= index < box['top'] + box['height']):
                    at = self.scroll + index
                    if 0 <= at < len(rows) and rows[at]['kind'] in ('dir', 'file'):
                        found = ('row', index)
        if found == self.hover:
            return False
        self.hover = found
        return True

    def tip_at(self, col, y):
        """('tip', name, end) for the header control under cell `col` of row `y` (⚙ → Etiquetas): its name is
        shown on the path's row, ending where the control ends, as Claude Code's explorer names them."""
        if y == CLOSE_ROW:
            return ('tip', 'cerrar', self.width) if col >= self.width - cells(CLOSE_MARK) else None
        if y == DISKS_ROW:
            names = {'collapse': 'colapsar', 'reveal': 'Abrir con ' + SYSTEM_NAME}
            for start, end, kind, _, _ in self.tabs(self.width):
                if kind in names and start <= col < end:
                    return ('tip', names[kind], end)
            return None
        mark, field, at, pause = self.field_geometry(self.width)
        if self.filter and col >= self.width - 3:
            return ('tip', 'limpiar filtro', self.width)
        if self.filter and col >= self.width - 6:
            flt = self.filter
            if flt['done']:
                return None
            return ('tip', 'seguir' if flt['paused'] else 'pausar', self.width - 3)
        if at <= col < at + 9 and col >= cells(mark):
            index = (col - at) // 3
            return ('tip', ('buscar', 'y (&&)', 'o (||)')[index], at + 3 * index + 3 - (index > 0))
        return None

    def release(self):
        """The left button came up: the scroll bar's thumb is let go."""
        self.grab = None

    @contextlib.contextmanager
    def holding(self):
        """While a dialog of the explorer is up it holds still: no press, no pointer, no menu."""
        self.holds += 1
        self.hover = None
        self.changed()
        try:
            yield
        finally:
            self.holds -= 1
            self.changed()

    # ---- Keys and the filter

    def clear(self):
        """Takes the filter off and empties the field: the whole tree is back."""
        self.stop_search()
        self.filter = None
        self.text = ''
        self.centered = True

    def key(self, key):
        """One key, while the field has the keyboard or a menu is open."""
        if self.menu is not None and not self.focused:
            if key == '\x1b':
                self.menu = None
                return None
            return ('agy', key)
        if not self.focused:
            return None
        if key == '\x1b':
            self.focused = False
            if not self.text:
                self.clear()
        elif key == '\r':
            return self.submit()
        elif key in ('\x7f', '\x08'):
            self.text = self.text[:-1]
        elif key == '\x15':
            self.text = ''
        elif key in ('\x1b[A', '\x1b[B'):
            self.move(-1 if key == '\x1b[A' else 1)
        elif not key.startswith('\x1b'):
            self.text += ''.join(sign for sign in key if sign >= ' ' and sign != '\x7f')
        return None

    def move(self, step):
        rows = [row for row in self.rows() if row['kind'] in ('dir', 'file')]
        keys = [key_of(row['path']) for row in rows]
        chosen = key_of(self.selected) if self.selected else None
        where = keys.index(chosen) if chosen in keys else -1 if step > 0 else 0
        self.choose(rows[max(0, min(len(rows) - 1, where + step))]['path'])
        self.want_visible = True

    def submit(self):
        """The field's Enter: a path is gone to, anything else filters the folder shown."""
        text = self.text
        if is_path_text(text):
            return self.go_to_path(text)
        pattern = filter_pattern(text)
        if not pattern:
            self.clear()
            return None
        self.text = pattern
        self.search(pattern)
        return None

    def go_to_path(self, text):
        pasted = pasted_path(text)
        if not pasted:
            return None
        absolute = re.match(r'^[A-Za-z]:/', pasted) or pasted.startswith('/') or is_remote(pasted)
        path = pasted if absolute else os.path.join(self.cwd, pasted if POSIX else pasted.replace('/', '\\'))
        if not is_remote(path):
            path = os.path.normpath(path if POSIX else path.replace('/', '\\'))
            if not (path.startswith('/') if POSIX else re.match(r'^[A-Za-z]:|^\\\\', path)):
                return ('say', '%s no está en ninguno de los discos del explorador' % pasted)
        return self.navigate(path)

    def search(self, pattern):
        """Looks for `pattern` in the folder shown (filter_folder) and all under it, in a thread, as find_files.py
        says it; on another machine's disk remote.py runs it there."""
        folder = self.filter_folder()
        key = key_of(self.shown_path())
        rests = key if self.is_resting(key) else None
        self.stop_search()
        flt = {'pattern': pattern, 'folder': folder, 'rests': rests, 'paths': [], 'seen': 0, 'done': False, 'paused': False, 'cut': False,
               'closed': set(), 'opened': set(), 'hold': None}
        with self.lock:
            self.filter = flt
            self.generation += 1
            generation = self.generation
        self.scroll = 0
        self.centered = False
        token = uuid.uuid4().hex
        remote = remote_of(folder)
        if remote:
            argv = [speedy.python(), os.path.join(speedy.HOOKS, 'remote.py'), 'find']
            env = {'SPEEDY_HOST': remote[0], 'SPEEDY_ROOT': remote[1], 'SPEEDY_PATTERN': pattern, 'SPEEDY_MOST': SEARCH_MOST,
                   'SPEEDY_TOKEN': token}
            flt['hold'] = {'host': remote[0], 'token': token}
        else:
            argv = [speedy.python(), os.path.join(speedy.HOOKS, 'find_files.py')]
            pause = os.path.join(speedy.CONTROL_DIR, 'find-%s.txt' % token)
            env = {'SPEEDY_ROOT': folder, 'SPEEDY_FIRST': self.cwd, 'SPEEDY_PATTERN': pattern,
                   'SPEEDY_MOST': SEARCH_MOST, 'SPEEDY_PAUSE': pause}
            flt['hold'] = {'file': pause}
        try:
            process = speedy.spawn(argv, env)
        except OSError:
            flt['done'] = True
            return
        self.process = process
        self.thread = threading.Thread(target=self.read_search, args=(generation, process, flt), daemon=True)
        self.thread.start()

    def read_search(self, generation, process, flt):
        last, every = 0.0, CHANGED_EVERY
        for line in speedy.lines_of(process):
            try:
                said = json.loads(line)
            except ValueError:
                continue
            if not isinstance(said, dict):
                continue
            with self.lock:
                if generation != self.generation:
                    return
                flt['paths'].extend(path for path in said.get('paths') or [] if isinstance(path, str))
                flt['seen'] = max(flt['seen'], said.get('seen', 0) if isinstance(said.get('seen'), int) else 0)
                if said.get('done'):
                    flt['done'], flt['cut'] = True, bool(said.get('cut'))
            if said.get('done') or time.monotonic() - last >= every:
                every = self.rows_ready(generation)
                last = time.monotonic()
                self.changed()
        with self.lock:
            if generation != self.generation:
                return
            flt['done'] = True
        self.rows_ready(generation)
        self.changed()

    def rows_ready(self, generation):
        """The filter's rows made here, in the search's thread, before the panel is drawn with them (the host
        draws holding its lock, and keys and the pointer wait on it); how long to wait before the next: thrice
        what making them took, so a search of thousands leaves the pointer and ‖ their time."""
        start = time.monotonic()
        if generation == self.generation:
            self.rows()
        return max(CHANGED_EVERY, 3 * (time.monotonic() - start))

    def pause(self):
        """‖ beside the filter's ×: the search waits where it is, and the tree keeps what was found; pressed
        again, as ▸, it goes on from there."""
        flt = self.filter
        if flt is None or flt['done'] or not flt['hold']:
            return
        flt['paused'] = not flt['paused']
        word = '1' if flt['paused'] else '0'
        hold = flt['hold']
        if hold.get('file'):
            try:
                os.makedirs(os.path.dirname(hold['file']), exist_ok=True)
                with open(hold['file'], 'w', encoding='ascii') as file:
                    file.write(word)
            except OSError:
                pass
        else:
            threading.Thread(target=ask_remote, args=('pause', '', {'SPEEDY_HOST': hold['host'],
                                                                     'SPEEDY_TOKEN': hold['token'],
                                                                     'SPEEDY_PAUSED': word}), daemon=True).start()

    def stop_search(self):
        with self.lock:
            self.generation += 1
        process, self.process = self.process, None
        speedy.kill(process)
        hold = self.filter['hold'] if self.filter else None
        if hold and hold.get('file'):
            try:
                os.remove(hold['file'])
            except OSError:
                pass

    def close(self):
        self.stop_search()

    def mark_viewed(self, path):
        """The file the viewer shows now, green: the one a popup's arrows went to too."""
        self.viewed = key_of(path)
        self.changed()

    def unmark_viewed(self, path=None):
        """The popup closed: its file is no more the one looked at, and the folder it is in is the row selected."""
        if self.viewed is None:
            return
        if path is None or key_of(path) == self.viewed:
            self.viewed = None
            if path is not None and not is_remote(path):
                self.selected = folder_of(path)
                if self.filter:
                    self.filter['rests'] = key_of(self.selected)
            self.changed()

    # ---- Tools

    def is_disk(self, path):
        return key_of(path) == key_of(drive_of(path))

    def tool_rows(self, path, is_dir=None):
        """A row's menu: [(tool, icon, color, label, enabled)], as Claude's explorer lists them."""
        if is_dir is None:
            is_dir = os.path.isdir(path)
        is_disk = self.is_disk(path)
        far = is_remote(path)
        rows = []
        for tool, emoji, color in EXPLORER_TOOLS:
            if not is_dir and tool in ('mkdir', 'paste', 'work'):
                continue
            if is_dir and tool == 'open':
                continue
            if tool == 'work' and far:
                continue
            what = 'carpeta' if is_dir else 'archivo'
            label = {'open': 'Abrir archivo', 'mkdir': 'Crear carpeta', 'copy': 'Copiar ' + what,
                     'path': 'Copiar path', 'rename': 'Renombrar ' + what, 'trash': 'Borrar ' + what,
                     'work': 'Cambiar espacio de trabajo',
                     'info': 'Info del disco' if is_disk else 'Info de la carpeta' if is_dir
                     else 'Info del archivo',
                     'paste': 'Pegar' + ('' if not self.clip else ' carpeta' if self.clip[1] == 'dir'
                                         else ' archivo')}[tool]
            enabled = True
            icon = emoji
            if is_disk and tool in DISK_IDLE_TOOLS:
                label, enabled = '%s: no se hace con un disco' % label.split(' ')[0], False
            elif tool == 'paste' and not self.clip:
                label, enabled, icon = 'Pegar: primero copiá algo', False, PASTE_IDLE_MARK
            rows.append((tool, icon, color, label, enabled))
        return rows

    def dialog(self, mode, path, kind='file', target='', name='', only=''):
        """What hooks/dialog.ps1 answers, as (word, rest); ('cancel', '') when it said nothing. The explorer holds
        still while it is up."""
        env = dict(speedy.sign_env(self.cwd), SPEEDY_FILE=path, SPEEDY_MODE=mode, SPEEDY_KIND=kind,
                   SPEEDY_TARGET=target, SPEEDY_NAME=name, SPEEDY_ONLY=only, SPEEDY_INFO='')
        with self.holding():
            out = speedy.dialog_said(env, sta=True)
        said = next((line.strip() for line in out.splitlines() if line.strip()), 'cancel')
        word, _, rest = said.partition(' ')
        return word, rest

    def asked_name(self, rest):
        name = speedy.from_base64(rest).strip()
        if not name or FILE_NAME_BAD.search(name) or name in ('.', '..'):
            return ''
        return name

    def say(self, text):
        if self.notify:
            self.notify(text)

    def fetch(self, path):
        """A file of another machine as the viewer and the clipboard read it: its copy here, '' when it could not be
        fetched."""
        remote = remote_of(path)
        if not remote:
            return path
        self.say('trayendo %s de %s…' % (name_of(path), remote[0]))
        file = said_field(ask_remote('fetch', path, timeout=None), 'file')
        if isinstance(file, str) and file:
            return file
        self.say('no pude traer %s de %s' % (name_of(path), remote[0]))
        return ''

    def info_rows(self, path, brief=False):
        """What ℹ shows of a file or a folder: file_info.py's rows, remote.py's on another machine (the machine's
        name first)."""
        remote = remote_of(path)
        if not remote:
            return speedy.file_info(path, brief)
        said = ask_remote('info', path, {'SPEEDY_BRIEF': '1'} if brief else None)
        found = said_field(said, 'rows')
        rows = [(str(row[0]).replace('\n', ' '), str(row[1]).replace('\n', ' ')) for row in
                (found if isinstance(found, list) else []) if isinstance(row, list) and len(row) == 2]
        return ([('Máquina', remote[0])] if rows and not brief else []) + rows

    def run_tool(self, tool, path):
        """Does a row's tool. It can wait for a dialog, so the host calls it off its main thread."""
        path = path if is_remote(path) else os.path.normpath(path)
        self.forget_found()
        is_dir = self.is_disk(path) or kind_at(path) == 'dir'
        if tool == 'open':
            if is_dir:
                return self.navigate(path)
            return self.view(path)
        if tool == 'info':
            self.flash('row:' + key_of(path))
            return ('info', path)
        # Any tool but 📋 and 📥 lets go of what 📋 took: 📥 pastes right after 📋 alone.
        if tool != 'copy':
            if tool != 'paste':
                self.drop_clip()
        if tool in DISK_IDLE_TOOLS and self.is_disk(path):
            return ('say', DISK_SAID)
        if tool in ('copy', 'path', 'mkdir', 'work'):
            self.flash('row:' + key_of(path))
        if tool == 'path':
            return ('path', there_of(remote_of(path)[1]) if is_remote(path) else path)
        if tool == 'work':
            return ('workspace', path) if is_dir and not is_remote(path) else None
        if tool == 'mkdir':
            return self.make_folder(path if is_dir else folder_of(path))
        if tool == 'copy':
            return self.copy(path, 'dir' if is_dir else 'file')
        if tool == 'paste':
            return self.paste(path if is_dir else folder_of(path))
        if tool == 'rename':
            return self.rename(path, is_dir)
        if tool == 'trash':
            return self.trash(path, is_dir)
        return None

    def refresh(self, *folders):
        for folder in folders:
            if is_remote(folder):
                self.cache[key_of(folder)] = remote_listing(folder)
            else:
                self.forget(folder)
        self.changed()

    def make_folder(self, folder):
        word, rest = self.dialog('mkdir', folder, kind='dir')
        name = self.asked_name(rest) if word == 'mkdir' else ''
        if not name:
            return None
        new = join(folder, name)
        if is_remote(new):
            if kind_at(new):
                return ('say', 'ya hay un %s en esa carpeta' % name)
            said = remote_said('mkdir', new)
            if said == 'exists':
                return ('say', 'ya hay un %s en esa carpeta' % name)
            if said != 'made':
                return ('say', 'no pude crear la carpeta %s' % name)
        else:
            try:
                os.makedirs(new)
            except OSError:
                return ('say', 'no pude crear la carpeta %s' % name)
        self.expanded.add(key_of(folder))
        self.selected = new
        self.want_visible = True
        self.refresh(folder)
        return None

    def copy(self, path, kind):
        remote = remote_of(path)
        if remote and kind == 'dir':
            # A folder of another machine is not brought here to be taken: 📥 brings it where it is pasted.
            self.clip = (path, 'dir')
            return ('say', 'la carpeta %s de %s está lista para pegar con 📥' % (name_of(path) or remote[0], remote[0]))
        file = self.fetch(path) if remote else path
        if not file:
            return None
        env = {'SPEEDY_FILE': file}
        if speedy.MAC:
            # The file on the clipboard as Finder's Copy leaves it (register.tsx: MAC.copyFile).
            out = speedy.run(['osascript', '-e', 'on run argv', '-e', 'set the clipboard to (POSIX file (item 1 of argv))',
                              '-e', 'return "copied"', '-e', 'end run', file], env)
        else:
            script = ('Add-Type -AssemblyName System.Windows.Forms; '
                      '$c = New-Object System.Collections.Specialized.StringCollection; [void]$c.Add($env:SPEEDY_FILE); '
                      "[System.Windows.Forms.Clipboard]::SetFileDropList($c); 'copied'")
            out = speedy.run([speedy.powershell(), '-NoProfile', '-NonInteractive', '-STA', '-Command', script], env)
        self.clip = (path, kind)
        if remote:
            # Its copy here goes to the clipboard, and its path there into the prompt.
            if 'copied' in out:
                return ('insert', path, 'la ruta de %s en %s está en el prompt y una copia suya en el portapapeles; '
                                        'pegala en una carpeta' % (name_of(path), remote[0]))
            return ('insert', path, 'la ruta de %s en %s está en el prompt; no pude copiar el archivo al portapapeles'
                    % (name_of(path), remote[0]))
        if 'copied' not in out:
            return ('say', 'no pude copiar %s' % os.path.basename(path))
        return ('mention', path)

    def names_in(self, folder):
        """The names a folder holds, in lower case."""
        if is_remote(folder):
            listed = remote_listing(folder)
            return {name.lower() for name, _ in listed[0]}
        try:
            return {entry.lower() for entry in os.listdir(folder)}
        except OSError:
            return set()

    def refound(self, old, new=None):
        """What was at `old` was renamed or moved to `new`, or went: what the filter found there follows it, the
        folder it searched too; that one gone, there is nothing left to filter."""
        flt = self.filter
        if not flt:
            return
        if new is None and under(flt['folder'], old):
            self.clear()
            return

        def follow(path):
            plain = path if is_remote(path) else os.path.normpath(path)
            if not under(plain, old):
                return path
            return None if new is None else (new + plain[len(old):]).replace('\\', '/') + ('/' if path.endswith('/') else '')
        with self.lock:
            flt['paths'][:] = [one for one in map(follow, flt['paths']) if one is not None]
            if under(flt['folder'], old):
                flt['folder'] = new + flt['folder'][len(old):]

    def found_too(self, path, kind):
        """A file or a folder put at `path`: with a filter on, it is one of those found when its name matches and it
        is under the folder searched."""
        flt = self.filter
        if not flt or not under(path, flt['folder']) or not find_files().tester(flt['pattern'])(name_of(path), kind == 'dir'):
            return
        one = path.replace('\\', '/') + ('/' if kind == 'dir' else '')
        with self.lock:
            if one not in flt['paths']:
                flt['paths'].append(one)

    def paste(self, folder):
        """📥: what 📋 took last is copied or moved into the folder, once the dialog asked which, and whether for
        sure. Nothing is written over and a folder does not go into itself. It goes across machines too: from
        another machine here, from here to it, or within it; not from one machine to another one."""
        if not self.clip:
            return ('say', 'primero copiá un archivo o una carpeta')
        source, kind = self.clip
        own = name_of(source)
        if not kind_at(source):
            self.clip = None
            return ('say', '%s ya no está donde se copió' % own)
        origin, target_host = remote_of(source), remote_of(folder)
        if origin and target_host and origin[0] != target_host[0]:
            return ('say', 'de %s a %s no se pega: traelo primero a esta máquina' % (origin[0], target_host[0]))
        same = key_of(folder_of(source)) == key_of(folder)
        if kind == 'dir' and not same and under(folder, source):
            return ('say', '%s no puede ir dentro de sí misma' % own)
        name = own
        if same or kind_at(join(folder, name)):
            taken = self.names_in(folder)
            word, rest = self.dialog('rename', source, kind=kind, target=folder,
                                     name=free_name(own, kind == 'dir', taken | {own.lower()}))
            wanted = self.asked_name(rest) if word == 'rename' else ''
            if not wanted:
                return None
            if wanted.lower() == own.lower() or kind_at(join(folder, wanted)):
                return ('say', 'ya hay un %s en esa carpeta' % wanted)
            name = wanted
        verb, _ = self.dialog('paste', source, kind=kind, target=folder, name='' if name == own else name,
                              only='copy' if same else '')
        if verb not in ('copy', 'move') or (same and verb == 'move'):
            return None
        target = join(folder, name)
        if origin or target_host:
            self.say('%s %s…' % ('moviendo' if verb == 'move' else 'copiando', name))
            said = self.paste_across(source, target, verb, origin, target_host)
            if said not in ('done', 'kept'):
                return ('say', 'no pude %s %s' % ('mover' if verb == 'move' else 'copiar', own))
            if said == 'kept':
                self.say('%s se copió a %s, pero no pude quitarlo de donde estaba' % (own, drive_label(folder)))
        else:
            try:
                if verb == 'move':
                    shutil.move(source, target)
                elif kind == 'dir':
                    shutil.copytree(source, target)
                else:
                    shutil.copy2(source, target)
            except (OSError, shutil.Error):
                return ('say', 'no pude %s %s' % ('mover' if verb == 'move' else 'copiar', own))
        if verb == 'move':
            self.clip = None
            self.refound(source, target if self.filter and under(self.filter['folder'], source) else None)
        self.found_too(target, kind)
        self.expanded.add(key_of(folder))
        self.selected = target
        self.want_visible = True
        self.refresh(folder, folder_of(source))
        return None

    def paste_across(self, source, target, verb, origin, there):
        if origin and there:
            return remote_said('paste', source, {'SPEEDY_TARGET': there[1], 'SPEEDY_VERB': verb})
        if origin:
            return remote_said('pull', source, {'SPEEDY_TARGET': target, 'SPEEDY_VERB': verb})
        return remote_said('push', target, {'SPEEDY_FILE': source, 'SPEEDY_VERB': verb})

    def rename(self, path, is_dir):
        word, rest = self.dialog('rename', path, kind='dir' if is_dir else 'file')
        name = self.asked_name(rest) if word == 'rename' else ''
        if not name:
            return None
        folder = folder_of(path)
        new = join(folder, name)
        old_name = name_of(path)
        if name.lower() != old_name.lower() and kind_at(new):
            return ('say', 'ya hay un %s en esa carpeta' % name)
        if is_remote(path):
            said = remote_said('rename', path, {'SPEEDY_NAME': name})
            if said == 'exists':
                return ('say', 'ya hay un %s en esa carpeta' % name)
            if said != 'renamed':
                return ('say', 'no pude renombrar %s' % old_name)
        else:
            try:
                os.rename(path, new)
            except OSError:
                return ('say', 'no pude renombrar %s' % old_name)
        old = key_of(path)
        self.expanded = {one for one in self.expanded if one != old and not one.startswith(old + ('/' if is_remote(path) else os.sep))}
        if self.selected and key_of(self.selected) == old:
            self.selected = new
        if self.clip and key_of(self.clip[0]) == old:
            self.clip = None
        self.refound(path, new)
        self.want_visible = True
        self.refresh(folder)
        return None

    def trash(self, path, is_dir):
        word, _ = self.dialog('delete', path, kind='dir' if is_dir else 'file')
        if word != 'delete':
            return None
        name = name_of(path)
        if is_remote(path):
            if remote_said('trash', path) != 'trashed':
                return ('say', 'no pude borrar %s' % name)
        else:
            if speedy.MAC:
                # Finder's trash, where Put Back brings it again (register.tsx: MAC.trash).
                speedy.run(['osascript', '-e', 'on run argv', '-e',
                            'tell application "Finder" to delete (POSIX file (item 1 of argv) as alias)', '-e',
                            'return "deleted"', '-e', 'end run', path], {'SPEEDY_FILE': path})
            else:
                call = 'DeleteDirectory' if is_dir else 'DeleteFile'
                script = ("Add-Type -AssemblyName Microsoft.VisualBasic; "
                          "[Microsoft.VisualBasic.FileIO.FileSystem]::%s($env:SPEEDY_FILE,'OnlyErrorDialogs',"
                          "'SendToRecycleBin')" % call)
                speedy.run([speedy.powershell(), '-NoProfile', '-NonInteractive', '-Command', script],
                           {'SPEEDY_FILE': path})
            if os.path.exists(path):
                return ('say', 'no pude borrar %s' % name)
        folder = folder_of(path)
        old = key_of(path)
        sep = '/' if is_remote(path) else os.sep
        self.expanded = {one for one in self.expanded if one != old and not one.startswith(old + sep)}
        if self.selected and (key_of(self.selected) == old or key_of(self.selected).startswith(old + sep)):
            self.selected = folder
        self.refound(path)
        self.refresh(folder)
        return None
