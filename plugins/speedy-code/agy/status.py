"""speedy-code's status line for agy, the one Claude Code's speedy draws, with what agy knows.

agy runs it as its status line command (the host sets it for its session only, in place of the one in
agy's settings) with the session's JSON on stdin, much as Claude Code gives its own: the version, the
model, the context window, and the Gemini limits of 5 hours and of the week (`quota`), each with the
fraction left and when it starts again. It prints one line, in the colors, levels and order of
Claude Code's speedy status line (statusline.py, ⚙️ → Barra de estado), under agy's prompt.

Usage: status.py [STARTED [FILE]]   STARTED is when the host started, in seconds since 1970: the session's time.
With FILE, agy's JSON is left in it for the host, which draws the line on a row of its own, and nothing is printed.
"""

import datetime
import json
import os
import sys
import time
import unicodedata

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'statusline'))
import statusline as claude_line  # noqa: E402

# agy's own blue, the one its model's name is drawn in.
C_AGY = '1;38;2;138;180;248'
# Which of agy's limits stands for each of Claude Code's.
LIMITS = (('five_hour', '5hs', 'gemini-5h'), ('seven_day', 'semana', 'gemini-weekly'))


def width_of(text):
    """The cells `text` may take at most, colors aside: a sign of ambiguous width (▰, ⏱), a glyph of Nerd
    Fonts or an emoji counted as two. agy wraps a line it measures past the window and the screen it draws
    then slides up a row: the line is kept within the widest count."""
    plain = claude_line.ANSI.sub('', text)
    return sum(2 if unicodedata.east_asian_width(sign) in 'WFA' or 0xe000 <= ord(sign) <= 0xf8ff else
               0 if unicodedata.combining(sign) or sign in '\ufe0e\ufe0f' else 1 for sign in plain)


def limit_of(quota, name, now):
    """{used_percentage, resets_at} of one of agy's limits, as statusline.py takes Claude Code's; None
    when agy gives no such limit."""
    one = (quota or {}).get(name)
    if not isinstance(one, dict) or one.get('remaining_fraction') is None:
        return None
    used = (1 - claude_line.number(one['remaining_fraction'])) * 100
    # agy's own time first: the seconds left were counted when agy wrote them, not as the line is drawn.
    try:
        at = datetime.datetime.fromisoformat(str(one['reset_time']).replace('Z', '+00:00')).timestamp()
        return {'used_percentage': used, 'resets_at': int(at)}
    except (KeyError, ValueError):
        pass
    resets = one.get('reset_in_seconds')
    return {'used_percentage': used, 'resets_at': now + claude_line.number(resets) if resets is not None else None}


