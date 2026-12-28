# speedy-code for the Antigravity CLI (agy)

The same bar of buttons, explorer and status line as speedy-code in Claude Code, for Google's Antigravity
CLI. agy lets no plugin draw in its screen, so a small host (`host.py`) runs agy in a pseudo console and
draws speedy around it: the bar on the last row, the status line over it, the explorer at the right.

## Install

The repository's installer does it, with the rest of speedy-code (see the [README](../../../README.md)):
its last step, **Creando el comando agy**, needs agy itself installed first, with its own installer. To run only that step again:

```powershell
# Windows
& "$HOME\.claude\speedy-code\venv\Scripts\python.exe" "$HOME\.claude\local-mods\plugins\speedy-code\setup\agy_command.py" install
```

```bash
# macOS
~/.claude/speedy-code/venv/bin/python ~/.claude/local-mods/plugins/speedy-code/setup/agy_command.py install
```

Then open a new terminal.

## Run

```
agy
```

That is all: `agy` opens agy with the bar, as `claude` opens Claude Code with speedy's footer. Every flag
of agy goes through (`agy -c`, `agy --conversation <id>`, `agy --model …`). On leaving, the window says the
command that comes back to the conversation, `agy --conversation <id>`, already typed at the prompt.

What the bar has nothing to add to goes straight to agy, with no host in between:

| Typed | Runs |
| --- | --- |
| `agy`, `agy -c`, `agy --conversation <id>`, `agy -i "…"` | agy with the bar |
| `agy conversations list`, `agy update`, any subcommand | agy alone |
| `agy -p "…"`, `agy --help`, `agy … \| more` (a pipe) | agy alone |
| `SPEEDY_AGY_PLAIN=1 agy` (PowerShell: `$env:SPEEDY_AGY_PLAIN=1; agy`) | agy alone |

### How the `agy` command works

`setup/agy_command.py install` writes a launcher named `agy` into `~/.claude/speedy-code/command`
(`agy.cmd`, and `agy` for Git Bash, on Windows; `agy` on macOS) and puts that folder first on the PATH:
on Windows in the user's Path, on macOS in `~/.zshrc` (and `~/.bash_profile` when there is one), between a
comment line naming the script and the `export PATH=…` line. The launcher runs `host.py` of the clone at
`~/.claude/local-mods`, so a `git pull` updates it with nothing to install again. The host
finds agy itself by its own path (`%LOCALAPPDATA%\agy\bin\agy.exe`, `~/.local/bin/agy`, else the next
`agy` on the PATH), never the launcher, so agy's own updates are not touched.

`agy_command.py remove` takes the launcher and the PATH entry away; the setup's uninstaller runs it.
`plugins/speedy-code/agy/speedy-agy.cmd` still runs the host by its whole path, for a shortcut made before.

## Permission mode (▾ beside the mode)

The mode's button opens the same **Modo de Permisos** panel as Claude Code's footer: Manual, Aceptar
ediciones, Plan, YOLO and Auto, the one in use marked. Manual, Aceptar ediciones, Plan and Auto are agy's
own shift+tab modes: the host presses shift+tab until agy's log names the one picked. YOLO is agy's
`--dangerously-skip-permissions`, which agy only takes as it starts, so picking YOLO (or leaving it) runs
`/exit` and starts agy again on the same conversation with the flag (or with `--mode <picked>`). agy
always opens in YOLO; `agy --mode plan` (or `accept-edits`, `auto`) typed at the shell opens in that mode instead.

## ☰ Historial de Chats

The menu lists the conversations agy keeps of the project worked in (its git repository, the folders inside it
and its worktrees; else the folder), newest first, each with when it last changed, the open one marked; a click
goes back to one, as `/resume <id>`. A conversation 📍 moved to another folder is of that folder's project. They are
read from agy's own `conversation_summaries.db`, never written. The last row opens agy's own `/resume`, which
lists those of every folder; so does ☰ when that file cannot be read. The texts and images copied, unlike the
chats and the audios, are one history for every project.

## A panel of agy open

A click on the branch, at the end of the bar, opens the repository's page in the browser, as in Claude Code; with no
page the bar says so.

A button of the bar works with one of agy's own panels open (`/model`, `/resume`, `/config`…): the host
presses Esc until agy's prompt is back, then does the button's work (× leaves, 📥 pastes, ⏎ sends…). While agy
asks something only the person may answer (a permission, whether to trust a folder), no Esc is sent and the bar
says so. A menu of the host's own closes when another button is pressed, or on a click outside it, which then
does its own work.

