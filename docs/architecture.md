# How speedy-code works

A Claude Code mod: one hooks module (`hooks/register.tsx`) the engine loads, and a few scripts it
runs as processes. Read this before changing the voice, the dictation or the footer: most of what
looks odd in the code is the answer to something that broke.

## The pieces

| Piece | Runs as | Talks to the mod by |
| --- | --- | --- |
| `hooks/register.tsx` | the hooks module, in Claude Code | — |
| `hooks/control.tsx` | a `Client` surface module, per footer control | `surface.post({ isClicked })` → `ui.message` |
| `hooks/tree.tsx` | a `Client` surface module, one for the explorer's whole tree: the rows shown, the row selected, a row's menu | `surface.post({ pick, isFolder })`, `{ toggle }`, `{ act, path }`, `{ drop }` → `ui.message`; the prop `pick` back, the row the hooks module selects by itself (after 🗑 and ✏) |
| `hooks/scrollbar.tsx` | a `Client` surface module, the explorer's scroll bar | `surface.post({ scrollTo })` → `ui.message` |
| `hooks/crumbs.tsx` | a `Client` surface module, the explorer's path under its disks | `surface.post({ go })` → `ui.message` |
| `hooks/speak.ps1` | PowerShell, one per narration | stdout lines; a pause file |
| `hooks/tts.py` | Python, started by `speak.ps1` | the audio files it writes |
| `hooks/listen.py` | Python, one per dictation | stdout lines; a stop file |
| `hooks/polish.py` | Python, one per 🖋️ click | stdin and stdout, JSON in ASCII |
| `hooks/thumb.tsx` | a `Client` surface module, a kept image's preview in the ▾ menu beside 🖼️ | `surface.post({ isClicked })` → `ui.message` |
| `hooks/speak.py`, `play.py` | Python, macOS's narration (`afplay`) | stdout lines; a pause file |
| `statusline/statusline.py` | Python, run by Claude Code for its status line | stdout: the line; reads `levels.json` |
| `setup/install.ps1`, `install.sh` | PowerShell or bash, from ⚙️ → Instalación or the repository's installer | stdout lines |
| `agy/host.py` | Python, the `agy` command: agy in a pseudo console with speedy around it | — (its own process; shares the store and `levels.json`) |

Every Python script runs in one environment of the mod's own, `~/.claude/speedy-code/venv`, Python
3.12. The data folder
`~/.claude/speedy-code` also holds the pause and stop files and `listen.log`.

Saved across sessions, in the plugin store (`~/.claude/plugins/store/speedy-code_*.json`):
`isEnabled`, `picks` (a voice per language and `active`, the language narrated in), `mic`,
`socials` (accounts by network: `github`, then `github#2`, `github#3`...).

## The footer

- **Controls are `Client`s, not `Button`s.** A `Button` inverts its colors under the pointer and no
  prop turns that off; a `Client` (`control.tsx`) draws its label and posts on a left-button press.
  It posts on the press, not the release, and its region is wider than its glyph: a click need not
  land exactly.
- **A `Client` gets no background either way, and an emoji takes no color.** State shows by glyph:
  🔊/🔇, 🔵/🔴 for the microphone, ⏳ for the pen.
- **Play and pause use text glyphs (⏵ ⏸︎ ⧗), never emojis:** emoji widths differ from one to the next,
  so the footer moved as play turned to pause. U+FE0E asks for the text form.
- **Nothing hides:** play and the clip stay in place, gray, while the narrator is off. Controls that
  appeared and disappeared moved the rest.
- **A pane is not used for the menus.** A pane opened from a `Client` counts as unasked, and an
  unasked pane needs 110 columns or more; it also laid itself out differently with the width. The
  menus draw in the band above the prompt instead, framed. The band has no sticky rows (taller than
  its rows, it scrolls whole), and the engine caps it at half the terminal: the voice menu pages its
  voices and the settings split the networks into two tables to fit it.
- **The frame's title sits on its top border** by drawing order: the title row comes after the
  framed box in the tree (`column-reverse`, `marginBottom={-1}`), so it paints over the border, and
  paints its own letters alone. `position: absolute` is clipped and draws nothing.
- **Claude Code's own `[-]` on the band cannot be hidden or hooked**: no event reaches the mod.

## Reading aloud

