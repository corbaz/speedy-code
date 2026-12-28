import base64
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import explorer  # noqa: E402
import speedy  # noqa: E402

ANSI = re.compile(r'\x1b\[[0-9;]*[A-Za-z]|\x1b[78]')
LEFT, HEIGHT, WIDTH = 101, 20, 44
# The header's rows in what texts() gives: the cross is the first.
DISKS, PATH, FIELD, RULE = 1, 2, 3, 4


def b64(text):
    return base64.b64encode(text.encode('utf-8')).decode('ascii')


def visible(drawn):
    """The painted rows: [(row, column, text)] with the escapes stripped."""
    rows = []
    for found in re.finditer(r'\x1b\[(\d+);(\d+)H([^\x1b]*(?:\x1b\[[0-9;]*m[^\x1b]*)*)', drawn):
        rows.append((int(found.group(1)), int(found.group(2)), ANSI.sub('', found.group(3))))
    return rows


class Fake:
    """A process of find_files.py that says canned lines."""

    def __init__(self, lines):
        self.stdout = io.BytesIO(''.join(line + '\n' for line in lines).encode('utf-8'))
        self.pid = 0

    def poll(self):
        return 0


class ExplorerTest(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix='explorer-test-'))
        self.cwd = os.path.join(self.root, 'proj')
        for folder in ('proj', 'proj/sub', 'proj/empty', 'other'):
            os.makedirs(os.path.join(self.root, folder))
        for name in ('proj/readme.md', 'proj/sub/a.txt', 'proj/sub/b.pdf', 'other/c.txt'):
            with open(os.path.join(self.root, name), 'w', encoding='utf-8') as file:
                file.write(name)
        self.changed = mock.Mock()
        real = explorer.read_folder
        down = explorer.key_of(self.root) + os.sep

        def read_folder(path):
            """The real folders, but the ones above the test's own show only the way down to it."""
            here = explorer.key_of(path).rstrip(os.sep) + os.sep
            if not (down.startswith(here) and down != here):
                return real(path)
            with mock.patch.object(explorer, 'EXPLORER_MOST', 10 ** 9):
                entries, left, error = real(path)
            way = down[len(here):].split(os.sep)[0]
            entries = [one for one in entries if os.path.normcase(one[0]) == way]
            return entries, left, error
        # What these tests pin is Windows' dialogs and scripts; macOS's are in test_mac.
        self.patches = [mock.patch.object(speedy, 'MAC', False),
                        mock.patch.object(speedy, 'sign_env', return_value={}),
                        mock.patch.object(explorer, 'known_hosts', return_value=[]),
                        mock.patch.object(explorer, 'read_folder', read_folder)]
        for patch in self.patches:
            patch.start()
        self.ex = explorer.Explorer(self.cwd, self.changed)
        self.ex.draw(LEFT, HEIGHT, WIDTH)

    def tearDown(self):
        self.ex.close()
        for patch in self.patches:
            patch.stop()
        shutil.rmtree(self.root, ignore_errors=True)

    def path(self, *names):
        return os.path.join(self.root, *names)

    def many(self, count):
        """A folder of `count` files, navigated to."""
        many = os.path.join(self.root, 'many')
        os.makedirs(many)
        for number in range(count):
            open(os.path.join(many, 'f%03d.txt' % number), 'w').close()
        self.ex.forget(self.root)
        self.ex.navigate(many)
        return many

    def row_of(self, path):
        key = explorer.key_of(path)
        for index, row in enumerate(self.ex.rows()):
            if row['kind'] != 'note' and explorer.key_of(row['path']) == key:
                return row, explorer.HEAD_ROWS + 1 + index - self.ex.scroll
        raise AssertionError('no row for %s' % path)

    def press(self, path, col=8, button=0):
        _, y = self.row_of(path)
        self.ex.draw(LEFT, HEIGHT, WIDTH)
        return self.ex.click(LEFT + col, y, button)

    def texts(self):
        return [text for _, _, text in visible(self.ex.draw(LEFT, HEIGHT, WIDTH))]

    # ---- The tree

    def test_starts_with_the_chain_open_down_to_cwd_selected(self):
        rows = self.ex.rows()
        paths = [explorer.key_of(row['path']) for row in rows]
        self.assertEqual(paths[0], explorer.key_of(explorer.drive_of(self.cwd)))
        for part in explorer.chain_of(self.cwd, self.ex.drive):
            self.assertTrue(next(row for row in rows if explorer.key_of(row['path']) == explorer.key_of(part))['open'])
        # As Claude's: no row is selected until one is pressed; the session's folder is the one marked ●.
        self.assertIsNone(self.ex.selected)
        text = '\n'.join(self.texts())
        here = next(line for line in text.split('\n') if line.lstrip().startswith('▾ proj'))
        self.assertIn('●', here)
        self.assertNotIn('⋯', here)
        self.assertIn('▸ sub', text)

    def test_folders_come_first_then_files_ignoring_case(self):
        with open(os.path.join(self.cwd, 'Alpha.txt'), 'w'):
            pass
        os.makedirs(os.path.join(self.cwd, 'Zed'))
        self.ex.forget(self.cwd)
        names = [row['name'] for row in self.ex.rows() if row['depth'] == len(explorer.chain_of(self.cwd, self.ex.drive))]
        self.assertEqual(names, ['empty', 'sub', 'Zed', 'Alpha.txt', 'readme.md'])

    def test_a_folder_shows_at_most_500_entries_and_says_how_many_more(self):
        many = self.many(503)
        notes = [row['name'] for row in self.ex.rows() if row['kind'] == 'note']
        self.assertEqual(notes, ['… y 3 más'])
        files = [row for row in self.ex.rows() if row['kind'] == 'file' and os.path.dirname(row['path']) == many]
        self.assertEqual(len(files), explorer.EXPLORER_MOST)

    def test_an_empty_folder_says_so(self):
        self.ex.navigate(self.path('proj', 'empty'))
        self.assertTrue(any(row['kind'] == 'note' and row['name'] == '(vacía)' for row in self.ex.rows()))

    def test_draw_paints_every_row_at_the_left_column_within_the_width(self):
        drawn = self.ex.draw(LEFT, HEIGHT, WIDTH)
        self.assertTrue(drawn.startswith('\x1b7') and drawn.endswith('\x1b8'))
        rows = visible(drawn)
        self.assertEqual([row for row, _, _ in rows], list(range(1, HEIGHT + 1)))
        for _, column, text in rows:
            self.assertEqual(column, LEFT)
            self.assertEqual(explorer.cells(text), WIDTH)

    def test_draw_head_is_five_rows_as_claudes_with_its_cross_and_no_title(self):
        rows = [text for _, _, text in visible(self.ex.draw(LEFT, HEIGHT, WIDTH))]
        self.assertNotIn('Explorador', ''.join(rows))
        self.assertEqual(rows[0].strip(), '✕')
        self.assertTrue(rows[1].startswith(' %s ' % explorer.drive_label(self.ex.drive)))
        self.assertTrue(rows[1].rstrip().endswith('⊟   ↗'))
        self.assertIn('proj', rows[2])
        self.assertIn('›', rows[2])
        self.assertTrue(rows[3].startswith(' 🔎filtrar *.pdf o pegar una ruta'))
        for control in (' ⏎ ', '&& ', '|| '):
            self.assertIn(control, rows[3])
        self.assertEqual(rows[4], '─' * WIDTH)
        # The first row of the tree is the disk itself.
        self.assertTrue(rows[5].startswith('▾ ' + explorer.root_label(self.ex.drive)))

    def test_the_disk_tabs_are_filled_when_shown_and_dim_otherwise(self):
        self.ex.drives = ['C:\\', 'D:\\']
        self.ex.drive = 'C:\\'
        first = self.ex.draw(LEFT, HEIGHT, WIDTH).split('\x1b[2;')[1].split('\x1b[3;')[0]
        self.assertIn('\x1b[0;1;38;2;26;26;26;48;2;95;215;255m C: ', first)
        self.assertIn('\x1b[0;2m D: ', first)
        # ⊟ is blue and ↗ grey, with no fill: the terminal's own background shows.
        self.assertIn('38;2;116;192;252m \u229f ', first)
        self.assertIn('38;2;134;142;150m \u2197 ', first)
        self.assertEqual(self.ex.tabs(WIDTH)[1][0], 5)

    def test_long_paths_are_cut_from_the_left_with_an_ellipsis(self):
        deep = self.root
        for name in ('uno-largo', 'dos-largo', 'tres-largo', 'cuatro-largo', 'proyecto-final'):
            deep = os.path.join(deep, name)
        os.makedirs(deep)
        self.ex.navigate(deep)
        row = self.texts()[PATH]
        self.assertIn('…', row)
        self.assertTrue(row.rstrip().endswith('proyecto-final'))

    def test_draw_in_a_tiny_panel_still_fills_it(self):
        drawn = self.ex.draw(LEFT, 3, WIDTH)
        self.assertEqual(len(visible(drawn)), 3)

    # ---- The mouse

    def test_a_click_on_the_arrow_opens_and_closes_a_folder(self):
        sub = self.path('proj', 'sub')
        depth = self.row_of(sub)[0]['depth']
        self.assertFalse(self.row_of(sub)[0]['open'])
        self.assertIsNone(self.press(sub, col=2 * depth))
        self.assertTrue(self.row_of(sub)[0]['open'])
        self.assertIn('a.txt', '\n'.join(self.texts()))
        self.press(sub, col=2 * depth)
        self.assertFalse(self.row_of(sub)[0]['open'])

    def test_a_click_on_a_name_selects_and_a_double_click_on_a_folder_opens_it(self):
        sub = self.path('proj', 'sub')
        self.assertIsNone(self.press(sub, col=12))
        self.assertEqual(self.ex.selected, sub)
        self.assertFalse(self.row_of(sub)[0]['open'])
        self.assertIsNone(self.press(sub, col=12))
        self.assertTrue(self.row_of(sub)[0]['open'])

    def test_a_double_click_on_a_file_views_it(self):
        readme = self.path('proj', 'readme.md')
        self.assertIsNone(self.press(readme, col=12))
        self.assertEqual(self.press(readme, col=12), ('view', readme, None))
        # Its row is green while the popup is up; any press takes it off.
        self.assertIn('48;2;81;207;102m', self.ex.draw(LEFT, HEIGHT, WIDTH))
        self.press(self.cwd, col=12)
        self.assertNotIn('48;2;81;207;102m', self.ex.draw(LEFT, HEIGHT, WIDTH))

    def test_two_slow_clicks_are_not_a_double_click(self):
        readme = self.path('proj', 'readme.md')
        self.press(readme, col=12)
        self.ex.last_press = (time.monotonic() - 2, explorer.key_of(readme))
        self.assertIsNone(self.press(readme, col=12))

    def test_a_right_click_opens_the_row_menu_at_the_pointer(self):
        readme = self.path('proj', 'readme.md')
        self.assertIsNone(self.press(readme, col=12, button=2))
        self.assertEqual(self.ex.selected, readme)
        self.assertEqual((self.ex.menu['path'], self.ex.menu['x']), (readme, 12))
        self.assertIn('Abrir archivo', '\n'.join(self.texts()))

    def test_ctrl_with_a_click_opens_the_row_menu_too(self):
        readme = self.path('proj', 'readme.md')
        _, y = self.row_of(readme)
        self.assertIsNone(self.ex.click(LEFT + 12, y, 0, ctrl=True))
        self.assertEqual(self.ex.menu['path'], readme)

    def test_a_click_on_the_dots_of_the_selected_row_opens_the_menu_at_the_right_edge(self):
        tree = self.ex.tree_width()
        # A row not selected only gets selected by a press on its end.
        self.assertIsNone(self.press(self.cwd, col=tree - 2))
        self.assertIsNone(self.ex.menu)
        self.assertEqual(self.ex.selected, self.cwd)
        self.assertIn('⋯', '\n'.join(self.texts()))
        self.assertIsNone(self.press(self.cwd, col=tree - 2))
        self.assertEqual((self.ex.menu['path'], self.ex.menu['x']), (self.cwd, tree))
        readme = self.path('proj', 'readme.md')
        self.press(readme, col=12)
        self.assertIsNone(self.ex.menu)
        self.ex.last_press = (0.0, None)
        self.assertIsNone(self.press(readme, col=tree - 20))
        self.assertIsNone(self.ex.menu)

    def test_the_cross_on_its_own_row_closes_the_panel(self):
        """As Claude Code's explorer: ✕ alone on the first row, at the right, over ↗."""
        rows = self.texts()
        self.assertEqual(rows[0].rstrip(), ' ' * (WIDTH - 2) + '\u2715')
        self.assertEqual(rows[0].index('\u2715'), rows[1].index('\u2197'))
        self.assertIn('\x1b[0;38;2;153;153;153m \u2715 ', self.ex.draw(LEFT, HEIGHT, WIDTH))
        self.assertEqual(self.ex.click(LEFT + WIDTH - 2, 1, 0), ('close',))
        # The rest of its row does nothing, nor the right button on it, nor the rule over the tree.
        self.assertIsNone(self.ex.click(LEFT + 3, 1, 0))
        self.assertIsNone(self.ex.click(LEFT + WIDTH - 2, 1, 2))
        self.assertIsNone(self.ex.click(LEFT + WIDTH - 2, explorer.HEAD_ROWS, 0))

    def test_the_cross_is_named_on_the_path_row_under_the_pointer(self):
        self.assertTrue(self.ex.pointer(LEFT + WIDTH - 2, 1))
        path = [text for row, _, text in visible(self.ex.draw(LEFT, HEIGHT, WIDTH)) if row == 3][0]
        self.assertTrue(path.endswith(' cerrar '), path)
        # Off it the name goes.
        self.assertTrue(self.ex.pointer(LEFT + 3, 1))
        self.assertNotIn('cerrar', self.ex.draw(LEFT, HEIGHT, WIDTH))

    def test_the_open_arrow_reveals_the_folder_shown(self):
        tab = next(one for one in self.ex.tabs(WIDTH) if one[2] == 'reveal')
        self.assertEqual(self.ex.click(LEFT + tab[0] + 1, 2, 0), ('reveal', self.cwd))
        self.ex.selected = self.path('proj', 'readme.md')
        self.assertEqual(self.ex.click(LEFT + tab[0] + 1, 2, 0), ('reveal', self.cwd))

    def test_collapse_all_keeps_the_sessions_folder_open_and_closes_the_rest(self):
        sub = self.path('proj', 'sub')
        self.press(sub, col=2 * self.row_of(sub)[0]['depth'])
        self.assertTrue(self.row_of(sub)[0]['open'])
        tab = next(one for one in self.ex.tabs(WIDTH) if one[2] == 'collapse')
        self.assertIsNone(self.ex.click(LEFT + tab[0] + 1, 2, 0))
        self.assertFalse(self.row_of(sub)[0]['open'])
        rows = self.ex.rows()
        self.assertEqual(rows[0]['path'], self.ex.drive)
        self.assertIn('proj', [row['name'] for row in rows])
        # The press is green for a second.
        self.assertIn('38;2;81;207;102m \u229f ', self.ex.draw(LEFT, HEIGHT, WIDTH))

    def test_a_click_on_a_crumb_goes_to_that_folder_and_marks_it_found(self):
        piece = next(one for one in self.ex.crumbs(WIDTH) if one['text'] == os.path.basename(self.root))
        self.assertIsNone(self.ex.click(LEFT + piece['at'] + 1, 3, 0))
        self.assertEqual(self.ex.selected, self.root)
        self.assertTrue(self.row_of(self.root)[0]['open'])
        self.assertTrue(self.row_of(self.root)[0]['found'])

    def test_the_wheel_scrolls_the_tree(self):
        self.many(60)
        self.ex.draw(LEFT, HEIGHT, WIDTH)
        before = self.ex.scroll
        self.assertIsNone(self.ex.click(LEFT + 5, 10, 65))
        self.assertEqual(self.ex.scroll, before + explorer.WHEEL_STEP)
        self.ex.click(LEFT + 5, 10, 64)
        self.assertEqual(self.ex.scroll, before)
        for _ in range(100):
            self.ex.click(LEFT + 5, 10, 65)
        self.assertEqual(self.ex.scroll, len(self.ex.rows()) - (HEIGHT - explorer.HEAD_ROWS))
        for _ in range(100):
            self.ex.click(LEFT + 5, 10, 64)
        self.assertEqual(self.ex.scroll, 0)

    def test_the_wheel_up_near_the_top_stops_at_the_first_row(self):
        """One or two rows from the top, a step up asked for a row before the first: that is what the tree
        takes for "put the session's folder in the middle", and it jumped back down there."""
        self.many(60)
        # A short panel, so the middle is rows down from the top whatever the depth of the test's folder.
        self.ex.draw(LEFT, 9, WIDTH)
        self.assertGreater(explorer.window_top(self.ex.rows(), -1, self.ex.room()), 2)
        for start in (1, 2):
            self.ex.centered, self.ex.scroll = False, start
            self.ex.click(LEFT + 5, 8, 64)
            self.assertEqual(self.ex.scroll, 0)

    def test_the_selection_is_scrolled_into_view(self):
        self.many(60)
        self.assertIn('many', ''.join(self.texts()))

    def test_clicks_outside_the_panel_do_nothing(self):
        self.assertIsNone(self.ex.click(LEFT - 1, 10, 0))
        self.assertIsNone(self.ex.click(LEFT, HEIGHT + 1, 0))

    # ---- The field

    def test_a_click_on_the_field_gives_it_the_keyboard_and_another_takes_it_back(self):
        self.assertFalse(self.ex.focused)
        self.assertIsNone(self.ex.click(LEFT + 10, 4, 0))
        self.assertTrue(self.ex.focused)
        self.ex.click(LEFT + 10, 9, 0)
        self.assertFalse(self.ex.focused)

    def test_keys_go_nowhere_when_the_field_is_not_focused(self):
        self.ex.key('x')
        self.assertEqual(self.ex.text, '')

    def test_typing_edits_the_field(self):
        self.ex.focused = True
        for key in ('a', 'b', 'c', '\x7f'):
            self.ex.key(key)
        self.ex.key('d e\r\n')
        self.assertEqual(self.ex.text, 'abd e')
        self.assertIn('abd e', self.texts()[FIELD])
        self.ex.key('\x1b[D')
        self.assertEqual(self.ex.text, 'abd e')

    def test_esc_unfocuses_and_clears_an_empty_field(self):
        self.ex.focused = True
        self.ex.key('\x1b')
        self.assertFalse(self.ex.focused)

    def test_enter_with_a_folder_path_goes_there(self):
        sub = self.path('proj', 'sub')
        self.ex.focused = True
        self.ex.key(sub.replace('\\', '/'))
        self.ex.key('\r')
        self.assertEqual(self.ex.selected, sub)
        self.assertTrue(self.row_of(sub)[0]['open'])
        self.assertIsNone(self.ex.filter)
        self.assertIn('a.txt', '\n'.join(self.texts()))

    def test_enter_with_a_file_path_selects_the_file_in_its_open_folder(self):
        target = self.path('other', 'c.txt')
        self.ex.focused = True
        self.ex.key(target)
        self.ex.key('\r')
        self.assertEqual(self.ex.selected, target)
        self.assertTrue(self.row_of(self.path('other'))[0]['open'])

    # ---- The filter

    def search(self, text, lines, at=None):
        """The field's Enter with `text`, the folder `at` (the disk) in the path's row."""
        spawned = []
        self.ex.selected = at or self.ex.drive

        def spawn(argv, env=None, stdin=False):
            spawned.append((argv, env))
            return Fake(lines)
        with mock.patch.object(speedy, 'spawn', spawn):
            self.ex.focused = True
            self.ex.key(text)
            self.ex.key('\r')
            self.ex.thread.join(5)
        return spawned

    def found(self, *paths, done=True, cut=False):
        first = {'paths': [path.replace('\\', '/') for path in paths], 'seen': 99}
        last = {'paths': [], 'seen': 100, 'done': True, 'cut': cut}
        return [json.dumps(first)] + ([json.dumps(last)] if done else [])

    def test_a_filter_shows_only_what_was_found_and_the_folders_down_to_it(self):
        lines = self.found(self.path('proj', 'sub', 'a.txt'), self.path('other', 'c.txt'))
        spawned = self.search('*.txt', lines)
        argv, env = spawned[0]
        self.assertTrue(argv[-1].endswith('find_files.py'))
        self.assertEqual((env['SPEEDY_ROOT'], env['SPEEDY_FIRST'], env['SPEEDY_PATTERN'], env['SPEEDY_MOST']),
                         (self.ex.drive, self.cwd, '*.txt', '50000'))
        names = [row['name'] for row in self.ex.rows()]
        self.assertIn('a.txt', names)
        self.assertIn('c.txt', names)
        self.assertNotIn('b.pdf', names)
        self.assertNotIn('readme.md', names)
        self.assertEqual(names[0], explorer.root_label(self.ex.drive))
        self.assertIn(' *.txt: 2 archivos ', self.texts()[RULE])
        self.assertTrue(self.texts()[RULE].startswith('─ *.txt: 2 archivos ─'))
        self.assertIn('×', self.texts()[FIELD])
        self.assertIn(' ‖ ', self.texts()[FIELD])
        self.changed.assert_called()

    def typed(self, text, lines):
        """The field's Enter with `text`, the path's row as it is: the environment find_files.py was given."""
        spawned = []

        def spawn(argv, env=None, stdin=False):
            spawned.append(env)
            return Fake(lines)
        with mock.patch.object(speedy, 'spawn', spawn):
            self.ex.text = text
            self.ex.submit()
            self.ex.thread.join(5)
        return spawned[0]

    def test_a_filter_searches_the_folder_shown_and_its_tree_starts_there(self):
        a = self.path('proj', 'sub', 'a.txt')
        # No row selected: the session's folder.
        env = self.typed('*.txt', self.found(a, self.path('other', 'c.txt')))
        self.assertEqual((env['SPEEDY_ROOT'], env['SPEEDY_FIRST']), (self.cwd, self.cwd))
        self.assertEqual([(row['name'], row['depth']) for row in self.ex.rows()], [('proj', 0), ('sub', 1), ('a.txt', 2)])
        # A file it found selected, or the folder its popup left selected as it closed: the same folder is searched.
        self.press(a)
        self.assertEqual(self.ex.selected, a)
        self.assertEqual(self.typed('a*', self.found(a))['SPEEDY_ROOT'], self.cwd)
        # One after another too, though the ones after it do not find that file; once the filter is off, the folder it is in.
        for pattern in ('*.docx', '*.md', '*.txt'):
            self.assertEqual(self.typed(pattern, self.found())['SPEEDY_ROOT'], self.cwd)
        self.ex.clear()
        self.assertEqual(self.typed('*.docx', self.found())['SPEEDY_ROOT'], self.path('proj', 'sub'))
        self.ex.clear()
        self.ex.selected = None
        self.typed('a*', self.found(a))
        self.ex.mark_viewed(a)
        self.ex.unmark_viewed(a)
        self.assertEqual(self.ex.selected, self.path('proj', 'sub'))
        self.assertEqual(self.typed('*.txt', self.found(a))['SPEEDY_ROOT'], self.cwd)
        # That folder pressed: the person goes there.
        self.press(self.path('proj', 'sub'))
        self.assertEqual(self.typed('*.txt', self.found(a))['SPEEDY_ROOT'], self.path('proj', 'sub'))
        self.assertEqual([row['name'] for row in self.ex.rows()], ['sub', 'a.txt'])

    def test_a_filter_with_a_file_of_the_tree_selected_searches_the_folder_it_is_in(self):
        self.ex.navigate(self.path('proj', 'readme.md'))
        self.assertEqual(self.typed('*.txt', self.found())['SPEEDY_ROOT'], self.cwd)
        self.assertEqual([row['name'] for row in self.ex.rows()], ['proj', '(nada coincide)'])

    def test_what_a_filter_found_follows_a_rename_the_trash_and_a_paste(self):
        a, c = self.path('proj', 'sub', 'a.txt'), self.path('other', 'c.txt')
        self.search('*.txt', self.found(a, c))
        with mock.patch.object(self.ex, 'dialog', return_value=('rename', 'x')), \
                mock.patch.object(self.ex, 'asked_name', return_value='dos'):
            self.assertIsNone(self.ex.rename(self.path('proj', 'sub'), True))
        moved = self.path('proj', 'dos', 'a.txt')
        self.assertEqual(self.row_of(moved)[0]['match'], True)
        self.assertNotIn('sub', [row['name'] for row in self.ex.rows()])
        # Pasted: its name matches the pattern, so it shows; one that does not match does not.
        for source in (c, self.path('proj', 'readme.md')):
            self.ex.clip = (source, 'file')
            with mock.patch.object(self.ex, 'dialog', return_value=('copy', '')):
                self.assertIsNone(self.ex.paste(self.path('proj', 'dos')))
        names = [row['name'] for row in self.ex.rows()]
        self.assertEqual((names.count('c.txt'), names.count('readme.md')), (2, 0))
        # In the trash: gone from the filter's tree too.
        with mock.patch.object(self.ex, 'dialog', return_value=('delete', '')), \
                mock.patch.object(speedy, 'run', side_effect=lambda *_: os.remove(c)):
            self.assertIsNone(self.ex.trash(c, False))
        self.assertNotIn('other', [row['name'] for row in self.ex.rows()])

    def test_the_folder_a_filter_searched_renamed_is_followed(self):
        self.typed('*.txt', self.found(self.path('proj', 'sub', 'a.txt')))
        new = self.path('casa')
        with mock.patch.object(self.ex, 'dialog', return_value=('rename', 'x')), \
                mock.patch.object(self.ex, 'asked_name', return_value='casa'):
            self.assertIsNone(self.ex.rename(self.cwd, True))
        self.assertEqual([row['path'] for row in self.ex.rows()], [new, os.path.join(new, 'sub'), os.path.join(new, 'sub', 'a.txt')])
        # In the trash: there is nothing left to filter, and the tree is whole again.
        self.ex.selected = new
        with mock.patch.object(self.ex, 'dialog', return_value=('delete', '')), \
                mock.patch.object(speedy, 'run', side_effect=lambda *_: shutil.rmtree(new)):
            self.assertIsNone(self.ex.trash(new, True))
        self.assertIsNone(self.ex.filter)
        self.assertEqual(self.ex.text, '')
        self.assertEqual(self.ex.selected, os.path.dirname(new))

    def test_the_folder_a_filter_searched_moved_is_followed(self):
        inner = self.path('proj', 'sub')
        self.ex.navigate(inner)
        self.typed('*.txt', self.found(os.path.join(inner, 'a.txt')))
        self.ex.clip = (inner, 'dir')
        with mock.patch.object(self.ex, 'dialog', return_value=('move', '')):
            self.assertIsNone(self.ex.paste(self.path('other')))
        new = self.path('other', 'sub')
        self.assertEqual([row['path'] for row in self.ex.rows()], [new, os.path.join(new, 'a.txt')])

    def test_a_filter_on_another_machine_searches_the_folder_shown_there(self):
        self.ex.drive = 'mac:/'
        self.ex.selected = 'mac:/Users/ana'
        with mock.patch.object(self.ex, 'listing', return_value=None):
            env = self.typed('*.txt', ['{"paths": ["mac:/Users/ana/docs/a.txt"], "seen": 3, "done": true, "cut": false}'])
            self.assertEqual((env['SPEEDY_HOST'], env['SPEEDY_ROOT']), ('mac', '/Users/ana'))
            self.assertEqual([row['name'] for row in self.ex.rows()], ['ana', 'docs', 'a.txt'])

    def test_the_rule_says_what_the_filter_found_while_it_searches_and_when_it_is_paused(self):
        self.search('*.txt', self.found(self.path('other', 'c.txt'), done=False))
        self.ex.filter.update(done=False, seen=12345, pattern='a')
        self.assertIn(' a: 1 archivo, buscando… (12.345 vistos) ', self.texts()[RULE])
        self.ex.filter.update(paused=True)
        self.assertIn(' a: 1 archivo, en pausa ', self.texts()[RULE])
        self.assertIn(' ▸ ', self.texts()[FIELD])
        self.ex.filter.update(done=True, paused=False, cut=True)
        self.assertIn(' a: 1 archivo ', self.texts()[RULE])
        self.assertIn('… hay más: son los primeros 1', [row['name'] for row in self.ex.rows()])

    def test_the_note_counts_files_and_folders_singular_and_plural(self):
        flt = {'pattern': 'x', 'paths': ['C:/a/one.txt', 'C:/a/two.txt', 'C:/b/'], 'seen': 0, 'done': True,
               'paused': False}
        self.assertEqual(explorer.filter_note(flt), ' x: 2 archivos y 1 carpeta ')
        flt['paths'] = ['C:/b/', 'C:/c/']
        self.assertEqual(explorer.filter_note(flt), ' x: 2 carpetas ')
        flt.update(pattern='videos/', paths=[])
        self.assertEqual(explorer.filter_note(flt), ' videos/: 0 carpetas ')

    def test_the_pause_button_holds_and_lets_go_of_the_search(self):
        self.search('*.txt', self.found(self.path('other', 'c.txt'), done=False))
        self.ex.filter['done'] = False
        file = self.ex.filter['hold']['file']
        self.addCleanup(lambda: os.path.exists(file) and os.remove(file))
        tab = self.ex.field_geometry(WIDTH)
        self.assertIsNone(self.ex.click(LEFT + WIDTH - 5, 4, 0))
        self.assertTrue(self.ex.filter['paused'])
        with open(file, encoding='ascii') as held:
            self.assertEqual(held.read(), '1')
        self.assertIsNone(self.ex.click(LEFT + WIDTH - 5, 4, 0))
        with open(file, encoding='ascii') as held:
            self.assertEqual(held.read(), '0')
        self.assertEqual(tab[3], ' ‖ ')

    def test_a_double_click_on_a_found_file_views_it_among_the_found(self):
        a = self.path('proj', 'sub', 'a.txt')
        c = self.path('other', 'c.txt')
        self.search('*.txt', self.found(a, c))
        self.assertIsNone(self.press(a, col=12))
        # The arrows of the popup go through what the filter found in its folder.
        self.assertEqual(self.press(a, col=12), ('view', a, [a]))
        self.assertEqual(self.ex.among(c), [c])

    def test_a_found_folder_shows_closed_and_opens_with_all_it_holds(self):
        sub = self.path('proj', 'sub')
        self.search('sub/', self.found(sub + '\\'))
        row = self.row_of(sub)[0]
        self.assertFalse(row['open'])
        self.press(sub, col=2 * row['depth'])
        self.assertIn('b.pdf', [one['name'] for one in self.ex.rows()])

    def test_the_cross_clears_the_filter(self):
        self.search('*.txt', self.found(self.path('other', 'c.txt')))
        self.assertIsNone(self.ex.click(LEFT + WIDTH - 2, 4, 0))
        self.assertIsNone(self.ex.filter)
        self.assertEqual(self.ex.text, '')
        self.assertIn('readme.md', [row['name'] for row in self.ex.rows()])

    def test_a_new_filter_and_close_kill_the_previous_search(self):
        killed = []
        with mock.patch.object(speedy, 'kill', killed.append):
            self.search('*.txt', self.found(self.path('other', 'c.txt')))
            first = self.ex.process
            self.search('*.pdf', self.found(self.path('proj', 'sub', 'b.pdf')))
            self.assertIn(first, killed)
            second = self.ex.process
            self.ex.close()
            self.assertIn(second, killed)

    def test_nothing_found_says_so(self):
        self.search('*.zzz', self.found())
        self.assertIn('(nada coincide)', '\n'.join(self.texts()))

    # ---- The row menu

    def test_the_menu_of_a_file(self):
        rows = self.ex.tool_rows(self.path('proj', 'readme.md'))
        self.assertEqual([(tool, label, on) for tool, _, _, label, on in rows], [
            ('open', 'Abrir archivo', True), ('copy', 'Copiar archivo', True), ('path', 'Copiar path', True),
            ('rename', 'Renombrar archivo', True), ('trash', 'Borrar archivo', True),
            ('info', 'Info del archivo', True)])
        self.assertEqual([one[1] for one in rows], ['📂', '📋', '🔗', '✏', '🗑', 'ℹ'])
        self.assertEqual(rows[0][2], '#ffd43b')

    def test_the_menu_of_a_folder_has_paste_grey_until_something_was_copied(self):
        rows = self.ex.tool_rows(self.cwd)
        self.assertEqual([one[0] for one in rows],
                         ['mkdir', 'copy', 'paste', 'path', 'rename', 'trash', 'work', 'info'])
        paste = next(one for one in rows if one[0] == 'paste')
        self.assertFalse(paste[4])
        self.assertEqual(next(one for one in rows if one[0] == 'work')[3], 'Cambiar espacio de trabajo')
        self.assertEqual(next(one for one in rows if one[0] == 'info')[3], 'Info de la carpeta')
        self.ex.clip = (self.path('proj', 'readme.md'), 'file')
        paste = next(one for one in self.ex.tool_rows(self.cwd) if one[0] == 'paste')
        self.assertEqual(paste[3:], ('Pegar archivo', True))

    def test_the_menu_of_a_disk_greys_copy_rename_and_trash(self):
        rows = self.ex.tool_rows(self.ex.drive)
        off = [one[0] for one in rows if not one[4]]
        self.assertEqual(off, ['copy', 'paste', 'rename', 'trash'])
        self.assertEqual(next(one for one in rows if one[0] == 'info')[3], 'Info del disco')

    # ---- The tools

    def dialogs(self, answers, other=None):
        """Patches speedy.run: dialog.ps1 answers by mode; any other script goes to `other`."""
        calls = []

        def run(argv, env=None, data=None, timeout=None):
            if argv[-1].endswith('dialog.ps1'):
                calls.append(dict(env))
                return answers[env['SPEEDY_MODE']] + '\r\n' if env['SPEEDY_MODE'] in answers else 'cancel\r\n'
            calls.append(dict(env or {}, script=argv[-1]))
            return other(argv, env) if other else ''
        patch = mock.patch.object(speedy, 'run', run)
        patch.start()
        self.addCleanup(patch.stop)
        return calls

    def test_simple_tools_come_back_as_actions(self):
        readme = self.path('proj', 'readme.md')
        self.assertEqual(self.ex.run_tool('path', readme), ('path', readme))
        self.assertEqual(self.ex.run_tool('info', readme), ('info', readme))
        self.assertEqual(self.ex.run_tool('open', readme), ('view', readme, None))
        self.assertEqual(self.ex.run_tool('work', self.cwd), ('workspace', self.cwd))
        self.assertIsNone(self.ex.run_tool('work', readme))

    def test_open_on_a_folder_opens_and_selects_it_without_an_action(self):
        sub = self.path('proj', 'sub')
        self.assertIsNone(self.ex.run_tool('open', sub))
        self.assertEqual(self.ex.selected, sub)
        self.assertTrue(self.row_of(sub)[0]['open'])

    def test_the_tools_that_write_refuse_a_disk(self):
        for tool in ('copy', 'rename', 'trash'):
            self.assertEqual(self.ex.run_tool(tool, self.ex.drive), ('say', explorer.DISK_SAID))

    def test_mkdir_asks_and_makes_the_folder(self):
        calls = self.dialogs({'mkdir': 'mkdir ' + b64('Nueva ñ')})
        self.changed.reset_mock()
        self.assertIsNone(self.ex.run_tool('mkdir', self.cwd))
        new = self.path('proj', 'Nueva ñ')
        self.assertTrue(os.path.isdir(new))
        self.assertEqual((calls[0]['SPEEDY_MODE'], calls[0]['SPEEDY_FILE']), ('mkdir', self.cwd))
        self.assertEqual(self.ex.selected, new)
        self.changed.assert_called()
        self.assertIn('Nueva ñ', [row['name'] for row in self.ex.rows()])

    def test_mkdir_cancelled_or_with_a_bad_name_makes_nothing(self):
        self.dialogs({'mkdir': 'cancel'})
        self.assertIsNone(self.ex.run_tool('mkdir', self.cwd))
        self.dialogs({'mkdir': 'mkdir ' + b64('a/b')})
        self.assertIsNone(self.ex.run_tool('mkdir', self.cwd))
        self.assertEqual(sorted(os.listdir(self.cwd)), ['empty', 'readme.md', 'sub'])

    def test_rename_a_file_in_its_folder(self):
        readme = self.path('proj', 'readme.md')
        calls = self.dialogs({'rename': 'rename ' + b64('leeme.md')})
        self.assertIsNone(self.ex.run_tool('rename', readme))
        self.assertEqual((calls[0]['SPEEDY_MODE'], calls[0]['SPEEDY_KIND']), ('rename', 'file'))
        self.assertFalse(os.path.exists(readme))
        self.assertTrue(os.path.exists(self.path('proj', 'leeme.md')))
        self.assertIn('leeme.md', [row['name'] for row in self.ex.rows()])

    def test_rename_a_folder_keeps_it_apart_from_a_name_in_use(self):
        calls = self.dialogs({'rename': 'rename ' + b64('empty')})
        self.assertEqual(self.ex.run_tool('rename', self.path('proj', 'sub')),
                         ('say', 'ya hay un empty en esa carpeta'))
        self.assertEqual(calls[0]['SPEEDY_KIND'], 'dir')
        self.assertTrue(os.path.isdir(self.path('proj', 'sub')))

    def test_trash_sends_to_the_recycle_bin_once_confirmed(self):
        readme = self.path('proj', 'readme.md')
        sent = []

        def bin_it(argv, env):
            sent.append((argv[-1], env['SPEEDY_FILE']))
            os.remove(env['SPEEDY_FILE'])
            return ''
        calls = self.dialogs({'delete': 'delete'}, other=bin_it)
        self.assertIsNone(self.ex.run_tool('trash', readme))
        self.assertEqual(calls[0]['SPEEDY_MODE'], 'delete')
        self.assertIn('DeleteFile', sent[0][0])
        self.assertIn('SendToRecycleBin', sent[0][0])
        self.assertEqual(sent[0][1], readme)
        self.assertNotIn('readme.md', [row['name'] for row in self.ex.rows()])

    def test_trash_cancelled_deletes_nothing_and_a_failed_one_says_so(self):
        readme = self.path('proj', 'readme.md')
        sent = []
        self.dialogs({'delete': 'cancel'}, other=lambda argv, env: sent.append(1))
        self.assertIsNone(self.ex.run_tool('trash', readme))
        self.assertEqual(sent, [])
        self.dialogs({'delete': 'delete'})
        self.assertEqual(self.ex.run_tool('trash', readme), ('say', 'no pude borrar readme.md'))
        self.assertTrue(os.path.exists(readme))

    def test_trash_a_folder_uses_the_directory_call_and_selects_its_parent(self):
        sub = self.path('proj', 'sub')
        scripts = []

        def bin_it(argv, env):
            scripts.append(argv[-1])
            shutil.rmtree(env['SPEEDY_FILE'])
            return ''
        self.dialogs({'delete': 'delete'}, other=bin_it)
        self.ex.selected = sub
        self.assertIsNone(self.ex.run_tool('trash', sub))
        self.assertIn('DeleteDirectory', scripts[0])
        self.assertEqual(self.ex.selected, self.cwd)

    def test_copy_puts_the_file_on_the_clipboard_and_mentions_it(self):
        readme = self.path('proj', 'readme.md')
        calls = self.dialogs({}, other=lambda argv, env: 'copied\r\n')
        self.assertEqual(self.ex.run_tool('copy', readme), ('mention', readme))
        self.assertIn('SetFileDropList', calls[0]['script'])
        self.assertEqual(calls[0]['SPEEDY_FILE'], readme)
        self.assertEqual(self.ex.clip, (readme, 'file'))

    def test_a_copy_the_clipboard_refused_says_so(self):
        self.dialogs({})
        self.assertEqual(self.ex.run_tool('copy', self.path('proj', 'readme.md')), ('say', 'no pude copiar readme.md'))

    def test_paste_copies_what_was_copied_into_the_folder(self):
        source = self.path('proj', 'readme.md')
        other = self.path('other')
        self.dialogs({'paste': 'copy'}, other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', source)
        self.assertIsNone(self.ex.run_tool('paste', other))
        self.assertTrue(os.path.exists(os.path.join(other, 'readme.md')))
        self.assertTrue(os.path.exists(source))
        self.assertEqual(self.ex.selected, os.path.join(other, 'readme.md'))
        self.assertIsNotNone(self.ex.clip)

    def test_paste_moves_and_forgets_what_was_taken(self):
        source = self.path('proj', 'sub')
        other = self.path('other')
        calls = self.dialogs({'paste': 'move'}, other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', source)
        self.assertIsNone(self.ex.run_tool('paste', other))
        self.assertTrue(os.path.exists(os.path.join(other, 'sub', 'a.txt')))
        self.assertFalse(os.path.exists(source))
        self.assertIsNone(self.ex.clip)
        paste = next(call for call in calls if call.get('SPEEDY_MODE') == 'paste')
        self.assertEqual((paste['SPEEDY_FILE'], paste['SPEEDY_TARGET']), (source, other))

    def test_paste_a_folder_copies_all_it_holds(self):
        source = self.path('proj', 'sub')
        self.dialogs({'paste': 'copy'}, other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', source)
        self.ex.run_tool('paste', self.path('other'))
        self.assertTrue(os.path.exists(self.path('other', 'sub', 'b.pdf')))

    def test_paste_where_the_name_is_taken_asks_a_new_one(self):
        source = self.path('proj', 'sub', 'a.txt')
        target = self.path('other')
        open(os.path.join(target, 'a.txt'), 'w').close()
        calls = self.dialogs({'paste': 'copy', 'rename': 'rename ' + b64('a (2).txt')}, other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', source)
        self.assertIsNone(self.ex.run_tool('paste', target))
        rename = next(call for call in calls if call.get('SPEEDY_MODE') == 'rename')
        self.assertEqual((rename['SPEEDY_TARGET'], rename['SPEEDY_NAME']), (target, 'a (2).txt'))
        self.assertTrue(os.path.exists(os.path.join(target, 'a (2).txt')))

    def test_paste_into_the_same_folder_asks_a_name_and_only_copies(self):
        source = self.path('proj', 'readme.md')
        calls = self.dialogs({'paste': 'move', 'rename': 'rename ' + b64('readme (2).md')},
                             other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', source)
        self.assertIsNone(self.ex.run_tool('paste', self.cwd))
        paste = next(call for call in calls if call.get('SPEEDY_MODE') == 'paste')
        self.assertEqual(paste['SPEEDY_ONLY'], 'copy')
        self.assertTrue(os.path.exists(source))
        self.assertFalse(os.path.exists(self.path('proj', 'readme (2).md')))

    def test_paste_a_folder_into_itself_is_refused_and_paste_with_nothing_says_so(self):
        self.assertEqual(self.ex.run_tool('paste', self.cwd)[0], 'say')
        self.dialogs({}, other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', self.cwd)
        self.assertEqual(self.ex.run_tool('paste', self.path('proj', 'sub')),
                         ('say', 'proj no puede ir dentro de sí misma'))

    def test_mark_viewed_turns_the_file_green(self):
        readme = self.path('proj', 'readme.md')
        self.assertNotIn('48;2;81;207;102m', self.ex.draw(LEFT, HEIGHT, WIDTH))
        self.ex.mark_viewed(readme)
        self.assertIn('48;2;81;207;102m', self.ex.draw(LEFT, HEIGHT, WIDTH))
        self.changed.assert_called()
        # The popup closed: the mark goes, and the folder of the file is the row selected.
        self.ex.unmark_viewed(readme)
        self.assertNotIn('48;2;81;207;102m', self.ex.draw(LEFT, HEIGHT, WIDTH))
        self.assertEqual(self.ex.selected, self.cwd)

    # ---- Claude's look and behavior

    def test_the_names_are_in_numeric_order_whatever_the_case(self):
        for name in ('file10.txt', 'file2.txt', 'File1.txt'):
            open(os.path.join(self.cwd, name), 'w').close()
        self.ex.forget(self.cwd)
        files = [row['name'] for row in self.ex.rows() if row['kind'] == 'file' and row['depth'] == 1 + len(
            explorer.chain_of(self.cwd, self.ex.drive)) - 1]
        self.assertEqual(files, ['File1.txt', 'file2.txt', 'file10.txt', 'readme.md'])

    def test_match_spans_are_the_runs_of_the_patterns_own_letters(self):
        spans = explorer.match_spans
        self.assertEqual(spans('*.pdf', 'b.pdf'), [(1, 5)])
        self.assertEqual(spans('inf', 'Informe.txt'), [(0, 3)])
        self.assertEqual(spans('a?c*.txt', 'abcde.txt'), [(0, 1), (2, 3), (5, 9)])
        self.assertEqual(spans('*.imagenes', 'foto.PNG'), [(4, 8)])
        self.assertEqual(spans('*.videos', 'x.d.mts'), [])
        self.assertEqual(spans('*.pdf', 'b.txt'), [])
        # The parts of a joined pattern, those that touch made one.
        self.assertEqual(explorer.pattern_spans('boca && *.videos', 'boca.mp4', False), [(0, 4), (4, 8)][:0] or [(0, 8)])
        self.assertEqual(explorer.pattern_spans('boca || gol', 'gol.txt', False), [(0, 3)])
        self.assertEqual(explorer.pattern_spans('videos/', 'videos', True), [(0, 6)])
        self.assertEqual(explorer.pattern_spans('videos/', 'videos', False), [])

    def test_a_match_is_white_and_bold_with_no_fill_on_the_row(self):
        a = self.path('proj', 'sub', 'a.txt')
        self.search('*.txt', self.found(a, self.path('other', 'c.txt')))
        drawn = self.ex.draw(LEFT, HEIGHT, WIDTH)
        # Only the matched run is white and bold; the rest of the name keeps the file's yellow.
        self.assertIn('\x1b[0;1;38;2;255;255;255m.txt', drawn)
        self.assertTrue(re.search('59m +a\x1b\\[0;1;38;2;255;255;255m\\.txt', drawn))
        self.assertNotIn('48;2;255;212;59', drawn)

    def test_the_selected_row_is_filled_whole_with_its_color_and_dots(self):
        readme = self.path('proj', 'readme.md')
        sub = self.path('proj', 'sub')
        self.press(readme, col=12)
        drawn = self.ex.draw(LEFT, HEIGHT, WIDTH)
        self.assertIn('\x1b[0;1;38;2;26;26;26;48;2;255;212;59m' + ' ' * (2 * self.row_of(readme)[0]['depth']) + '  readme.md', drawn)
        self.assertIn('\x1b[0;1;38;2;26;26;26;48;2;255;212;59m ⋯ ', drawn)
        self.press(sub, col=12)
        drawn = self.ex.draw(LEFT, HEIGHT, WIDTH)
        self.assertIn('\x1b[0;1;38;2;26;26;26;48;2;116;192;252m' + ' ' * (2 * self.row_of(sub)[0]['depth']) + '▸ sub', drawn)
        self.assertNotIn('48;2;255;212;59', drawn)

    def test_the_pointer_fills_the_row_under_it_and_underlines_a_crumb(self):
        sub = self.path('proj', 'sub')
        _, y = self.row_of(sub)
        self.assertTrue(self.ex.pointer(LEFT + 12, y))
        self.assertFalse(self.ex.pointer(LEFT + 13, y))
        drawn = self.ex.draw(LEFT, HEIGHT, WIDTH)
        self.assertIn('\x1b[0;38;2;26;26;26;48;2;116;192;252m' + ' ' * (2 * self.row_of(sub)[0]['depth']) + '▸ sub', drawn)
        # Away from the panel the fill goes; on a crumb the folder is underlined in blue.
        self.assertTrue(self.ex.pointer(1, 1))
        self.assertNotIn('48;2;116;192;252', self.ex.draw(LEFT, HEIGHT, WIDTH))
        piece = next(one for one in self.ex.crumbs(WIDTH) if one['text'] == 'proj')
        self.assertTrue(self.ex.pointer(LEFT + piece['at'] + 1, 3))
        self.assertIn('\x1b[0;4;38;2;116;192;252mproj', self.ex.draw(LEFT, HEIGHT, WIDTH))

    def test_the_rows_are_made_again_only_when_what_they_show_changed(self):
        rows = self.ex.rows()
        self.assertIs(self.ex.rows(), rows)
        self.ex.pointer(LEFT + 12, 8)
        self.assertIs(self.ex.rows(), rows)
        # A folder read again, a folder opened: new rows.
        self.ex.forget(self.path('proj'))
        changed = self.ex.rows()
        self.assertIsNot(changed, rows)
        self.ex.expanded.add(explorer.key_of(self.path('proj', 'sub')))
        self.assertIn('a.txt', [row['name'] for row in self.ex.rows()])

    def test_widths_of_plain_and_wide_text(self):
        self.assertEqual(explorer.cells('readme.md'), 9)
        self.assertEqual(explorer.clip('readme.md', 4), ('read', 4))
        self.assertEqual(explorer.cells('ℹ\ufe0f a'), 4)
        self.assertEqual(explorer.clip('📂 docs', 3), ('📂 ', 3))
        self.assertEqual(explorer.clip('a📂b', 2), ('a', 1))

    def test_a_header_control_under_the_pointer_is_named_on_the_path_row(self):
        collapse = next(one for one in self.ex.tabs(WIDTH) if one[2] == 'collapse')
        self.assertTrue(self.ex.pointer(LEFT + collapse[0] + 1, 2))
        row2 = [text for row, _, text in visible(self.ex.draw(LEFT, HEIGHT, WIDTH)) if row == 3][0]
        self.assertTrue(row2[:collapse[1]].endswith(' colapsar '), row2)
        _, _, at, _ = self.ex.field_geometry(WIDTH)
        for offset, name in ((0, 'buscar'), (3, 'y (&&)'), (6, 'o (||)')):
            self.assertTrue(self.ex.pointer(LEFT + at + offset + 1, 4))
            row2 = [text for row, _, text in visible(self.ex.draw(LEFT, HEIGHT, WIDTH)) if row == 3][0]
            self.assertIn(' %s ' % name, row2)
        # ⚙ → Etiquetas off: no name.
        self.ex.labels = False
        self.assertTrue(self.ex.pointer(LEFT + collapse[0] + 1, 2))
        self.assertNotIn('colapsar', self.ex.draw(LEFT, HEIGHT, WIDTH))

    def test_a_row_under_the_pointer_stays_as_it_is_while_a_dialog_is_up(self):
        sub = self.path('proj', 'sub')
        _, y = self.row_of(sub)
        with self.ex.holding():
            self.assertFalse(self.ex.pointer(LEFT + 12, y))
            self.assertIsNone(self.ex.click(LEFT + 12, y, 2))
            self.assertIsNone(self.ex.menu)
        self.assertTrue(self.ex.pointer(LEFT + 12, y))

    def test_the_scroll_bar_has_a_track_and_a_thumb_that_jumps_and_follows_the_pointer(self):
        self.many(80)
        drawn = self.ex.draw(LEFT, HEIGHT, WIDTH)
        self.assertIn('38;2;116;192;252m █', drawn)
        self.assertIn('38;2;58;58;58m █', drawn)
        top = self.ex.scroll
        bar = LEFT + WIDTH - 1
        self.assertIsNone(self.ex.click(bar, HEIGHT, 0))
        self.assertGreater(self.ex.scroll, top)
        self.assertTrue(self.ex.pointer(bar, explorer.HEAD_ROWS + 1, left_down=True))
        self.assertEqual(self.ex.scroll, 0)
        self.ex.release()
        self.assertIsNone(self.ex.grab)
        self.assertFalse(self.ex.pointer(bar, HEIGHT, left_down=True))
        # A tree that fits keeps its track, with no thumb.
        self.ex.navigate(self.cwd)
        self.ex.expanded = {explorer.key_of(self.ex.drive)}
        self.assertNotIn('38;2;116;192;252m █', self.ex.draw(LEFT, HEIGHT, WIDTH))

    def test_and_and_or_join_patterns_in_the_field_and_give_it_the_keys(self):
        self.ex.text = 'boca'
        at = self.ex.field_geometry(WIDTH)[2]
        self.assertIsNone(self.ex.click(LEFT + at + 3, 4, 0))
        self.assertEqual((self.ex.text, self.ex.focused), ('boca && ', True))
        self.assertIn('\x1b[0;1;38;2;81;207;102m&& ', self.ex.draw(LEFT, HEIGHT, WIDTH))
        self.ex.focused = False
        at = self.ex.field_geometry(WIDTH)[2]
        self.assertIsNone(self.ex.click(LEFT + at + 6, 4, 0))
        self.assertEqual((self.ex.text, self.ex.focused), ('boca || ', True))
        self.assertEqual(explorer.joined_field('', '&&'), '')
        self.assertEqual(explorer.joined_field('a  ||', '&&'), 'a && ')

    def test_the_enter_control_searches_what_the_field_holds(self):
        self.ex.text = '*.txt'
        at = self.ex.field_geometry(WIDTH)[2]
        spawned = []

        def spawn(argv, env=None, stdin=False):
            spawned.append(env)
            return Fake(self.found(self.path('other', 'c.txt')))
        with mock.patch.object(speedy, 'spawn', spawn):
            self.assertIsNone(self.ex.click(LEFT + at + 1, 4, 0))
            self.ex.thread.join(5)
        self.assertEqual(spawned[0]['SPEEDY_PATTERN'], '*.txt')
        self.assertIsNotNone(self.ex.filter)

    def test_a_pasted_path_loses_its_at_quotes_and_slashes(self):
        for text, path in (('@C:\\a b\\c.txt', 'C:/a b/c.txt'), ('"D:\\x\\"', 'D:/x'), ("'C:/a/b/'", 'C:/a/b'),
                           ('d:', 'd:/'), ('mac:', 'mac:/'), ('mac:/Users/ana/', 'mac:/Users/ana'),
                           ('  C:\\  ', 'C:/')):
            self.assertEqual(explorer.pasted_path(text), path, text)
        for text, is_path in (('C:\\x', True), ('D:', True), ('mac:/Users', True), ('sub/a.txt', True),
                              ('*.pdf', False), ('sub/', False), ('/videos', False), ('a && b/c', False)):
            self.assertEqual(explorer.is_path_text(text), is_path, text)

    def go(self, text):
        self.ex.focused = True
        self.ex.text = ''
        action = None
        for sign in text:
            self.ex.key(sign)
        action = self.ex.key('\r')
        return action

    def test_a_relative_path_is_taken_from_the_sessions_folder(self):
        self.assertIsNone(self.go('sub/a.txt'))
        self.assertEqual(self.ex.selected, self.path('proj', 'sub', 'a.txt'))
        self.assertTrue(self.row_of(self.path('proj', 'sub'))[0]['open'])
        self.assertTrue(self.row_of(self.ex.selected)[0]['found'])
        self.assertEqual(self.ex.text, '')
        self.assertTrue(self.ex.centered)

    def test_a_disk_pasted_goes_to_its_root_and_what_is_not_there_says_so(self):
        letter = explorer.drive_label(self.ex.drive)
        self.assertIsNone(self.go(letter))
        self.assertEqual(explorer.key_of(self.ex.selected), explorer.key_of(self.ex.drive))
        self.assertEqual(self.go('nada/aqui.txt'), ('say', 'no existe %s' % os.path.join(self.cwd, 'nada', 'aqui.txt')))
        self.assertEqual(self.go('Q:/x')[0], 'say')
        # A path to go to clears a filter.
        self.ex.text = ''
        self.search('*.txt', self.found(self.path('other', 'c.txt')))
        self.assertIsNotNone(self.ex.filter)
        self.go(self.path('other').replace('\\', '/'))
        self.assertIsNone(self.ex.filter)

    def test_a_press_takes_the_found_mark_off(self):
        self.go('sub/a.txt')
        self.assertIn('48;2;255;212;59', self.ex.draw(LEFT, HEIGHT, WIDTH))
        self.press(self.path('proj', 'readme.md'), col=12)
        drawn = self.ex.draw(LEFT, HEIGHT, WIDTH)
        self.assertNotIn('a.txt\x1b[0m', drawn.split('readme.md')[0][-5:])
        self.assertIsNone(self.ex.found)

    def test_the_menu_is_a_rounded_frame_with_no_title_as_wide_as_its_longest_text_plus_eight(self):
        readme = self.path('proj', 'readme.md')
        self.press(readme, col=12, button=2)
        rows = self.ex.rows()
        box = self.ex.menu_box(rows)
        self.assertEqual((box['width'], box['height']), (len('Renombrar archivo') + 8, 6 + 2))
        # Under the row where there is room, else over it; from the cell it was asked at.
        index = [row['path'] for row in rows].index(readme) - self.ex.scroll
        self.assertEqual(box['top'], index - box['height'])
        self.assertEqual(box['left'], 12)
        lines = [text for _, _, text in visible(self.ex.draw(LEFT, HEIGHT, WIDTH))]
        framed = [line for line in lines if '╭' in line]
        self.assertEqual(len(framed), 1)
        self.assertIn('╭' + '─' * (box['width'] - 2) + '╮', framed[0])
        self.assertNotIn('✕', '\n'.join(framed))
        self.assertTrue(any('│ 📂  Abrir archivo' in line for line in lines))

    def test_the_menu_opens_under_a_row_with_room_and_the_dots_put_it_at_the_right_edge(self):
        sub = self.path('proj', 'sub')
        tall = 40
        self.ex.draw(LEFT, tall, WIDTH)
        index = [row['path'] for row in self.ex.rows()].index(sub)
        y = explorer.HEAD_ROWS + 1 + index - self.ex.scroll
        self.assertIsNone(self.ex.click(LEFT + 3, y, 2))
        box = self.ex.menu_box(self.ex.rows())
        self.assertEqual((box['top'], box['left'], box['width'], box['height']),
                         (index - self.ex.scroll + 1, 3, len('Cambiar espacio de trabajo') + 8, 8 + 2))
        self.ex.menu = None
        self.ex.click(LEFT + 3, y, 0)
        self.ex.click(LEFT + self.ex.tree_width() - 1, y, 0)
        box = self.ex.menu_box(self.ex.rows())
        self.assertEqual(box['left'] + box['width'], self.ex.tree_width())

    def test_a_menu_item_runs_and_closes_and_a_press_elsewhere_closes_it(self):
        readme = self.path('proj', 'readme.md')
        self.press(readme, col=12, button=2)
        box = self.ex.menu_box(self.ex.rows())
        # The frame does nothing; a press on an item does it.
        self.assertIsNone(self.ex.click(LEFT + box['left'], explorer.HEAD_ROWS + 1 + box['top'] + 1, 0))
        self.assertIsNotNone(self.ex.menu)
        # Hovering an item fills it with its color, dark on it.
        y = explorer.HEAD_ROWS + 1 + box['top'] + 1
        self.assertTrue(self.ex.pointer(LEFT + box['left'] + 5, y))
        self.assertIn('\x1b[0;1;38;2;26;26;26;48;2;255;212;59m 📂  ', self.ex.draw(LEFT, HEIGHT, WIDTH))
        self.assertEqual(self.ex.click(LEFT + box['left'] + 5, y, 0), ('run', 'open', readme))
        self.assertIsNone(self.ex.menu)
        self.press(readme, col=12, button=2)
        self.assertIsNone(self.ex.click(LEFT + 1, explorer.HEAD_ROWS + 1, 0))
        self.assertIsNone(self.ex.menu)
        # Esc closes it too, and any other key is agy's.
        self.press(readme, col=12, button=2)
        self.assertEqual(self.ex.key('x'), ('agy', 'x'))
        self.assertIsNone(self.ex.key('\x1b'))
        self.assertIsNone(self.ex.menu)

    def test_a_grey_item_says_why_and_still_runs_to_say_it(self):
        self.press(self.cwd, col=12, button=2)
        rows = self.ex.tool_rows(self.cwd, True)
        paste = next(one for one in rows if one[0] == 'paste')
        self.assertEqual((paste[1], paste[3], paste[4]), ('↧', 'Pegar: primero copiá algo', False))
        disk = self.ex.tool_rows(self.ex.drive, True)
        self.assertEqual([one[3] for one in disk if not one[4]], [
            'Copiar: no se hace con un disco', 'Pegar: primero copiá algo', 'Renombrar: no se hace con un disco',
            'Borrar: no se hace con un disco'])
        self.assertEqual(self.ex.run_tool('paste', self.cwd), ('say', 'primero copiá un archivo o una carpeta'))

    def test_the_nerd_glyphs_replace_the_emoji_of_the_header_and_the_menu(self):
        self.ex.icons = 'nerd'
        rows = [text for _, _, text in visible(self.ex.draw(LEFT, HEIGHT, WIDTH))]
        self.assertIn('\uf066', rows[DISKS])
        self.assertIn('\uf002', rows[FIELD])
        self.press(self.path('proj', 'readme.md'), col=12, button=2)
        self.assertIn('\uf0c5', '\n'.join(self.texts()))

    def test_a_tool_other_than_copy_and_paste_lets_go_of_what_was_copied(self):
        self.dialogs({}, other=lambda argv, env: 'copied')
        self.ex.run_tool('copy', self.path('proj', 'readme.md'))
        self.ex.run_tool('info', self.path('proj', 'readme.md'))
        self.assertIsNotNone(self.ex.clip)
        self.ex.run_tool('path', self.path('proj', 'readme.md'))
        self.assertIsNone(self.ex.clip)

    def test_the_toolkit_helpers(self):
        self.assertEqual(explorer.panel_width(100), 44)
        self.assertEqual(explorer.panel_width(200), 60)
        self.assertEqual(explorer.free_name('informe.txt', False, {'informe (2).txt'}), 'informe (3).txt')
        self.assertEqual(explorer.free_name('fotos', True, set()), 'fotos (2)')
        self.assertEqual(explorer.cells('📂 a'), 4)
        self.assertEqual(explorer.fit('abcdef', 4), 'abc…')


class FakeMachine:
    """remote.py as it answers for a Mac with a few folders; nothing reaches a real machine."""

    def __init__(self, reach=True):
        self.reach = reach
        self.calls = []
        self.tree = {'/': [('Users', 'dir')], '/Users': [('ana', 'dir')],
                     '/Users/ana': [('docs', 'dir'), ('nota 10.txt', 'file'), ('nota 2.txt', 'file')],
                     '/Users/ana/docs': []}

    def __call__(self, argv, env=None, data=None, timeout=None):
        mode, env = argv[-1], env or {}
        path = env.get('SPEEDY_PATH', '')
        self.calls.append((mode, env.get('SPEEDY_HOST'), path))
        if not self.reach:
            return ''
        if mode == 'hosts':
            return json.dumps(['mac']) + '\n'
        if mode == 'home':
            return json.dumps({'home': '/Users/ana'}) + '\n'
        if mode == 'list':
            if path not in self.tree:
                return json.dumps({'error': 'no'}) + '\n'
            return json.dumps({'entries': [{'name': name, 'kind': kind, 'isLink': False}
                                           for name, kind in self.tree[path]]}) + '\n'
        if mode == 'stat':
            kind = 'dir' if path in self.tree else 'file' if any(
                path == (folder.rstrip('/') + '/' + name) for folder, items in self.tree.items()
                for name, _ in items) else ''
            return json.dumps({'kind': kind}) + '\n'
        if mode == 'info':
            return json.dumps({'rows': [['Nombre', path.rsplit('/', 1)[-1]]]}) + '\n'
        return json.dumps({'said': 'done'}) + '\n'


class MacTest(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix='explorer-mac-'))
        self.fake = FakeMachine()
        self.changed = mock.Mock()
        self.said = []
        for patch in (mock.patch.object(speedy, 'run', self.fake), mock.patch.object(explorer, '_HOSTS', None),
                      mock.patch.object(explorer, 'HOMES', {})):
            patch.start()
            self.addCleanup(patch.stop)
        self.addCleanup(shutil.rmtree, self.root, True)
        self.ex = explorer.Explorer(self.root, self.changed, self.said.append)
        self.addCleanup(self.ex.close)
        self.wait(lambda: 'mac:/' in self.ex.drives)
        self.ex.draw(LEFT, HEIGHT, WIDTH)

    def wait(self, test, seconds=5):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if test():
                return
            time.sleep(0.02)
        raise AssertionError('it did not come')

    def press_tab(self, kind, argument=None):
        tab = next(one for one in self.ex.tabs(WIDTH) if one[2] == kind and one[3] == argument)
        return self.ex.click(LEFT + tab[0] + 1, 2, 0)

    def texts(self):
        return [text for _, _, text in visible(self.ex.draw(LEFT, HEIGHT, WIDTH))]

    def test_each_machine_remote_names_is_a_disk_tab_after_this_ones(self):
        self.assertEqual(self.ex.drives[-1], 'mac:/')
        self.assertEqual(explorer.drive_label('mac:/'), 'mac')
        self.assertIn(' mac ', self.texts()[DISKS])
        self.assertIn(('hosts', '', ''), self.fake.calls)
        self.changed.assert_called()

    def test_pressing_the_machine_lists_its_root_then_goes_to_its_home(self):
        self.assertIsNone(self.press_tab('drive', 'mac:/'))
        self.assertEqual(self.ex.drive, 'mac:/')
        self.wait(lambda: self.ex.selected == 'mac:/Users/ana')
        self.wait(lambda: 'nota 2.txt' in [row['name'] for row in self.ex.rows()])
        names = [row['name'] for row in self.ex.rows()]
        self.assertEqual(names[0], 'mac:/')
        # Folders first, then the files, by name with numbers as numbers.
        self.assertEqual(names[names.index('docs'):], ['docs', 'nota 2.txt', 'nota 10.txt'])
        self.assertIn(('list', 'mac', '/'), self.fake.calls)
        self.assertIn(('home', 'mac', '/'), self.fake.calls)
        self.assertIn('mac', self.texts()[PATH])
        self.assertIn('ana', self.texts()[PATH])

    def test_a_machine_that_does_not_answer_says_so(self):
        self.fake.reach = False
        self.press_tab('drive', 'mac:/')
        self.wait(lambda: '(sin conexión por ssh)' in [row['name'] for row in self.ex.rows()])

    def test_the_arrow_refuses_a_remote_path_and_work_is_not_offered_there(self):
        self.press_tab('drive', 'mac:/')
        self.wait(lambda: self.ex.selected == 'mac:/Users/ana')
        action = self.press_tab('reveal')
        self.assertEqual(action[0], 'say')
        self.assertIn('otra máquina', action[1])
        tools = [one[0] for one in self.ex.tool_rows('mac:/Users/ana', True)]
        self.assertNotIn('work', tools)
        self.assertEqual(tools, ['mkdir', 'copy', 'paste', 'path', 'rename', 'trash', 'info'])

    def test_a_remote_file_opens_as_its_viewed_mark_and_its_path_is_the_machines(self):
        path = 'mac:/Users/ana/nota 2.txt'
        self.assertEqual(self.ex.run_tool('path', path), ('path', '/Users/ana/nota 2.txt'))
        self.assertEqual(self.ex.run_tool('open', path), ('view', path, None))
        self.assertEqual(self.ex.viewed, explorer.key_of(path))
        self.assertEqual(self.ex.info_rows(path), [('Máquina', 'mac'), ('Nombre', 'nota 2.txt')])

    def test_a_remote_filter_asks_remote_py_to_find(self):
        spawned = []

        def spawn(argv, env=None, stdin=False):
            spawned.append((argv, env))
            return Fake([json.dumps({'paths': ['mac:/Users/ana/nota 2.txt'], 'seen': 3, 'done': True})])
        self.ex.drive = 'mac:/'
        with mock.patch.object(speedy, 'spawn', spawn):
            self.ex.focused = True
            self.ex.key('nota')
            self.ex.key('\r')
            self.ex.thread.join(5)
        argv, env = spawned[0]
        self.assertEqual(argv[-2:][1], 'find')
        self.assertEqual((env['SPEEDY_HOST'], env['SPEEDY_PATTERN']), ('mac', 'nota'))
        self.assertTrue(env['SPEEDY_TOKEN'])
        names = [row['name'] for row in self.ex.rows()]
        self.assertEqual(names, ['mac:/', 'Users', 'ana', 'nota 2.txt'])

    def test_a_paste_from_here_to_the_machine_is_a_push_and_from_it_a_pull(self):
        local = os.path.join(self.root, 'a.txt')
        open(local, 'w').close()
        answers = {'paste': 'copy', 'rename': 'cancel'}

        def dialog(mode, path, kind='file', target='', name='', only=''):
            return (answers[mode], '') if mode in answers else ('cancel', '')
        self.ex.dialog = dialog
        self.ex.clip = (local, 'file')
        self.assertIsNone(self.ex.paste('mac:/Users/ana/docs'))
        self.assertIn(('push', 'mac', '/Users/ana/docs/a.txt'), self.fake.calls)
        self.ex.clip = ('mac:/Users/ana/nota 2.txt', 'file')
        self.assertIsNone(self.ex.paste(self.root))
        self.assertIn(('pull', 'mac', '/Users/ana/nota 2.txt'), self.fake.calls)
        self.ex.clip = ('mac:/Users/ana/nota 2.txt', 'file')
        self.assertIsNone(self.ex.paste('mac:/Users/ana/docs'))
        self.assertIn(('paste', 'mac', '/Users/ana/nota 2.txt'), self.fake.calls)


if __name__ == '__main__':
    unittest.main()