Leaving (×, `/exit`): the window is cleared, the command back to the conversation is written there and put on
the clipboard (`agy --conversation <id>`, after `cd <folder>; ` when the conversation works in another folder
than the terminal's), and the shell's prompt comes back free. Nothing is typed at the prompt any more.

## The explorer and agy's prompt

The explorer, at the right, ends on the row above the line that opens agy's prompt, as in Claude Code: the
prompt's lines, the status line and the bar go on to the window's edge under it, and as the prompt grows the
explorer gets shorter. agy draws its screen at one width, so the text typed in the prompt still wraps where the
explorer begins.

**✕**, alone at the right of the explorer's first row (grey, over ↗, as in Claude Code), closes the explorer,
as 📁 on the bar does: agy gets the whole width back.

The host keeps a copy of agy's screen (pyte) to know where the prompt is. agy edits a long prompt with a tab
backwards (`CSI Z`), which pyte does not know: the copy is taught it (`mirror_parts`), or the prompt was lost
and the explorer drawn over it. And agy's deletes and inserts of characters (`CSI P`, `CSI @`) move the rest
of the window's row, which holds the explorer too: they reach the window fenced (`fenced`), so the panel's
names never slide into agy's columns.

## A conversation's folder

agy works in the folder it is started in. The host keeps each conversation's folder (`conversations.json` in its
state folder, the newest 200): the one it started in, or the one 📍 moved it to. `agy --conversation <id>` (also
`--conversation=<id>`, `-r`, `--resume`) opens the conversation in that folder whichever folder the terminal is
in, and the notice line says **esta conversación sigue en \<folder\>**; a recorded folder that is gone is
ignored. 📍 in the explorer, once the folder is picked, asks **Nuevo Chat** (a new conversation there) or
**Seguir esta** (this conversation goes on there, and the folder is recorded); with no conversation yet, a new
one starts without asking.

## The answers that wait, and each project's audios

An answer that ends while another audio is being made, sounds or is paused waits for it, in order, and is read
once that one ends or its popup is closed; what is pressed by hand sounds at once. A voice's sample and a sound
or a video opened from the explorer count as one. An answer that ends while you are elsewhere (another terminal or tab,
a browser) does not sound: its popup waits here, paused, until you come back and press play. A popup is seen, and
sounds, only while you are in agy's terminal: in another one, or with agy's minimized, it hides and pauses, and goes
on when you are back; it opens in the window agy runs in, herdr's included. The
host asks the terminal to report its focus (`?1004h`) and passes it on to agy when agy asks for it too. 🔇, 🧹 and the exit forget the ones waiting. 📎 lists, and 🗑️ clears, only the audios of the project agy works in: its git repository, else its
folder, the same ones Claude Code shows there.

## The audio history's commits, and the microphone

📎 has **≡ leer los últimos commits** after the rows that read: the folder's last 20 commits, newest first,
each with ▶ to read its whole message in the narrator's language (translated first when written in another);
**‹ volver al historial** goes back. The reading is the message alone, with no remark about its language; ⚙ →
Barra de Estado has **≡ Commits**, the language commits are read in (**Narrador** or one of its languages, with
**‹** and **›**); while a commit plays, the player shows its hash and subject and its arrows read the commit
after or before it, round past the ends; closing the popup while it waits cancels that reading, and a commit
already read in the session plays its kept audio again at once. A microphone picked in 🎙's menu while the dictation is on is used at
once: the capture ends, writing what it heard, and starts again with the picked device (blue while the engine
loads again, then red).

## Foco (right of the mode)

The same **Foco** as Claude Code's bar, on agy's transcript verbosity: `Foco: on ▾` (green) is `low`, only the
answers, the steps folded into a line of tokens; `Foco: off ▾` (red) is `high`, every tool call, command and
thought; `Foco: medio ▾` (yellow) is `medium`, agy's own default, which groups them. Its **Modo Foco** menu lists
**Foco desactivado (off)** and **Foco activado (on)**. agy reads its settings file only as it starts, so the host
picks the level in agy's own `/config` → Verbosity (search, ↑ to the level, Enter) and closes it, and agy writes
`~/.gemini/antigravity-cli/settings.json`; the bar reads that file. Off by default, as in Claude Code: the setup
sets `verbosity` to `high` once, where none was chosen. Ctrl+O still unfolds one step.

## Limits on the status line (5hs, semana)

agy runs its status line command only when something happens in the session, and the quota it hands it
then can be hours old. So the host asks `agy usage --json` every 60 s (hidden, as OpenCode's speedy asks its
server every minute) and draws the line with those limits over agy's. Each reset is agy's own time
(`reset_time`), never the seconds left counted again at each redraw. Google AI Pro has a 5-hour and a weekly
limit; there is no monthly one.

## New models