1. `turn.complete` hands the answer to `readAnswer()`, which queues it; `readWaiting()` takes the first when
   nothing is made nor listened to, and is called again as each audio ends. `plain()` strips markdown. A press of
   the person's goes straight to `narrate()` or the player, a sound or a video opened in the popup holds the voice
   until its `media ended` or its close (`openedSound`), and `prompt.submit` empties the queue only for a
   prompt of theirs (`e.origin.kind`).
2. In the language narrated in and up to 3000 characters (`guessLanguage()` counts stopwords): read
   as it is. Otherwise Haiku translates it (short) or summarizes it (long). The narration is kept,
   so reading it again calls no model.
3. `speak.ps1` cuts it in up to five parts at sentence ends; `tts.py` makes the first alone, then the
   rest at once while the first plays (five Python processes at once were slower than one: 8.1 s to
   the first sound against 2.8 s). Two `MediaPlayer`s alternate so the next part is already open.
4. Audio is kept an hour as `%TEMP%\speedy-code-<hash>-<n>.mp3`, named by voice, rate and text, so
   sessions never share a file and reading again starts in under a second.
5. Pause: the mod writes `pause` or `play` to a file of that narration's own,
   `~/.claude/speedy-code/control-<uuid>.txt`. One shared file let one session pause another's
   voice. A read that meets the mod writing fails on Windows: it is read again on the next tick
   instead of ending the narration.
6. Switching off while it reads pauses (the audio is kept); switching on goes on.
7. `history.py` joins the parts into the project's own folder, `speedy-code/audio/<projectKey()>` under the app
   data, and keeps the newest 10 there. The name is the path, to be read, and
   a sum of it (`mi-app` and `mi/app` read the same); agy's `project_key()` and OpenCode's and Pi's `projectKey()`
   name it the same.

## Dictation

`listen.py` records 16 kHz mono by WASAPI (MME cuts device names at 31 characters) and feeds it to
NVIDIA's Nemotron 3.5 ASR Streaming (0.6B, Q8_0 GGUF, the model Handy uses) through `transcribe-cpp`,
the engine behind Handy, on the CPU. The model lives at `~/.claude/speedy-code/models`. It loads in
about half a second and transcribes about 7× faster than real time, so the words follow the voice
by about a second.

How the words reach the prompt:

- The stream's `text().committed` only grows. Each new piece is a `text <n> <piece>` line, appended
  to the prompt **as it is**: the model can cut a word in two (`princi`, `pal.`), so `listen.py`
  keeps its spaces and `register.tsx` adds none. A phrase's first piece starts with a space; the
  mod drops it only at the prompt's start or after a space already there.
- `tentative` is a `partial` line, shown above the prompt. Nemotron rarely leaves anything
  tentative: it commits as it goes.
- A pause of 0.8 s (loudness over a learned noise floor, low because headsets are quiet) ends the
  phrase: `finalize()` hands over its last word, and a fresh stream starts the next phrase.
- Blocks waiting when a feed ends are fed together, so a slow feed never leaves the model behind.

Gotchas, each one measured:

- `language` takes the model's own tags: `es` is refused, `es-US` and `es-ES` are taken. `listen.py`
  maps the narration's language to them (`es` → `es-US`).
- The model takes no vocabulary list (`transcribe-cpp` says so and ignores it): "commit" can come
  out "camit". The 🖋️ pen fixes those.
- The engine writes notes on stderr as it loads. PowerShell 5.1 takes any stderr line as a failure,
  even redirected, so `listen.py` points its stderr at `os.devnull` before importing it; errors
  still reach stdout as `error …`.

`listen.py --check LANG` loads the model and answers `ok <language>` or `fail <why>`: the setup tab
and `install.ps1` use it. `listen.log` keeps each dictation's microphone, language and levels.
`NARRADOR_LISTEN_FILE` (raw 16 kHz float32) stands for the microphone in a test.

## The pen (🖋️)

`polish.py` asks Groq's `openai/gpt-oss-120b`, the key from `GROQ_API_KEY`. It exists because the
mod's own `$.http.fetch` decoded Groq's UTF-8 as another encoding ("mágica" came back "m?gica"):
the mod and the script talk in pure ASCII (`\uXXXX`), so nothing on the way can break an accent. If
the draft changed while Groq answered, nothing is overwritten.

## Attachments and the pen

A pasted image or text lives in the draft as its chip, `[Image #1]` or `[Pasted text #2 +40 lines]`;
a draft written back without the chip loses the attachment. The pen sends each chip to Groq as a
`[[n]]` marker it is told to keep, and puts the chips back; one the model dropped goes at the end.

