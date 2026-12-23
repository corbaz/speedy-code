# speedy-code

**Hablale a Claude Code y escuchalo responder.** Un plugin de Claude Code para Windows y macOS: lee
las respuestas en voz alta con las voces neurales de Microsoft Edge, convierte tu voz en el prompt
mientras hablás, con un modelo que corre en tu máquina, y suma al pie de la pantalla una barra de atajos
(copiar, pegar texto o imagen, corregir el prompt con IA, enviar, conversación nueva, tus redes, salir y volver).

*Talk to Claude Code and hear it answer: Edge neural voices, local dictation streamed as you speak, prompt tools
and a footer of shortcuts. Windows and macOS.*

---

## Install

Requirements: [Claude Code](https://claude.com/claude-code) and git. Nothing needs administrator rights;
everything else (uv, Python 3.12, the voices, the dictation and its model, about 750 MB) is installed
under the user's own folders.

The setup also checks what the plugin uses beside its own Python, and ⚙️ → **Instalación** shows each step:
ffmpeg (on Windows downloaded when there is none, about 120 MB, into the plugin's own folder; on macOS
optional, `brew install ffmpeg`), git, the other machines reached by ssh, and macOS's Accessibility
permission. Office is not needed: on Windows the setup adds readers for its old files (.doc, .xls, .ppt).

- **Instalar sin dictado** installs all but the dictation's model (750 MB less).
- **Desinstalar**, pressed twice, removes what the setup installed (the Python environment, the model and
  its own ffmpeg) and keeps the audios, images, history and settings. From a terminal:
  `plugins/speedy-code/setup/uninstall.ps1` or `uninstall.sh`.

Linux is not supported.

### Windows

```powershell
git clone https://github.com/corbaz/speedy-code "$HOME\.claude\local-mods"
powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\.claude\local-mods\install.ps1"
```

Option: `-GroqKey <key>` (saves the key the 🖋️ button uses).

### macOS

```bash
git clone https://github.com/corbaz/speedy-code ~/.claude/local-mods
bash ~/.claude/local-mods/install.sh
```

Then allow your terminal in System Settings → Privacy & Security → Accessibility (🖼️ and ⏎ press keys).
For 🖋️, export `GROQ_API_KEY` in `~/.zshrc`.

Both scripts add the clone as the `speedy-code` marketplace, install the plugin and run the setup.
Restart Claude Code: the footer shows at the bottom right. ⚙️ → **Instalación** → **Instalar / reparar
todo** runs the same setup again at any time.

### Antigravity CLI (agy)

With agy installed, the installer's last step makes `agy` open agy with speedy's bar, explorer and status
line, as `claude` opens Claude Code with its footer: open a new terminal and type `agy`. Subcommands,
`-p` and pipes go to agy alone. See [plugins/speedy-code/agy/README.md](plugins/speedy-code/agy/README.md).
Windows and macOS.

### Pi and Gentle Shell

speedy-code also runs inside the Pi coding agent (`pi`) and Gentle Shell's CLI (`gentle-shell`), as an
extension that lives in OpenCode's repository: the same bar, status line, narrator, dictation, histories, ⚙
and explorer. Its install and what differs there are in
[speedy-code-opencode](https://github.com/corbaz/speedy-code-opencode#pi-and-gentle-shell).

### Update

```bash
cd ~/.claude/local-mods          # Windows: cd $HOME\.claude\local-mods
git pull
claude plugin marketplace update speedy-code
```

Then restart Claude Code (or 🔄 in the footer). `agy` runs the clone's host, so the pull updates it too.

speedy-code shows one version, `vyy.mmdd(hhmm)`, at the end of the status line of Claude Code, OpenCode and
agy: the moment of the newest commit of this clone and OpenCode's
(`~/.config/opencode/plugins/speedy-code`), so with both up to date every app, on Windows and on macOS, shows
the same one.

### Claude Desktop's terminal

Claude Desktop (Claude's desktop app) has a terminal of its own, which does not take the font speedy sets for
the other terminals: the Nerd Fonts icons show as empty boxes there. In Claude Desktop: Settings → Appearance →
**Code font family**: `JetBrainsMono NF`, and the size in **Code font size**. ⚙️ → **Claude Code** says the
same, and a click on the name (or on **Copiar**) copies it.

### From GitHub, without a clone

In Claude Code: `/plugin marketplace add corbaz/speedy-code`, then `/plugin install speedy-code@speedy-code`,
restart, and click ⚙️ → Instalación → **Instalar / reparar todo**.

### For an AI agent installing it

Read [INSTALL-AI.md](INSTALL-AI.md): the steps, in order, for Claude Code, agy, OpenCode, Pi and Gentle Shell, how to read the
installers' output, how to check that every app shows the same version, and what is left to the person.

The setup also sets `defaultToAgentsView: false` in `~/.claude.json`, so `claude` opens a normal session
(a copy of the file as it was is kept as `~/.claude.json.bak`).

## What it does

See [plugins/speedy-code/README.md](plugins/speedy-code/README.md): every footer control, the voice
menu, dictation, settings, privacy.

## Repository

```text
.claude-plugin/marketplace.json   the marketplace Claude Code installs from
plugins/speedy-code/              the plugin: what Claude Code copies and runs
  hooks/register.tsx                the mod: footer, menus, narration, dictation, settings
  hooks/control.tsx                 a footer control with no hover background
  hooks/thumb.tsx                   a kept image's preview drawn in the terminal's cells
  hooks/tree.tsx                    the explorer's tree: its rows, the row selected, a row's menu
  hooks/scrollbar.tsx               the explorer's scroll bar
  hooks/crumbs.tsx                  the explorer's path: each folder down to the row selected
  hooks/speak.ps1, tts.py           the voice: Edge TTS in parts, played with pause and resume
  hooks/speak.py, play.py, player.py  the voice on macOS (afplay)
  hooks/listen.py                   dictation: microphone, pauses, streamed words
  hooks/polish.py                   the 🖋️ button: Groq, in ASCII both ways
  hooks/leave.py                    leaving: outlives Claude Code to clear the terminal and write the command back
  hooks/view_file.ps1, view_file.py the viewer's popup: documents, sheets, slides, images, sound, video
  hooks/legacy_office.py            Office's old files (.doc, .xls, .ppt) read with no Office
  hooks/remote.py                   another machine's disks, by ssh
  hooks/find_files.py               the explorer's filter
  setup/install.ps1, install.sh     installs everything beside the code (Windows, macOS)
  setup/extras.py                   the setup's checks: ffmpeg, git, the other machines, Accessibility
  setup/uninstall.ps1, uninstall.sh removes what the setup installed, and nothing of the person's
  setup/claude_prefs.py             Claude Code preferences the setup sets
  setup/nerd_font.py                the icons' font, installed and added to Windows Terminal
  setup/terminal_font.py            ⚙️ → Fuente de la terminal: JetBrains Mono or Meslo in each terminal
  setup/agy_command.py              the `agy` command: agy with the bar, first on the PATH
  agy/                              speedy-code for the Antigravity CLI: the host, its explorer, its tests
  statusline/                       the colored status line (statusline.py) and its switch (switch.py)
  tests/speedy-code.test.tsx        the tests
  types/index.d.ts                  the state contract
install.ps1, install.sh           install from a clone (Windows, macOS)
INSTALL-AI.md                     the install steps for an AI agent (Claude Code, agy and OpenCode)
docs/architecture.md              how it works inside, and what was learned building it
```

## Develop

The plugin is read from its folder: an edit takes effect with 🔄 (or `/reload-plugins`), no build.

```powershell
claude plugin test plugins/speedy-code       # the tests (about two minutes)
claude plugin validate plugins/speedy-code   # what Claude Code would refuse
```

Type-check with `tsc` against the types Claude Code writes beside a loaded mod
(`plugins/speedy-code/.claude-plugin/types/`, ignored by git). Read
[docs/architecture.md](docs/architecture.md) before changing the voice, the dictation or the footer.

## License

[MIT](LICENSE) © 2026 Julio Cesar Corbaz