The model button opens agy's own list (`/model`), which already has a model the day agy offers it. The host
adds the notice: it asks `agy models` as it starts and every hour (hidden), and when agy lists a model it did
not list before, a note on the bar says so once: **speedy: hay un modelo nuevo: Claude Opus 5.6. Está en el
menú del modelo.** (several: `hay modelos nuevos: A · B · C (+2 más)`). A model is its name without the
effort agy lists it at (`Claude Opus 5.6 (High)` and `(Low)` are one). The names seen are kept in
`model-names.json`, in the host's state folder, for every host, and read again at each look: with several
hosts open the first to see a model tells it, the others do not. The first list ever is remembered in silence,
with nothing to compare it with. With the notices off in ⚙ a new model waits: it is told once they are on. agy failing or listing nothing changes nothing, and is asked again five
minutes later, not an hour.

## speedy-code's version (vyy.mmdd(hhmm))

The status line ends with speedy-code's version, the same one Claude Code and OpenCode show: the moment of
the newest commit of the two clones (`~/.claude/local-mods` and `~/.config/opencode/plugins/speedy-code`), in
Buenos Aires time. The host asks git for it when it starts and every minute, so a pull shows without a new
session, and the version matches on Windows and on macOS once both are updated.

## Settings (⚙)

⚙ opens Claude Code's own settings menu, as wide as the window, in four tabs and the same order and colors:

- **Instalación**: each setup step with ✔ / ✘ and what it found (python, packages, model, microphones, fonts, ffmpeg,
  git, accessibility, Groq key; uv, voices, remotes and prefs show what the last run told), and the buttons
  **Instalar / reparar todo**, **Instalar sin dictado (750 MB menos)** and **Desinstalar** (asked twice, the second
  within 10 s). On Windows they run `setup/install.ps1` / `uninstall.ps1`, on macOS `setup/install.sh` / `uninstall.sh`,
  and the last lines they print show under the buttons.
- **Barra de Estado**: Barra speedy-code, Iconos (with the `prueba:` glyphs), Commits, Ver labels, Avisos (agy's own), the
  terminal's font (JetBrains Mono or Meslo, by `setup/terminal_font.py`) and its size, COLORES (the four levels) and
  PRIORIDAD AL ACHICARSE (▲ ▼), and **Restaurar los valores por defecto**.
- **Redes Sociales**: the table Red / Usuario / Link; **+** adds an account of a network, **−** removes an added one,
  a click on a user name types it (Enter keeps it, Esc leaves it). The Redes ▾ menu of the bar updates at once.
- **agy**: **🔧 Configuración de agy**, agy's own `/config`; then Claude Desktop's terminal: the font it needs for
  the icons (`JetBrainsMono NF`, in Desktop's Settings → Appearance → Code font family) and **Copiar**, which puts
  the name on the clipboard (a click on the name does too).

Levels, priority, font, size and accounts are written to Claude Code's store (`~/.claude/plugins/store/speedy-code_*`)
and the levels and priority to `~/.claude/speedy-code/levels.json`, so Claude Code and agy share them. Every row is a
table (name 28 cells, state 27, then its buttons) and each icon is a single-cell sign, so the columns line up.

## Platforms

- **Windows**: Windows Terminal, with PowerShell or Git Bash in it. agy runs in a ConPTY (pywinpty).
- **macOS**: any terminal (Terminal, iTerm2, Ghostty…). agy runs in a POSIX pty (ptyprocess); the popups are
  the Mac ones Claude Code's speedy uses (hooks/*.py, Quick Look where pywebview is missing), 📸 is macOS'
  own capture, the clipboard is pbpaste/pbcopy, the explorer's tabs are `/` and each disk under `/Volumes`,
  and "Abrir con Finder" shows a file in Finder. Leaving prints the way back but does not type it at the
  prompt (Windows does). The clipboard's history (▾ menus) keeps only what the bar's buttons keep: there is
  no watcher of the Mac's clipboard yet.

To get it on the Mac after a `git pull`, run the setup once, which installs ptyprocess and the
`agy` command: `bash ~/.claude/local-mods/plugins/speedy-code/setup/install.sh`, then open a new terminal.

## Files

```text
host.py        the host: agy in a pseudo console, the bar, the menus, the status line's row
explorer.py    the explorer at the right, Claude Code's (filters with && and ||, another machine by ssh)
speedy.py      what the buttons do: the voice, the histories, the capture, the pen, the dictation
status.py      speedy's status line, from the JSON agy hands its status line command
speedy-agy.cmd the host by its whole path (Windows)
test_*.py      the tests: python -m unittest test_host test_explorer test_speedy test_command test_mac
```

Tests, from this folder, with the mod's Python:

```powershell
& "$HOME\.claude\speedy-code\venv\Scripts\python.exe" -m unittest test_host test_explorer test_speedy test_command test_mac
```

On macOS: `~/.claude/speedy-code/venv/bin/python -m unittest …` with the same modules.