## Image paste and send

No mod API attaches an image to the draft, and a prompt a mod submits drops pasted images and `@`
mentions. So 🖼️ and ⏎ have Windows press Alt+V and Enter (`SendKeys`): the terminal, just clicked,
has the focus.

## Exit

✕ runs `/exit` through `$.command.run`. On `session.end` (not `/clear`, not a resume), the mod puts
`claude --resume <id>` on the clipboard: it cannot print after Claude Code closes.

## Settings fields

A user name is text at rest and a field only while edited: an `Input` drawn at rest did not always
show the value it was given, and its Enter label took a second line. Fields are keyed by how many
times the settings opened, so each opening starts from what is saved.

## Status line

`statusline/statusline.py` (Windows and macOS alike, run with the mod's Python) reads the JSON Claude Code
sends on stdin: `version`, `cost`, `context_window` (`used_percentage`, `context_window_size`,
`current_usage`) and `rate_limits`. The tokens the context holds are `input + cache_creation + cache_read` of
the last request. The yellow and red levels, the parts' priority, the icon set and speedy-code's version come
from `~/.claude/speedy-code/levels.json`, which the mod writes; a missing or broken file falls back to the
defaults (context 60/80, limits 75/90). A model's own weekly limit is asked of Anthropic apart from the line and
kept in `usage.json`. The only clicks it takes are links (OSC 8, Ctrl+click): Claude Code's notes and the
account's usage page; the footer is where the model and effort are changed. `statusline/switch.py` points
`settings.json`'s `statusLine` at it, or gives back the one the person had.

speedy-code's version is `vyy.mmdd(hhmm)`, the newest commit of the two clones (this one and OpenCode's), in
Buenos Aires time: Claude Code's mod (`versionNow`), OpenCode's port and agy's host (`speedy.version_now`) each
ask git for both and take the newest, so the three apps show one version.

## Narrow terminals

The status line reads its width from the `COLUMNS` environment variable, which Claude Code sets (a
program it runs has no console of its own to ask). Its parts are taken by rank in their short form until one does not
fit, then the limits get their reset time back while there is room; a lower rank never takes a higher
one's place. The footer reads `e.viewport.columns`, which every drawing carries and which a resize
redraws. `footerGroups()` builds the controls in groups with their widths; `footerFit()` picks those
that fit by `FOOTER_RANKS`; the ones left out are kept in `hiddenGroups` for the ⋯ panel, which draws
the very same Clients, so a click there runs the footer's own handler.

## Model and effort in the footer

`/model` and `/effort` typed in the terminal are not events a mod sees. The model is polled every
1.5 s (`$.session.model()`). The effort rides on each model request: a `turn.step` hook reads
`e.effort`, keeps it, and redraws the footer. `turn.step` streams, so its hook must be an
`async function*` that ends with `return yield* next(e)`; a plain async hook fails validation.

## Gotchas when editing these files

- PowerShell 5.1 reads a script without a BOM in the system code page: `.ps1` files with accents are
  saved as UTF-8 with BOM, and set `[Console]::OutputEncoding` to UTF-8.
- PowerShell 5.1 turns a native program's stderr into errors under `$ErrorActionPreference = 'Stop'`
  (uv writes its notes there): run such programs with it set to `Continue`, and judge by exit code.
- PowerShell variables are case-insensitive: `$PARTS` and `$parts` are one variable. It bit the old
  PowerShell status line twice: a color `$MODEL` was the model's name `$model`, and a parameter `$label` was
  the color `$LABEL`. Name colors `$C_…` in any script.
- The status line Claude Code runs is a copy, at `~/.claude/speedy-code/statusline.py`. Each
  session start copies it again when it is switched on, so a new version of the mod reaches it.
- In the hooks module, every function that takes `$` is declared at the top of the file; the
  validator refuses one declared inside `register`.
- A test that mocks `state.get` must seed every atom a drawing reads.
- A test hook on a streaming event (`turn.step`) is registered before the first `$` call, and
  returns the event's result (`{ turnId, index, answer, toolUses }`); `ui.find` with `in:` throws
  when the keyed element is not drawn, it does not return undefined.
- `⚠` is drawn two columns wide by most terminals but counted as one: leave two spaces after it, or
  it covers the next glyph.