def line_of(data, columns, levels, priority, icons='emoji', app='', update=False, started=None, now=None):
    """The status line for agy's JSON `data` in `columns` cells: the parts by priority, each that fits."""
    paint, sign = claude_line.paint, claude_line.SIGNS[icons]
    now = time.time() if now is None else now

    def rank(key):
        return priority.index(key) + 1 if key in priority else len(priority) + 1

    def level_color(used, yellow, red):
        return (claude_line.C_RED if used >= levels[red] else
                claude_line.C_YELLOW if used >= levels[yellow] else claude_line.C_GREEN)

    def meter(percent, color):
        full = int(round(min(100, max(0, percent)) / 100 * 4))
        return paint('▰' * full, color) + paint('▱' * (4 - full), claude_line.C_DIM)

    def part(name, value, tone):
        return paint(name, claude_line.C_LABEL) + ' ' + paint(value, tone)

    window = data.get('context_window') or {}
    size = claude_line.number(window.get('context_window_size'))
    used = window.get('used_percentage')
    if used is None:
        remaining = window.get('remaining_percentage')
        used = 100 - claude_line.number(remaining) if remaining is not None else 0
    used = round(claude_line.number(used))
    ctx_color = level_color(used, 'contextYellow', 'contextRed')
    amount = ' ' + paint('%s/%s' % (claude_line.format_tokens(size * used / 100), claude_line.format_tokens(size)),
                         ctx_color) if size else ''
    warning = ' ' + paint('%s  compactar' % sign['warning'], claude_line.C_RED) if used >= levels['contextRed'] else ''
    context = paint('ctx:', claude_line.C_LABEL) + ' ' + meter(used, ctx_color) + ' ' + paint('%d%%' % used, ctx_color) \
        + amount + warning
    tokens = ' '.join([part('in', claude_line.format_tokens(window.get('total_input_tokens')), claude_line.C_IN),
                       part('out', claude_line.format_tokens(window.get('total_output_tokens')), claude_line.C_OUT)])
    version = data.get('version')
    core = paint('agy:v%s' % version, C_AGY) if version else ''
    parts = [{'rank': rank('core'), 'full': core}]
    if started:
        parts.append({'rank': rank('time'), 'full': paint('%s %s' % (sign['time'], claude_line.format_duration(
            (now - started) * 1000)), claude_line.C_TIME)})
    parts += [{'rank': rank('tokens'), 'full': tokens}, {'rank': rank('context'), 'full': context}]
    for key, label, name in LIMITS:
        limit = limit_of(data.get('quota'), name, now)
        if limit is None:
            continue
        limit_used = round(limit['used_percentage'])
        limit_color = level_color(limit_used, 'limitYellow', 'limitRed')
        short = paint(label, C_AGY) + ' ' + meter(limit_used, limit_color) + ' ' + paint('%d%%' % limit_used, limit_color)
        if limit_used >= levels['limitRed']:
            short += ' ' + paint(sign['warning'], claude_line.C_RED) + ' '
        reset = claude_line.format_reset(limit['resets_at'])
        full = short + (' ' + paint('%s %s' % (sign['reset'], reset), claude_line.C_LABEL) if reset else '')
        parts.append({'rank': rank(key), 'full': full, 'short': short})
    if app:
        mark = ' ' + paint('↓', claude_line.C_UPDATE) if update else ''
        parts.append({'rank': rank('app'), 'full': paint(app, claude_line.C_APP) + mark})

    # As statusline.py: by rank, each in its short form while it fits; then the limits take their reset time
    # back with the room left. The first always goes.
    visible = width_of
    room = columns - 2 if columns > 0 else float('inf')
    ranked = sorted(parts, key=lambda one: one['rank'])
    taken = 0
    for one in ranked:
        form = one.get('short') or one['full']
        if not visible(form):
            continue
        gap = 3 if taken else 0
        if taken > 0 and taken + gap + visible(form) > room:
            break
        one['shown'] = form
        taken += gap + visible(form)
    for one in ranked:
        if one.get('shown') and one.get('short'):
            more = visible(one['full']) - visible(one['short'])
            if taken + more <= room:
                one['shown'] = one['full']
                taken += more
    shown = [one['shown'] for one in parts if one.get('shown')]
    bar = paint(' │ ', claude_line.C_DIM)
    if core and parts[0].get('shown'):
        return parts[0]['shown'] + ' ' + paint('»', claude_line.C_DIM) + ' ' + bar.join(shown[1:])
    return bar.join(shown)


def centered(data, columns, started=None, icons=None, now=None, app=None):
    """The status line for `data` in `columns` cells, centered with spaces, as the host draws it on its row; `app`
    is speedy-code's version when the host knows it, else the one Claude Code last wrote."""
    home = os.path.expanduser('~')
    levels, priority, own_icons, saved_app, update = claude_line.load_levels(
        os.path.join(home, '.claude', 'speedy-code', 'levels.json'))
    line = line_of(data, columns, levels, priority, icons or own_icons, app or saved_app, update, started, now)
    return ' ' * max(0, (columns - 1 - width_of(line)) // 2) + line


def main():
    raw = sys.stdin.buffer.read().decode('utf-8', errors='replace')
    if not raw.strip():
        return
    data = json.loads(raw)
    if len(sys.argv) > 2:
        # For the host: agy's JSON left where it reads it, nothing printed (agy then gives the line no row).
        target = sys.argv[2]
        with open(target + '.tmp', 'w', encoding='utf-8') as file:
            json.dump(data, file)
        os.replace(target + '.tmp', target)
        return
    home = os.path.expanduser('~')
    levels, priority, icons, app, update = claude_line.load_levels(
        os.path.join(home, '.claude', 'speedy-code', 'levels.json'))
    try:
        started = float(sys.argv[1]) if len(sys.argv) > 1 else None
    except ValueError:
        started = None
    columns = int(claude_line.number(data.get('terminal_width')))
    line = line_of(data, columns, levels, priority, icons, app, update, started)
    pad = (columns - 1 - width_of(line)) // 2 if columns > 0 else 0
    sys.stdout.buffer.write(('\x1b[0m' + '\u00a0' * max(0, pad) + line + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
