"""The file explorer of Claude Code's speedy, as a panel on the right of the agy terminal host.

The host narrows agy's pty and gives this panel the columns `left .. left+width-1` and the rows `1 .. height`.
It repaints the panel after every agy output chunk by calling `draw()`, which paints every cell of the
rectangle. Mouse presses reach `click()`, keys reach `key()` while the field has the keyboard (`focused`).
What only the host can do (the popup viewer, the row menu, the prompt) comes back as an action tuple.
The tools that write (mkdir, rename, trash, paste) run here, asking through hooks/dialog.ps1 as Claude's does."""
import json
import os
import re
import shutil
import threading
import time
import unicodedata

import speedy

EXPLORER_MOST = 500
DOUBLE_CLICK = 0.5
SEARCH_MOST = '50000'
CHANGED_EVERY = 0.25
WHEEL_STEP = 3
HEAD_ROWS = 5  # title, disks, path, field, rule: the tree starts under them

HINT = 'filtrar *.pdf o pegar una ruta'
MORE_MARK = ' ⋯ '

DIR_COLOR = '#74c0fc'
FILE_COLOR = '#ffd43b'
HERE_COLOR = '#5fd7ff'
VIEWED_COLOR = '#51cf66'
DIM_COLOR = '#adb5bd'
RULE_COLOR = '#495057'
SELECTED_BACKGROUND = '#343a40'
FIELD_BACKGROUND = '#25282e'
CLOSE_COLOR = '#ff6b6b'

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
DISK_IDLE_TOOLS = ('copy', 'rename', 'trash')
DISK_SAID = 'un disco no se copia, no se renombra ni se borra'

FILE_NAME_BAD = re.compile(r'[\\/:*?"<>|]')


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
    used = 0
    for index in range(len(text)):
        step = cells(text[:index + 1]) - used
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


# ---- Painting -----------------------------------------------------------------------------------------


def rgb(color):
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def sgr(fg=None, bg=None, bold=False, dim=False, italic=False, reverse=False):
    codes = ['0']
    if bold:
        codes.append('1')
    if dim:
        codes.append('2')
    if italic:
        codes.append('3')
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


# ---- Paths --------------------------------------------------------------------------------------------


def drives():
    """The disks of this machine, as `C:\\`."""
    return [letter + ':\\' for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if os.path.exists(letter + ':\\')]


def drive_of(path):
    """The root a path lies under: `C:\\`, or a share's `\\\\host\\share\\`."""
    root = os.path.splitdrive(os.path.abspath(path))[0]
    return root + '\\'


def key_of(path):
    return os.path.normcase(os.path.normpath(path))


def chain_of(path, drive):
    """Each folder from the disk down to `path`, both included."""
    chain = [drive]
    for name in [part for part in path[len(drive):].replace('/', '\\').split('\\') if part]:
        chain.append(os.path.join(chain[-1], name))
    return chain


def drive_label(drive):
    return drive[:2] + '/' if re.match(r'^[A-Za-z]:\\?$', drive) else drive.rstrip('\\')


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
    entries.sort(key=lambda one: (one[1] == 'file', one[0].casefold()))
    return entries[:EXPLORER_MOST], max(0, len(entries) - EXPLORER_MOST), False


# ---- The explorer -------------------------------------------------------------------------------------


class Explorer:
    """The panel's state: the disk shown, what is open, the row selected, the filter and the field."""

    def __init__(self, cwd, changed):
        self.cwd = os.path.normpath(cwd)
        self.changed = changed
        self.focused = False
        self.text = ''
        self.drives = drives()
        self.drive = drive_of(self.cwd)
        if self.drive not in self.drives:
            self.drives.append(self.drive)
        self.expanded = set()
        self.closed = set()
        self.cache = {}
        self.viewed = set()
        self.clip = None
        self.scroll = 0
        self.want_visible = True
        self.last_press = (0.0, None)
        self.left = 1
        self.width = 44
        self.height = 24
        self.filter = None
        self.generation = 0
        self.process = None
        self.thread = None
        self.lock = threading.Lock()
        self.navigate(self.cwd)

    # ---- What is shown

    def listing(self, path):
        one = key_of(path)
        if one not in self.cache:
            self.cache[one] = read_folder(path)
        return self.cache[one]

    def forget(self, path):
        self.cache.pop(key_of(path), None)

    def navigate(self, path):
        """Selects `path` with every folder down to it open, on its own disk."""
        path = os.path.normpath(path)
        drive = drive_of(path)
        if drive != self.drive:
            self.drive = drive
            if drive not in self.drives:
                self.drives.append(drive)
        self.stop_search()
        self.filter = None
        self.text = ''
        chain = chain_of(path, drive)
        for one in chain if os.path.isdir(path) else chain[:-1]:
            self.expanded.add(key_of(one))
        self.selected = path
        self.want_visible = True

    def dir_row(self, path, depth, name=None):
        return {'path': path, 'name': name if name is not None else os.path.basename(path), 'depth': depth,
                'kind': 'dir', 'open': key_of(path) in self.expanded}

    def walk(self, path, depth, rows, name=None):
        """The row of a folder and, when it is open, all it holds."""
        row = self.dir_row(path, depth, name)
        rows.append(row)
        if not row['open']:
            return
        entries, left, error = self.listing(path)
        for entry, kind in entries:
            child = os.path.join(path, entry)
            if kind == 'dir':
                self.walk(child, depth + 1, rows)
            else:
                rows.append({'path': child, 'name': entry, 'depth': depth + 1, 'kind': kind, 'open': False})
        if error:
            rows.append({'path': path, 'name': 'sin permiso', 'depth': depth + 1, 'kind': 'note'})
        elif not entries:
            rows.append({'path': path, 'name': 'vacía', 'depth': depth + 1, 'kind': 'note'})
        elif left:
            rows.append({'path': path, 'name': '… %d más' % left, 'depth': depth + 1, 'kind': 'note'})

    def rows(self):
        rows = []
        if self.filter is None:
            self.walk(self.drive, 0, rows, drive_label(self.drive))
            return rows
        return self.filter_rows()

    def filter_rows(self):
        """The tree of a filter: only what was found and the folders down to it."""
        def make(path):
            return {'path': path, 'dirs': {}, 'files': {}, 'found': False}
        root = make(self.drive)
        disk = key_of(self.drive)
        with self.lock:
            found = list(self.filter['paths'])
        for item in found:
            is_dir = item.endswith('/')
            path = os.path.normpath(item.rstrip('/'))
            if not key_of(path).startswith(disk):
                continue
            names = [part for part in path[len(self.drive):].split('\\') if part]
            file = None if is_dir else (names.pop() if names else None)
            if not names and file is None:
                continue
            node = root
            for name in names:
                one = name.casefold()
                if one not in node['dirs']:
                    node['dirs'][one] = dict(make(os.path.join(node['path'], name)), name=name)
                node = node['dirs'][one]
            if file is not None:
                node['files'][file.casefold()] = (file, os.path.join(node['path'], file))
            else:
                node['found'] = True
        rows = []

        def emit(node, depth, name):
            inside = bool(node['dirs'] or node['files'])
            one = key_of(node['path'])
            is_open = node is root or (one not in self.closed if inside else one in self.expanded)
            if not inside and node is not root and is_open:
                first = len(rows)
                self.walk(node['path'], depth, rows, name)
                rows[first]['found'] = node['found']
                return
            rows.append({'path': node['path'], 'name': name, 'depth': depth, 'kind': 'dir', 'open': is_open,
                         'found': node['found'], 'inside': inside})
            if not is_open:
                return
            for _, child in sorted(node['dirs'].items(), key=lambda one: one[1]['name'].casefold()):
                emit(child, depth + 1, child['name'])
            for _, (file, path) in sorted(node['files'].items()):
                rows.append({'path': path, 'name': file, 'depth': depth + 1, 'kind': 'file', 'open': False,
                             'found': True})
        emit(root, 0, drive_label(self.drive))
        if len(rows) == 1:
            rows.append({'path': self.drive, 'name': '… buscando' if not self.filter['done'] else '(nada coincide)',
                         'depth': 1, 'kind': 'note'})
        return rows

    def tree_height(self):
        return max(0, self.height - HEAD_ROWS)

    def clamp(self, rows):
        self.scroll = max(0, min(self.scroll, len(rows) - self.tree_height()))

    # ---- Drawing

    def tabs(self, width):
        """The disks' buttons and the two at the right: (start, end, kind, argument, text), cells from 0."""
        right = [(' ⊟ ', 'collapse'), (' ↗ ', 'reveal')]
        room = width - sum(cells(text) for text, _ in right)
        out = []
        at = 0
        for drive in self.drives:
            text = ' %s ' % drive_label(drive)
            if at + cells(text) > room:
                break
            out.append((at, at + cells(text), 'drive', drive, text))
            at += cells(text)
        at = max(at, width - sum(cells(text) for text, _ in right))
        for text, kind in right:
            out.append((at, at + cells(text), kind, None, text))
            at += cells(text)
        return out

    def crumbs(self, width):
        """The path of the row selected: [(text, path)] cut from the left to fit, and whether it was cut."""
        chain = chain_of(self.selected, self.drive) if key_of(self.selected).startswith(key_of(self.drive)) \
            else [self.drive]
        items = [(drive_label(chain[0]).rstrip('/'), chain[0])] + [(os.path.basename(one), one) for one in chain[1:]]
        room = width - 1
        start = 0

        def total(skip):
            return sum(cells(text) for text, _ in items[skip:]) + 3 * (len(items) - skip - 1) + (2 if skip else 0)
        while start < len(items) - 1 and total(start) > room:
            start += 1
        return items[start:], start > 0

    def head_rows(self, width):
        """The five rows over the tree."""
        black = '#000000'
        title = paint([(' Explorador ', {'bold': True, 'fg': HERE_COLOR})], width - 3)
        title += paint([(' ✕ ', {'fg': CLOSE_COLOR, 'bold': True})], 3)
        tabs = []
        for start, end, kind, argument, text in self.tabs(width):
            if kind == 'drive':
                style = {'fg': black, 'bg': HERE_COLOR} if argument == self.drive else {'fg': DIM_COLOR}
            else:
                style = {'fg': DIR_COLOR if kind == 'collapse' else HERE_COLOR}
            tabs.append((start, text, style))
        parts = []
        at = 0
        for start, text, style in tabs:
            if start > at:
                parts.append((' ' * (start - at), {}))
            parts.append((text, style))
            at = start + cells(text)
        items, cut = self.crumbs(width)
        crumb = [(' ', {})] + ([('… › ', {'fg': RULE_COLOR})] if cut else [])
        for index, (text, _) in enumerate(items):
            if index:
                crumb.append((' › ', {'fg': RULE_COLOR}))
            last = index == len(items) - 1
            crumb.append((text, {'fg': HERE_COLOR, 'bold': True} if last else {'fg': DIM_COLOR}))
        return [title, paint(parts, width), paint(crumb, width), self.field_row(width), self.rule_row(width)]

    def field_row(self, width):
        tail = ' × ' if self.filter is not None else ''
        room = width - 4 - cells(tail)
        parts = [(' 🔍 ', {'fg': DIM_COLOR})]
        if self.text or self.focused:
            shown = fit_left(self.text, room - 1 if self.focused else room)
            parts.append((shown, {'fg': '#e9ecef'}))
            if self.focused:
                parts.append((' ', {'reverse': True}))
        else:
            parts.append((HINT, {'fg': DIM_COLOR, 'dim': True}))
        parts.append((' ' * max(0, room - sum(cells(text) for text, _ in parts[1:])), {}))
        parts.append((tail, {'fg': CLOSE_COLOR, 'bold': True}))
        return paint(parts, width, bg=FIELD_BACKGROUND)

    def rule_row(self, width):
        note = ''
        if self.filter is not None:
            with self.lock:
                found, done, cut = len(self.filter['paths']), self.filter['done'], self.filter['cut']
            note = ' %s ' % ('buscando… %d' % found if not done else '%d encontrados%s' % (found, ' + cortado'
                                                                                           if cut else ''))
        rule = '─' * 2
        return paint([(rule, {'fg': RULE_COLOR, 'dim': True}), (note, {'fg': DIM_COLOR}),
                      ('─' * width, {'fg': RULE_COLOR, 'dim': True})], width)

    def tree_row(self, row, selected, width):
        indent = '  ' * row['depth']
        if row['kind'] == 'note':
            return paint([(indent + '  ' + row['name'], {'dim': True, 'italic': True})], width)
        bg = SELECTED_BACKGROUND if selected else None
        room = width - (cells(MORE_MARK) if selected else 0)
        here = key_of(row['path']) == key_of(self.cwd)
        if row['kind'] == 'dir':
            mark = '▾ ' if row['open'] else '▸ '
            style = {'fg': HERE_COLOR, 'bold': True} if here else {'fg': DIR_COLOR}
            mark_style = {'fg': DIR_COLOR}
        elif row['kind'] == 'link':
            mark, style, mark_style = '↪ ', {'dim': True}, {'dim': True}
        else:
            mark = '  '
            viewed = key_of(row['path']) in self.viewed
            style = {'fg': VIEWED_COLOR if viewed else FILE_COLOR}
            mark_style = {}
        if row.get('found'):
            style = {'fg': '#000000', 'bg': FILE_COLOR}
        name = fit(row['name'], max(0, room - cells(indent + mark) - (2 if here else 0)))
        parts = [(indent, {}), (mark, mark_style), (name, style)]
        if here and row['kind'] == 'dir':
            parts.append((' ●', {'fg': HERE_COLOR, 'bold': True}))
        used = sum(cells(text) for text, _ in parts)
        parts.append((' ' * max(0, room - used), {}))
        if selected:
            parts.append((MORE_MARK, {'fg': DIM_COLOR}))
        return paint(parts, width, bg=bg)

    def draw(self, left, height, width):
        """The whole rectangle of the panel, every cell of it."""
        self.left, self.height, self.width = left, height, width
        rows = self.rows()
        if self.want_visible:
            self.want_visible = False
            where = next((i for i, row in enumerate(rows) if row['kind'] != 'note'
                          and key_of(row['path']) == key_of(self.selected)), 0)
            if where < self.scroll or where >= self.scroll + self.tree_height():
                self.scroll = max(0, where - self.tree_height() // 2)
        self.clamp(rows)
        lines = self.head_rows(width)
        chosen = key_of(self.selected)
        for index in range(self.scroll, self.scroll + self.tree_height()):
            if index < len(rows):
                row = rows[index]
                lines.append(self.tree_row(row, row['kind'] != 'note' and key_of(row['path']) == chosen, width))
            else:
                lines.append(paint([], width))
        lines = lines[:height] + [paint([], width)] * max(0, height - len(lines))
        out = ['\x1b7']
        for index, line in enumerate(lines):
            out.append('\x1b[%d;%dH%s' % (index + 1, left, line))
        out.append('\x1b8')
        return ''.join(out)

    # ---- Mouse

    def selected_folder(self):
        return self.selected if os.path.isdir(self.selected) else os.path.dirname(self.selected)

    def toggle(self, row):
        if row['kind'] != 'dir':
            return
        one = key_of(row['path'])
        flag = self.closed if row.get('inside') else self.expanded
        flag.symmetric_difference_update({one})
        if flag is self.expanded and one in self.expanded:
            self.forget(row['path'])

    def among(self):
        if self.filter is None:
            return None
        return [row['path'] for row in self.rows() if row.get('found') and row['kind'] == 'file']

    def click(self, x, y, button):
        """A press at the terminal cell (x, y), 1-based. Returns what the host must do, or None."""
        col = x - self.left
        if y < 1 or y > self.height or col < 0 or col >= self.width:
            return None
        if button in (64, 65):
            rows = self.rows()
            self.scroll += -WHEEL_STEP if button == 64 else WHEEL_STEP
            self.clamp(rows)
            return None
        if button not in (0, 2):
            return None
        if y != 4:
            self.focused = False
        if y == 1:
            return ('close',) if button == 0 and col >= self.width - 3 else None
        if y == 2:
            return self.press_tab(col) if button == 0 else None
        if y == 3:
            return self.press_crumb(col) if button == 0 else None
        if y == 4:
            if button == 0:
                if self.filter is not None and col >= self.width - 3:
                    self.clear()
                else:
                    self.focused = True
            return None
        if y == HEAD_ROWS:
            return None
        return self.press_row(col, y, button)

    def press_tab(self, col):
        for start, end, kind, argument, _ in self.tabs(self.width):
            if start <= col < end:
                if kind == 'reveal':
                    return ('reveal', self.selected_folder())
                if kind == 'collapse':
                    self.expanded = {key_of(self.drive)}
                    self.closed = set()
                    self.selected = self.drive
                    self.scroll = 0
                elif argument != self.drive:
                    self.switch_drive(argument)
                return None
        return None

    def switch_drive(self, drive):
        pattern = self.filter['pattern'] if self.filter is not None else None
        self.drive = drive
        self.expanded = {key_of(drive)}
        self.closed = set()
        self.selected = drive
        self.scroll = 0
        if key_of(self.cwd).startswith(key_of(drive)):
            self.navigate(self.cwd)
        if pattern:
            self.text = pattern
            self.search(pattern)

    def press_crumb(self, col):
        items, cut = self.crumbs(self.width)
        at = 1 + (4 if cut else 0)
        for index, (text, path) in enumerate(items):
            if at <= col < at + cells(text):
                self.navigate(path)
                return None
            at += cells(text) + 3
        return None

    def press_row(self, col, y, button):
        rows = self.rows()
        index = self.scroll + y - HEAD_ROWS - 1
        if index < 0 or index >= len(rows) or rows[index]['kind'] == 'note':
            return None
        row = rows[index]
        path = row['path']
        if button == 2:
            self.selected = path
            return ('tools', path)
        if row['kind'] == 'dir' and 2 * row['depth'] <= col < 2 * row['depth'] + 2:
            self.selected = path
            self.toggle(row)
            return None
        if key_of(self.selected) == key_of(path) and col >= self.width - cells(MORE_MARK):
            return ('tools', path)
        before, was = self.last_press
        now = time.monotonic()
        if was == key_of(path) and now - before <= DOUBLE_CLICK:
            self.last_press = (0.0, None)
            self.selected = path
            if row['kind'] == 'file':
                return ('view', path, self.among())
            self.toggle(row)
            return None
        self.last_press = (now, key_of(path))
        self.selected = path
        return None

    # ---- Keys and the filter

    def clear(self):
        """Takes the filter off and empties the field."""
        self.stop_search()
        self.filter = None
        self.text = ''
        self.scroll = 0

    def key(self, key):
        """One key, while the field has the keyboard."""
        if not self.focused:
            return None
        if key == '\x1b':
            self.focused = False
            if not self.text:
                self.clear()
        elif key == '\r':
            self.submit()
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
        rows = [row for row in self.rows() if row['kind'] != 'note']
        keys = [key_of(row['path']) for row in rows]
        where = keys.index(key_of(self.selected)) if key_of(self.selected) in keys else 0
        self.selected = rows[max(0, min(len(rows) - 1, where + step))]['path']
        self.want_visible = True

    def submit(self):
        text = self.text.strip().strip('"')
        if not text:
            self.clear()
            return
        path = text.replace('/', '\\')
        if re.match(r'^[A-Za-z]:\\|^\\\\', path) and os.path.exists(path):
            self.navigate(path)
            return
        self.search(text)

    def search(self, pattern):
        """Looks for `pattern` on the disk shown, in a thread, as find_files.py says it."""
        self.stop_search()
        flt = {'pattern': pattern, 'paths': [], 'seen': 0, 'done': False, 'cut': False}
        with self.lock:
            self.filter = flt
            self.generation += 1
            generation = self.generation
        self.scroll = 0
        env = {'SPEEDY_ROOT': self.drive, 'SPEEDY_FIRST': self.cwd, 'SPEEDY_PATTERN': pattern,
               'SPEEDY_MOST': SEARCH_MOST}
        try:
            process = speedy.spawn([speedy.python(), os.path.join(speedy.HOOKS, 'find_files.py')], env)
        except OSError:
            flt['done'] = True
            return
        self.process = process
        self.thread = threading.Thread(target=self.read_search, args=(generation, process, flt), daemon=True)
        self.thread.start()

    def read_search(self, generation, process, flt):
        last = 0.0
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
                flt['seen'] = said.get('seen', flt['seen'])
                if said.get('done'):
                    flt['done'], flt['cut'] = True, bool(said.get('cut'))
            if said.get('done') or time.monotonic() - last >= CHANGED_EVERY:
                last = time.monotonic()
                self.changed()
        with self.lock:
            if generation != self.generation:
                return
            flt['done'] = True
        self.changed()

    def stop_search(self):
        with self.lock:
            self.generation += 1
        process, self.process = self.process, None
        speedy.kill(process)

    def close(self):
        self.stop_search()

    def mark_viewed(self, path):
        self.viewed.add(key_of(path))
        self.changed()

    # ---- Tools

    def is_disk(self, path):
        return key_of(path) == key_of(drive_of(path))

    def tool_rows(self, path):
        """A row's menu: [(tool, emoji, color, label, enabled)], as Claude's explorer lists them."""
        is_dir = os.path.isdir(path)
        is_disk = self.is_disk(path)
        rows = []
        for tool, emoji, color in EXPLORER_TOOLS:
            if not is_dir and tool in ('mkdir', 'paste', 'work'):
                continue
            if is_dir and tool == 'open':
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
            if is_disk and tool in DISK_IDLE_TOOLS:
                label, enabled = '%s: no se hace con un disco' % label.split(' ')[0], False
            elif tool == 'paste' and not self.clip:
                label, enabled = 'Pegar: primero copiá algo', False
            rows.append((tool, emoji, color, label, enabled))
        return rows

    def dialog(self, mode, path, kind='file', target='', name='', only=''):
        """What hooks/dialog.ps1 answers, as (word, rest); ('cancel', '') when it said nothing."""
        env = dict(speedy.sign_env(self.cwd), SPEEDY_FILE=path, SPEEDY_MODE=mode, SPEEDY_KIND=kind,
                   SPEEDY_TARGET=target, SPEEDY_NAME=name, SPEEDY_ONLY=only, SPEEDY_INFO='')
        out = speedy.run(speedy.script('dialog.ps1', sta=True), env)
        said = next((line.strip() for line in out.splitlines() if line.strip()), 'cancel')
        word, _, rest = said.partition(' ')
        return word, rest

    def asked_name(self, rest):
        name = speedy.from_base64(rest).strip()
        if not name or FILE_NAME_BAD.search(name) or name in ('.', '..'):
            return ''
        return name

    def run_tool(self, tool, path):
        """Does a row's tool. It can wait for a dialog, so the host calls it off its main thread."""
        path = os.path.normpath(path)
        is_dir = os.path.isdir(path)
        if tool in DISK_IDLE_TOOLS and self.is_disk(path):
            return ('say', DISK_SAID)
        if tool == 'open':
            if is_dir:
                self.navigate(path)
                return None
            return ('view', path, self.among())
        if tool == 'path':
            return ('path', path)
        if tool == 'info':
            return ('info', path)
        if tool == 'work':
            return ('workspace', path) if is_dir else None
        if tool == 'mkdir':
            return self.make_folder(path if is_dir else os.path.dirname(path))
        if tool == 'copy':
            return self.copy(path, 'dir' if is_dir else 'file')
        if tool == 'paste':
            return self.paste(path if is_dir else os.path.dirname(path))
        if tool == 'rename':
            return self.rename(path, is_dir)
        if tool == 'trash':
            return self.trash(path, is_dir)
        return None

    def refresh(self, *folders):
        for folder in folders:
            self.forget(folder)
        self.changed()

    def make_folder(self, folder):
        word, rest = self.dialog('mkdir', folder, kind='dir')
        name = self.asked_name(rest) if word == 'mkdir' else ''
        if not name:
            return None
        new = os.path.join(folder, name)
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
        self.clip = (path, kind)
        env = {'SPEEDY_FILE': path}
        script = ('Add-Type -AssemblyName System.Windows.Forms; '
                  '$c = New-Object System.Collections.Specialized.StringCollection; [void]$c.Add($env:SPEEDY_FILE); '
                  "[System.Windows.Forms.Clipboard]::SetFileDropList($c); 'copied'")
        out = speedy.run([speedy.powershell(), '-NoProfile', '-NonInteractive', '-STA', '-Command', script], env)
        if 'copied' not in out:
            return ('say', 'no pude copiar %s' % os.path.basename(path))
        return ('mention', path)

    def paste(self, folder):
        if not self.clip:
            return ('say', 'primero copiá un archivo o una carpeta')
        source, kind = self.clip
        own = os.path.basename(source)
        if not os.path.exists(source):
            self.clip = None
            return ('say', '%s ya no está donde se copió' % own)
        same = key_of(os.path.dirname(source)) == key_of(folder)
        if kind == 'dir' and not same and key_of(folder).startswith(key_of(source) + os.sep):
            return ('say', '%s no puede ir dentro de sí misma' % own)
        name = own
        if same or os.path.exists(os.path.join(folder, name)):
            taken = {entry.lower() for entry in os.listdir(folder)}
            word, rest = self.dialog('rename', source, kind=kind, target=folder,
                                     name=free_name(own, kind == 'dir', taken | {own.lower()}))
            wanted = self.asked_name(rest) if word == 'rename' else ''
            if not wanted:
                return None
            if wanted.lower() == own.lower() or os.path.exists(os.path.join(folder, wanted)):
                return ('say', 'ya hay un %s en esa carpeta' % wanted)
            name = wanted
        verb, _ = self.dialog('paste', source, kind=kind, target=folder, name='' if name == own else name,
                              only='copy' if same else '')
        if verb not in ('copy', 'move') or (same and verb == 'move'):
            return None
        target = os.path.join(folder, name)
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
        self.expanded.add(key_of(folder))
        self.selected = target
        self.want_visible = True
        self.refresh(folder, os.path.dirname(source))
        return None

    def rename(self, path, is_dir):
        word, rest = self.dialog('rename', path, kind='dir' if is_dir else 'file')
        name = self.asked_name(rest) if word == 'rename' else ''
        if not name:
            return None
        folder = os.path.dirname(path)
        new = os.path.join(folder, name)
        if name.lower() != os.path.basename(path).lower() and os.path.exists(new):
            return ('say', 'ya hay un %s en esa carpeta' % name)
        try:
            os.rename(path, new)
        except OSError:
            return ('say', 'no pude renombrar %s' % os.path.basename(path))
        old = key_of(path)
        self.expanded = {one for one in self.expanded if one != old and not one.startswith(old + os.sep)}
        if key_of(self.selected) == old:
            self.selected = new
        if self.clip and key_of(self.clip[0]) == old:
            self.clip = None
        self.want_visible = True
        self.refresh(folder)
        return None

    def trash(self, path, is_dir):
        word, _ = self.dialog('delete', path, kind='dir' if is_dir else 'file')
        if word != 'delete':
            return None
        call = 'DeleteDirectory' if is_dir else 'DeleteFile'
        script = ("Add-Type -AssemblyName Microsoft.VisualBasic; "
                  "[Microsoft.VisualBasic.FileIO.FileSystem]::%s($env:SPEEDY_FILE,'OnlyErrorDialogs',"
                  "'SendToRecycleBin')" % call)
        speedy.run([speedy.powershell(), '-NoProfile', '-NonInteractive', '-Command', script],
                   {'SPEEDY_FILE': path})
        if os.path.exists(path):
            return ('say', 'no pude borrar %s' % os.path.basename(path))
        folder = os.path.dirname(path)
        old = key_of(path)
        self.expanded = {one for one in self.expanded if one != old and not one.startswith(old + os.sep)}
        if key_of(self.selected) == old or key_of(self.selected).startswith(old + os.sep):
            self.selected = folder
        self.refresh(folder)
        return None
