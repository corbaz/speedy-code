# speedy-code

Talk to Claude Code and hear it answer. A Claude Code mod for Windows and macOS: Edge neural voices read the
answers aloud, a local speech model turns your voice into the prompt as you speak, and a footer of shortcuts handles
the rest.

## Install

In Claude Code, in one step:

```
/plugin install speedy-code --marketplace corbaz/speedy-code
```

Restart, then click ⚙️ → Instalación → **Instalar / reparar todo**: it sets up the voices, the dictation and
the fonts. The repository's README has the installers that do both at once.

## The footer

From left to right:

| Control | What it does |
| --- | --- |
| Redes ▾ | Opens the menu of the social accounts set in ⚙️ → Redes Sociales; a click on one opens its profile in the browser |
| 📸 | First of the tools, at the left of 📋. Takes a capture of the screen with the system's own tool: Windows' snipping bar (the one `Win+Shift+S` opens), macOS' `screencapture`. Every screen is offered, so you go to the one you want and mark a rectangle or a window; Escape takes nothing. The image is left on the clipboard, pasted in the prompt as 🖼️ pastes one, and shown in a popup, framed as the others: **Guardar**, on its top line, saves it as `captura_<date>_<time>.png` in `Pictures\speedy-code` and says where. With the popup of images copied up, no preview opens: the capture comes into it as its newest card. Otherwise each capture keeps its own preview: another one closes none, so all of them stay on the screen until you close each. On Windows it opens a step aside from the one before; on macOS over it, and ✥ carries it elsewhere. The button shows ⏳ while it waits, with no name over it: the pointer stays on it, and the name would be taken in the capture |
| 📋 | Copies the draft to the clipboard |
| 📥 | Pastes the clipboard's text at the cursor |
| ▾ (beside 📥) | Each ▾ of its own (beside 📥, 🖼️ and 🎙️) sits right after its icon, as Windows Terminal draws + ▾; with Nerd Fonts it is a thin chevron. The texts copied: the last 15 texts that went through the clipboard, newest first, a line each in a grid: its number (01 to 15), when it was copied and how many lines it has, then the text (its lines joined by ⏎, cut with … where the row ends), last so a sign the terminal draws wider than counted never moves the columns. A press pastes it at the cursor as 📥 does, and the menu closes. **🗑️ Borrar Historial**, under them, forgets them all |
| 🖼️ | Pastes the clipboard's image (the system presses Alt+V on Windows, Ctrl+V on macOS, for you), or the one `.gif` file copied in the Explorer or Finder, kept moving (see the clipboard's history below) |
| ▾ (beside 🖼️) | The images copied, in a popup as Windows + V shows its history (`copies.ps1` on Windows, `copies.py` on macOS): the last 12 images that went through the clipboard, newest first, in 3 columns of 4 rows, a card each with the picture itself (its own size when it fits, made smaller when not), its number, when it was copied and its size. A card pressed closes the popup and pastes that image as 🖼️ does: it goes on the clipboard and the system presses Alt+V (Ctrl+V on macOS). **🗑️ Borrar Historial**, at the left of its top line, forgets them all and their files; **⟳ Recargar Imágenes** beside it reads the history again; the popup does so by itself too, once the history holds other images, so an image copied (or a capture of 📸) while it is up comes in. Each card has a box and a 🗑️ under its picture: a box checked pastes that image at once and leaves the popup up, so each box checked adds one more image to the prompt; unchecked, it takes that image out of the prompt again, and the rest of the prompt stays as it was. The popup opens with the boxes of the images still in the prompt checked. An image pasted from the history is not kept in it again: the popup does not reorder or redraw its cards. 🗑️ forgets that one image and its file. **ⓘ**, at the 🗑️'s left, shows that image's name, date, kind, size and path in the Info dialog over the popup, which stays up; **Copiar** puts them in the prompt and on the clipboard. Where the popup cannot come up (macOS with no pywebview), the menu above the prompt shows them as small previews drawn in the terminal's cells instead. The popup is started ahead, unseen, as the session opens: ▾ only wakes it, so it comes up in about a fifth of a second instead of two, and another starts to stand by for the next time. A second ▾ while it is coming up does nothing. |
| 🗑️ | Clears the draft |
| │ *Model* · *effort* ▾ | Opens the model menu (see below); a bar sets it apart from the tools |
| 🗣 *Voice* · *LANG* ▾ | Opens the voice menu |
| *Mode* ▾ | The permission mode in force (Manual, Ediciones, Plan, YOLO, Auto). Opens the menu that explains what each lets Claude Code do without asking; a click on one changes to it, by pressing shift+tab until it is reached. shift+tab itself works as ever, and Claude Code's own line under the prompt stays |
| Foco: off ▾ / Foco: on ▾ | Claude Code's focus view (`/focus`), right of the mode: Foco in light blue, `on` in green, `off` in red. Opens the **Modo Foco** menu, its titles in the same colors: **Foco desactivado (off)** (the default: every step, command and result shows while Claude works, so it can be stopped in time) and **Foco activado (on)** (only the prompt, a summary and the final answer); a click on one runs `/focus off` or `/focus on`. Claude Code keeps the choice in `~/.claude.json` (`briefTranscript`) for the next sessions, and `/focus` typed by hand shows in the footer within two seconds. OpenCode's and agy's bars have the same Foco, on their transcript verbosity (on: low, off: high; medio for medium) |
| 🔊 / 🔇 | Switches the narrator on and off; off while it reads, it pauses, and on again it goes on |
| ⏵ / ⏸︎ / ⧗ | Reads the last answer again / pauses / goes on; ⧗ while Haiku writes the narration. Gray only before the first answer; the narrator off (🔇) only keeps the answers from being read on their own, so this and 📎 work all the same |
| 📎 | Opens the audio menu: reads aloud the text selected with the mouse (or the clipboard's), and lists the last 10 narrations kept of the project the session works in, newest first, each with ▶ to play it; 🗑️ clears that project's from disk. A row's text takes the press as its ▶ does: the whole row plays, pauses and goes on. On Windows a kept narration plays in the viewer's popup, with its bar to seek back and forth; so does ⏵ once the answer was read and kept. With the narrator on, an answer's narration is made whole first and then plays in that popup by itself, as soon as it is ready; the popup of a sound or a video has a switch for the speed, x0.5 x0.75 x1 x1.25 x1.5 x2; a narration's popup has **Resumen** after x2: Groq (the system's `GROQ_API_KEY`) sums the narrated text up as a list of points, shown in a popup of its own over the player, drawn as a Markdown preview, with **Escuchar**, Copiar (the clipboard and the prompt), the move mark and the close mark; pressed again, it shows the same points at once. **Escuchar** reads those points aloud with the narrator's voice: they are made into one more narration, kept in the 📎 history, and play in the player in the narration's place; pressed again, it plays them again at once |
| 🎙️ ▾ | Dictates into the prompt; ▾ picks the microphone |
| 🖋️ | **Corregir Prompt**: sends the draft to Groq, which returns it with grammar, order and misheard technical words fixed; ⏳ while it works |
| ⏎ | **Enviar prompt**: sends the prompt (the system presses Enter for you, so pasted images and @ mentions go along) |
| ☰ | **Historial de Chats**: opens the menu of the conversations Claude Code keeps for this folder, newest first, each with when it last changed; a click goes back to one, as `/resume` |
| 🗜️ | Runs `/compact`; always shown, whatever the context used |
| + | **Nuevo Chat**: asks the new conversation's name in a menu above the prompt, then runs `/clear` and, with a name, `/rename`: a new conversation in this terminal, its context empty again |
| 🔄 | Runs `/reload-plugins`. When GitHub has a newer version (a yellow ↓ after the version in the status line), it takes it first, as a fast-forward that never overwrites a change of your own, then reloads |
| ⚙️ | Opens the settings |
| 🔧 | Opens Claude Code's own `/config`, as 🔧 opens agy's in agy |
| 🧹 | Closes every popup and panel at once (the menus above the prompt, the popup of images copied, the previews of 📸, the narrator's and the audios' windows, the panes beside the chat), all but the explorer. Left of ×; in the ⋯ panel as **🧹 cerrar ventanas** when the footer is narrow |
| × | Runs `/exit`. Once Claude Code has ended the terminal's screen is cleared and the command back to the session is written there and left on the clipboard (`claude --resume <id>`, after `cd <folder>; ` when 📍 or `/cd` moved the session to another folder than the terminal's); the shell's prompt comes below it, free. `hooks/leave.py` does it: this module cannot write once Claude Code has given the terminal back |
| `~\.claude\local-mods ⎇ main` | The session's folder, home as `~`, and its git branch, after ✕. A click on the branch opens the repository's page in the browser: of the remote the branch follows, of `origin`, or of any other, the first that has a page (GitHub, GitLab, Bitbucket, Azure or a server of one's own, by https or by ssh); the second click of a double click opens it no more, and with no page (no remote, a folder, a name of ssh's settings) a notice says so. The explorer is open beside the chat from the session's start, and a new conversation or a move to another folder (`/clear`, `/cd`, typed or by the `+` menu) opens it again on the session's folder. A click on the folder opens or closes it: the disks above, and the disk's tree open down to the session's folder, marked ●; a click selects a file or a folder, its row filled and ⋯ at its end, and a double click opens it: a file in the viewer, a folder open or closed, which one click on its ▸ or ▾ does too; the disks are tabs, the one shown filled, and one pressed shows its own tree; at the row's end, two icons alone, ⊟ and ↗, the last of which (Abrir con Explorer, or Abrir con Finder on a Mac) opens in the system's file manager the folder the path under the disks shows, where the person stands in the explorer: the row selected, a file's the folder it is in, and the session's folder while none is. Under the disks, the path: each folder from the disk down to the row selected, or to the session's folder while none is, the last one in bold; where they do not all fit, the disk, `…` and the last ones that do. A folder of the path pressed is gone to. A file, drawn yellow, opens on a double click in a popup in the middle of the screen with dark scroll bars (Quick Look on macOS): text and code (txt, sh, bat, ps1, ts, tsx, js, jsx, cjs, mjs, json, lock, ini, po, poe, d, .gitignore), selectable, with Copiar; md, html and svg drawn, with a switch to their source; pdf and pictures; xls, xlsx, doc and docx (the old formats through Excel or Word when installed); A presentation (pptx, ppt) opens as its slides and a Word document (docx, doc) as its pages, under the bar a PDF has (go to a page, zoom, fit the width, the whole page), with Texto beside them: on Windows the pages are PowerPoint's and Word's own where they are installed, and without them Edge prints the popup's own drawing of a .pptx or a .docx. A presentation's bar has `Run` (F5): it plays the slides one at a time, each whole over the entire screen; the arrows, Space, Enter, the page keys or a click go on and back, and Esc ends it. sound and video, played; sqlite and db databases as tables; .lnk and .url shortcuts with their target; yaml, logs, .bak, .tmp, LICENSE and dotfiles as text; crx, .DS_Store, .sys and other binaries described. Copiar and ✕ are on the popup's top and bottom lines, and ✥ at ✕'s left, held down with the mouse, carries the popup elsewhere to read what is behind it (opened again, it stands in the middle; the image popup and the rename and delete dialogs have it too, in one style); Copiar's text goes to the clipboard and into the prompt, on a line of its own. A picture, a sound or a video of this machine opened from the explorer has `‹` and `›` at each side of its title (and the keys ← and →): they show the one before or after it among the pictures, sounds and videos of its folder, all together, by name as the explorer lists them, going round past the last and the first, with no trip back to the explorer: one of the same kind in the same popup, one of another kind in a popup of its kind, which comes up over this one before this one closes; the one shown is the one marked green in the tree. A file a filter found goes through the others it found in its folder alone, not all the folder holds; one in a folder opened by hand, through all of them. At the left of the bottom line of the popup of a file of the explorer's, **Info** shows over the popup, in a dialog in the middle of the screen, what a file manager says of the file shown, a row each: its name (Nombre), when it was modified (Fecha de modificación), its kind (Tipo), its size (Tamaño) and its path (Path); **Copiar** puts them in the prompt, on lines of their own, and on the clipboard, `Nombre: a.png` a line; **Cerrar** closes it. Of another machine's file it is the file there, its path as the explorer writes it (`mac:/Users/ana/a.png`). A video or a sound of this machine opened from the explorer that the popup had to convert ("Convirtiéndolo para verlo…") takes the old one's place in its folder once converted: the converted one goes there as an .mp4 (a sound as an .m4a) of the same name and the old one to the Recycle Bin (the Trash on a Mac), where it can be got back, so it plays at once from then on; the explorer reads the folder again and marks the new one. A picture the system does not read (WebP, AVIF, HEIC) is converted by ffmpeg to a PNG and shown; opened from the explorer, a still one takes the old one's place the same way, as a .png (one that moves stays as it is). Where a file of the new name is another one, both stay. The popups' title and frame alone are in the popup's color; every other mark, label and button on them is light grey (Borrar's Sí, borrar stays red, and ✕ too). 🔗 puts the path in the prompt too, 📋 attaches the file to it as @path, and Under the path, one field, marked with a yellow magnifier; a press on the magnifier or anywhere on its line gives it the keys: it takes a path pasted (`D:\Excel\rand.xlsx`, quoted or not; one not absolute, as `src/app.ts`, is taken from the session's folder) and, on Enter, opens the tree down to it and marks it in yellow until the next press; anything with no folder separator that is not a disk (`D:`) is a filter's pattern (`*.pdf`, `a*.docx`; `*` is any text, `?` one character, the case does not matter, and a pattern with neither is a part of the name) and, on Enter, the folder the path's row shows is searched with all under it (the one selected, a file's the folder it is in, or the session's while none is; with the disk there, the whole disk, the session's folder and the person's own first), and the tree starts at that folder and holds only the files found, and the folders whose names match, under their folders, as they are found; the rule under it says how many of each (`boca: 3 archivos y 1 carpeta`), and that it still searches. A folder found shows closed; pressed, it opens there with all it holds, and the filter stays on. What of each name the pattern matched is drawn white and bold (`.pdf` for `*.pdf`). `*.imagenes`, `*.videos` and `*.audios` (`*.imagen`, `*.fotos`, `*.video`, `*.audio`, `*.musica` too, whatever the case or the accents) find every picture, video or sound by its extension, and no folder; the extension is what is marked, and a TypeScript declaration (`.d.mts`) is no video. Patterns join with `&&`, all of which a name must match, and `||`, either of which it may, `&&` first, as in a shell: `boca && *.videos || gol/` finds the videos with boca in their names and the folders named gol. `&&` and `||`, right after `⏎`, put themselves at the end of the field's text, a space at each side, and the field keeps the keys, its cursor at the end, for the next pattern; typed by hand they do the same. One name with `/` or `\` before or after it (`\videos`, `videos\`, `/videos`, `videos/`) filters folders instead, on Windows and on a Mac alike (`/videos` is not a path there): the tree holds the folders by that name, the rule counts them (`videos/: 3 carpetas`), what matched of each name is marked, and a folder found that holds no other one found, pressed, opens there with all it holds, the filter staying on. `⏎`, right after the field's text, searches for what the field holds, as Enter does: the one mark of the line that says so, with no word beside it. With a filter on, `×` at the line's end ends the search and brings the whole tree back. A filter shows 50,000 files at most, and leaves out every `node_modules` and `.git`, Windows' own folder, the Recycle Bin and, on a Mac, the system's folders and each person's Library. Another machine reached by ssh has a disk of its own after this machine's: `mac` and `windows`, when `~/.ssh/config` has a `Host` of that name (a machine with Windows holds its disks under its root, `windows:/C:/Users/ana`, and its filter, at that root, searches the system's disk) (or the names in `SPEEDY_REMOTES`, apart by commas), with paths written `mac:/Users/ana`. Its folders are read there, the filter searches the folder shown there, and a file pressed is copied to the temporary folder and shown; 📋 copies that copy and 🔗 the path as that machine writes it. ✏ renames its files and folders there and 🗑 sends them to that machine's Recycle Bin or Trash, where they can be got back, once the same dialogs asked. ssh must reach it without asking anything (a key, no password), and it needs Python (`python3`, or `python` on Windows); nothing is installed on it. A machine's disk opens down to its person's folder, marked and in the middle; one with Windows at its root, where its disks are. While the pointer is on a file's row, the row takes a yellow fill, and keeps it while it is the one selected. ⊟, at the end of the disks' row, collapses every disk: the session's stays open down to its folder, the others close to their first level, and the disk shown stays shown. The tools of a file or a folder are its menu, which opens inside the explorer, under the row (over it where the room under is short): with the right button on the row, with Ctrl and a click, or with a press on ⋯ at the end of the row selected. Its tools stand one under the other, each with what it does at its right; a press on one does it, and a press anywhere else closes the menu, as moving the tree does. While a dialog of the explorer is up (rename, delete, paste, new folder, info), the explorer holds still: no row fills under the pointer, none is selected or opened, no menu opens, and its header, its scroll bar and the wheel move nothing, so the one row filled is the one the popup is about; the dialog closed, it is as before. The viewer's popup does not hold it. There are two kinds of popup, one of each at a time: the one that sounds (a narration, a sound, a video) and the one that shows (a text, a page, a picture). Another of its kind takes its place, and one of the other kind leaves it: a file looked at does not stop what is sounding. A capture's preview is of neither kind: it takes no popup's place, and none takes its. 📋 puts the file or the folder on the clipboard, 🔗 its path, ✏ renames it and 🗑 asks ¿Borrar? and sends it to the Recycle Bin or the Trash, a folder with what it holds. Once it went, its row is gone, the tree stays where it was, and the folder that held it is the row selected, the one the path's row shows; renamed, the row selected is the file under its new name. 📥, right after 📋, pastes what 📋 took, a file or a folder: it is grey until 📋 took one, and 📋 and 📥 go one right after the other: any other tool of the explorer, or a control of the footer, lets go of what 📋 took. In a folder's menu (a file's has no 📥), it asks whether to copy or to move it there and, once chosen, whether for sure. With a filter on, a file pasted shows in the filter's tree when its name matches the pattern. Where its name is taken (the folder it is in, or another that has one of that name) it first says so and asks a new name, a free one offered (`informe (2).txt`, `fotos (2)`), name and extension apart for a file; into the folder it is in it is then copied alone, as moved there it would only be renamed. The tools stand in this order: 📁 crear carpeta, 📋 copiar, 📥 pegar carpeta, 🔗 copiar path, ✏ renombrar, 🗑 borrar, 📍 espacio de trabajo, ℹ info. A file's menu starts with 📂 abrir archivo, which opens it in the viewer as a double click on its name does; then 📋, 🔗, ✏, 🗑 and ℹ. ℹ, the last tool of every menu, a file's, a folder's or a disk's, on this machine or on another one reached by ssh, shows all that is known of it in a dialog in the middle of the screen, a row each: its name, kind, extension and MIME type, where it is and its whole path, its size (a folder's, all it holds, counted for three seconds at most: how many files and folders, and their bytes), the free space of its disk, when it was created, modified and last opened (each with how long ago), its attributes (hidden, read only, of the system...; on a Mac its permissions and owner too), a disk's name and file system; a picture's size in pixels, a sound's or a video's length, resolution, streams and bitrate (by ffmpeg), a sound's title, artist and album, and a text's lines, encoding and line ends. **Copiar** puts it all in the prompt, on lines of its own, and on the clipboard; **Cerrar** closes it. On another machine its first row is the machine's name. Nothing is written over, a folder does not go into itself, and what was moved is taken no more. 📥 goes across machines as well, copied or moved: what 📋 took on another machine comes here, what it took here goes there, and within that machine too (a folder with its files and folders, by tar over ssh; links are left out); not from one machine to another one. 📁, the first tool, makes a folder, on this machine or on another one reached by ssh: a dialog in the middle of the screen asks its name (the first free of `Nueva carpeta`, `Nueva carpeta (2)`…, all selected) and says where it goes, with **Crear** and **Cancelar**; it goes inside the folder of the row (a file's menu has no 📁). A name the system does not take, or one already there, is refused and nothing is written over; the folder it went into is read again and opened to show it. 📍 is on the folders of this machine alone: it opens the `+` menu for that folder, which says `Trabajar en:` and the folder and names the conversation after it. **Nueva conversación** takes the session there and starts a conversation (`/cd`, then `/clear` and `/rename`); **Seguir esta** takes this conversation there (`/cd`); **Cancelar** leaves everything as it was. Where `/cd` could not move, nothing is cleared, and the session's own folder opens nothing. A disk's root has the eight tools as well, to make a folder or paste into it; 📋, ✏ and 🗑 are grey there, and say why. A file's name pressed is green until its popup is up, and stays green while the popup shows it, as the file being looked at, until another press; the popup closed, the folder it is in is the row selected, and a filter stays on. A tool of the menu acts on one press. What 📋 and 🔗 put into the prompt (a file's mention, a path) goes there once: pressed again, they write nothing that is there already. The menu says what each tool does: Crear carpeta, Copiar archivo or Copiar carpeta, Copiar path, Renombrar and Borrar the file or the folder, Pegar archivo or Pegar carpeta for what 📋 took, Cambiar espacio de trabajo, Info del archivo, Info de la carpeta or Info del disco; a grey one says why (`Pegar: primero copiá algo`, `Borrar: no se hace con un disco`). The tree's scroll bar keeps its column at the right whether the tree fits its room or not, its track alone when it does: held by its thumb it takes the tree with it, and a press on its track brings the thumb there. Before the filter's ×, `‖` holds a search that runs, the tree keeping what it found, and `▸` lets it go on from where it was; with ⚙ → Ver labels the pointer on one of the header's icons shows its name (colapsar, Abrir con Explorer or Abrir con Finder, pausar or seguir, limpiar filtro); a search goes on up to 50,000 files. A folder's name is blue, and its row takes a blue fill under the pointer and while it is the one selected. Clicked again, the folder closes the explorer. It keeps its room before the controls ranked lowest, and goes only when even the ones always drawn would not fit |

Each `[Image #N]` in the draft is painted blue in the prompt, and gets a chip above it: a click opens
that image in the popup, with no menu. **Info**, at the left of the image popup's bottom line (a chip's, a capture's), shows over it that image's name (Nombre), date (Fecha de modificación), kind (Tipo), size (Tamaño) and path (Path), a row each; **Copiar** puts them in the prompt and on the clipboard.

Each menu (voices, microphones, models, audios, texts copied, settings) shows framed above the prompt; its icon, clicked again,
closes it, as its ✕ does.

## Reading aloud

- After every answer the narrator speaks it in the language picked in the voice menu.
- An answer in that language, up to 3000 characters, is read as it is: no model call, no tokens.
- Any other answer goes to Haiku first: translated in full when short, summarized when long.
- The text is cut in up to five parts: the first plays as soon as it is made while the rest are made.
- Reading an answer again reuses its audio for an hour: it starts at once.
- An answer that ends while another audio is being made, sounds or is paused does not cut it: it waits, and is
  read once that one ends or its popup is closed. Several wait in order. ⏸ on one being made skips it, and what
  is pressed by hand (⏵, a row of 📎, a voice's ▶) sounds at once, the ones waiting after it. A sound or a video
  opened from the explorer counts as one: the answers wait for its end, or for its popup to be closed.
- An answer that ends, or whose audio is ready, while you are elsewhere (another terminal, another tab, a browser,
  its terminal minimized) never sounds there: its popup waits in its own terminal, paused, and is there when you come back, for you to press
  play. Those after it are read once it ends or is closed. An answer that ends with you present takes the place of one
  that came late and nobody played; that one stays in 📎.
- A prompt of yours stops the narration and forgets the answers waiting, as 🔇, `/speedy stop` and 🧹 do. A
  background task's notification, another session's message or a scheduled prompt does not.
- A short text whose language cannot be told (a phrase of few words) is read as it is too, never sent to be translated.
- Every narration is kept in the history from the moment it starts, whole even when it is stopped halfway;
  the same text read again is kept once.
- The history is each project's own: the git repository the session works in (a worktree's is its repository's),
  else its folder. The last 10 of each are kept, in `speedy-code/audio/<the project's path and a sum of it>` under the app data,
  and agy in the same project shows the same ones. The audios kept before this, in `speedy-code/audio` itself,
  say no project: they stay on disk and are not listed.
- A session resumed from another folder goes back to its own: the mod keeps the folder of each session 📍 moved
  (or a `/cd` typed by hand moved), and `claude --resume <id>` typed in another folder's terminal is moved back
  there at the start, with the toast **esta conversación sigue en \<folder\>**. The folder is kept again as the
  session ends, under the id it leaves with: a **Nuevo Chat** started after a move got its id after it moved.
- 📎 has **≡ leer los últimos commits** after the rows that read: it shows the working folder's last 20
  commits instead of the audios, newest first, each with ▶, its subject, its short hash and its date;
  **‹ volver al historial** goes back. ▶ (or a press on the row) reads the whole message, subject then body, in
  the narrator's language: a commit written in another is translated first, a short subject included, and the
  reading is kept in the history.
  The reading is the message alone, with no remark about the language it was written in. ⚙ → Barra de
  Estado has **≡ Commits**, the language commits are read in: **Narrador** (the narrator's own, the default) or
  one of its languages, changed with **‹** and **›**. While a commit plays, the player shows its hash and
  subject as the title, and its arrows (or the keys ← →) read the commit after or before it in the list, going
  round past the ends; the title says **⏳ Preparando el audio…** while that one is made.
  Closing the popup while it waits cancels that reading (nothing more is made, the mark clears), and a commit
  already read in the session, in the same language, plays its kept audio again at once.
- A microphone picked in 🎙's menu while the dictation is on is used at once: the capture ends, writing what
  it heard, and starts again with the picked device.
- 📎 has three rows that read. **leer selección** reads whole the text selected with the mouse when 📎 was
  pressed, else the clipboard's; **leer portapapeles** reads whole what was last copied, by any means, as the
  clipboard holds it when pressed; **✦ resumir selección** tells what was selected (else the clipboard) in two
  to four sentences. Read whole means not told short: a text in the narrator's language is read as it is, one
  in another is translated whole, and past 8000 characters it is cut at the sentence end before. With
  ⚙ → Ver labels on, the pointer on a row shows what it does. From the press its sign is a yellow ⏸ while the text is read and its audio made, and its row in the history shows ⏸ while the audio is made; ⏸ pressed then ends it, and nothing more is made or played. Where there is the viewer's popup it is made
  whole first and plays there, with its bar, its speeds and Resumen, as an answer does. What it reads is in
  the history at once, and that row is the one playing (⏸ while it sounds, ⏵ paused); the rows that read
  stay ready for the next text. Clearing the history blanks them too, and passes over the text the clipboard
  and the selection held then.
- On Windows the popup a kept narration plays in and the footer follow each other: ⏸ on the footer or on the
  row pauses the popup, and a pause pressed in the popup shows on both.

**The voice menu:** eleven language tabs (Español, Inglés, Francés, Italiano, Portugués, Ruso, Chino,
Árabe, Hindi, Bengalí, Urdu), a switch between women's and men's voices, the voices in as many
columns as the width holds and paged so the menu always fits. Left of each voice, ▶ says a sample with it
("Hola, soy la voz de Jorge y seré tu narrador.", in the voice's language): no popup opens, nothing is kept in the
📎 history and the voice picked stays. ▶ is green; from the press until the sample ends, while it is made and
while it sounds, it is a yellow ⏸ that ends it. Once made, a sample is kept in `%LOCALAPPDATA%\speedy-code\voices`
(`~/Library/Application Support/speedy-code/voices` on macOS), shared with OpenCode's mod: the next ▶ of that
voice says it at once.

The clipboard's history (the two ▾ menus) is kept in `%LOCALAPPDATA%\speedy-code\clipboard` (`~/Library/Application Support/speedy-code/clipboard` on macOS), shared by every session of Claude Code and OpenCode with speedy-code, the last 15 texts and the last 12 images. A copy equal to one kept goes back to the top. A copy with text and an image (spreadsheet cells) is kept as text; files copied are not kept (an image copied with the file it was saved to, as the snipping tool copies it, is, and so is one `.gif` file), nor what a password manager marks as not for the history (`ExcludeClipboardContentFromMonitorProcessing`, `CanIncludeInClipboardHistory`; `org.nspasteboard.ConcealedType` on macOS).

A `.gif` file copied in the Explorer or Finder (one alone, up to 32 MB) is kept as it is, `images/<n>.gif`, so it still moves: on its card, and in the popup its chip opens. Claude Code itself takes a still PNG of its first frame, and that is what the model sees. Pasted from the history, the GIF's file goes on the clipboard beside that still. A browser's "Copy image" puts only a still on the clipboard, whatever the picture was: to keep the movement, save the picture ("Save image as…") and copy the file.

- On Windows `hooks/clipboard.py` watches the clipboard while a session is open, as Windows + V does: every text and image copied, in any program. One session's watcher writes the folder at a time; another one takes over when it ends, and one of a newer version takes it at once from an older one (a session not reloaded since an update). A copy the program that made it still holds (the snipping bar renders its image a moment later) is tried again for five seconds. What could not be kept, and why, goes to `watch.log` in the same folder: the kinds the clipboard held, never what it held. What is copied while no session is open is not seen.
- On macOS no watcher runs all the time: endpoint security (CrowdStrike Falcon on a company Mac) ends one. `hooks/clipboard.js` (`osascript -l JavaScript`) keeps, by the same rules, what 📥 and 🖼️ paste, a capture of 📸, what the clipboard holds as a ▼ opens or ⟳ is pressed, and, while a ▼ menu or the popup of images is open, each copy made meanwhile (it looks each second or so, and keeps a copy once, when the clipboard's change count moved). An image pasted from the history goes on the clipboard marked `org.nspasteboard.TransientType`, so it is not kept again.

The popups (the viewer, the player and its Resumen, the image, the dialogs of ✏ 🗑 📥 📁 ℹ) belong to the terminal they were opened from: they stand above its window and no other, open on its screen, and another program in front covers them. On Windows they are owned by the terminal's window, so they go and come back with it when it is minimized and restored; on macOS they hide while another program is in front and come back with the terminal. A terminal inside another program's window (herdr, VS Code) counts by that window, the one its session is in when the program has several. Where no terminal is found (over ssh, under tmux's server) they stay above every window, as before. Several sessions open at once, each in its terminal or its terminal's tab, keep their popups apart: a popup is seen, and sounds, only while the person is in the terminal it belongs to. Going to another terminal hides it and pauses what it plays; coming back shows it again, and what was sounding goes on. The terminal minimized, or on another virtual desktop (another space on macOS), does the same, and so does herdr's window closed for an answer that comes meanwhile: its popup waits, paused, until the window is open again. A program that is no terminal (a browser, an editor) in front leaves a sound that was already playing go on. The program tells which terminal has the focus as the terminal itself reports it; one that never reports it (an old terminal, tmux without `focus-events on`), or reports its tabs but not its window (herdr), is told by the popup itself, which sees whether its terminal's window is the one in front. At the right of its bottom line each popup says whose it is and the time: the program (`Claude Code`), the session's folder with its git branch as the footer has them, the terminal's name and the hour and minutes, by the system's clock: `Claude Code - ~\.claude\local-mods ⎇ main - Windows Terminal - 08:50`. Each part in its color: the program in orange, the folder in cyan and the branch in purple, as the footer has them, the terminal and the time in grey.

## A narrow terminal

Every label (⚙ → Ver labels), every name in the ⋯ panel and every menu's title has each word starting with a capital, but for the small words after the first (de, del, el, la, las, los, lo, y, o, en, con, a, al, por, para): **Repetir Audio**, **Compactar Chat**, **Copiar Selección**, **Pegar del Portapapeles**, **Historial de Textos**, **Historial de Imágenes**, **Historial de Audios** (📎), **Recargar Plugins** (🔄), **Enviar Prompt**, **Historial de Chats**, **Nuevo Chat**, **Corregir Prompt**. Each menu is titled as its control's label reads (📎 **Historial de Audios**, **Micrófono**, **Redes Sociales**, **Modo de Permisos**), and so is the popup of the images copied (**Historial de Imágenes**).

A dim bar `│` sets the footer's parts off: before the model, between the permission mode and the narrator, between the microphone and 🖋️, between + and 🔄, and between ✕ and the folder; each goes with the control after it. The footer keeps the tools (📸 📋 📥 🖼️ 🖋️ ⏎ 🗑️), the model, the voice and ✕; short of room, the model
goes short (`Opus ▾`) and then the voice (`🗣 ES ▾`); narrower still, the voice, 📸 and 🗑️, 🖼️, 📋 and 🖋️
give way, so ⋯ and ✕ are always on screen. What does not fit goes in this order: the
networks first, then the narrator's controls, the microphone, 🔄 and ⚙️; a ⋯ appears. Click ⋯ for a
panel above the prompt: the session (context, time, cost) and the limits, then the networks and the
controls left out, each named (`🔄 Recargar Plugins`), working as in the footer. ⋯ again, Esc or its ✕ closes it.
🗜️ beside the context runs `/compact`; 🗜️ is also always in the footer, whatever the context. In
narrow terminals the settings tabs stack their rows and the networks show the badge and user name.

## Model and effort

The footer shows the model in use and, beside it, the effort in force, in a traffic-light color:
`low` green, `medium` lime, `high` yellow, `xhigh` orange, `max` red. Both follow `/model` and
`/effort` typed in the terminal. Click either for the newest Claude model of each line (Fable, Opus,
Sonnet, Haiku), each with what it is for, and the effort levels. The menu's title says what
is in use (`Modelo de Claude (Opus 5.5 · medium)`); the model and effort in use are filled with
their color. Pick a model, an effort or both, then **Aplicar**: it runs `/model <id>` and then
`/effort <level>`, as if you typed them.

The menu's models are Anthropic's own list, not one written in the mod: an interactive session asks
`https://api.anthropic.com/v1/models` as it starts and every hour, and keeps of each line the model made
last, so a new model is in the menu with no new version of the mod. When the list has a model the menu did
not offer, a notice says so once: **speedy-code: hay modelos nuevos: Opus 5.6 · Sonnet 5.6. Están en el menú
del modelo.** It is a line by the prompt (`place: 'bar'`), for 20 seconds: it comes as the session starts,
and the floating box of the other toasts cuts a text this long. The request carries the session's own sign-in as a handle the engine gives
(`$.session.authorize()`): the mod never holds the credential, and the engine sends it to Anthropic alone.
With no sign-in of Anthropic's (another provider, a gateway) nothing is asked; with
`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` set the engine refuses the request; either way, or with no answer,
nothing is told and the menu is the last list kept (in the mod's store, under `models`); a first start has
the one written in the mod, and a start that got no answer asks once more a minute later. A model counts as
new once: the names offered at some time are kept (`modelsTold`), so one that leaves the list and comes back,
or comes under a dated id, is not told again; nor is one another window of Claude Code told meanwhile. A model in use that the menu lacks (an
older one of its line) is still named in the footer, as `Opus 5.5`.

## Icons

The footer, the menus and the status line have two icon sets: emojis, which every terminal has, and Nerd Fonts glyphs, one color each
and all the same width. A session starts with the glyphs whenever a Nerd Font is installed (for the user or
for all); with none, as last chosen. ⚙️ → **Barra de Estado** → **Usar Nerd Fonts** switches, and the row shows five
glyphs to tell whether the terminal draws them. The setup installs Symbols Nerd Font Mono in the user's
fonts; a terminal whose font is not a Nerd Font, and that does not fall back to the fonts installed,
needs a Nerd Font picked in its settings.

With **Ver labels** on (the default), the pointer on a footer control shows what it does just above it,
dark on yellow: `Copiar Selección`, `Pegar Imagen`, `Salir`, and over the folder and the branch `Abrir Explorador` (`Cerrar Explorador` while it is open) and `Abrir Repo`. ⚙️ → **Barra de Estado** → **Ocultar labels**
turns them off, and the choice is kept.

The same tab sets the terminal's font: **Fuente de la terminal** puts JetBrains Mono or Meslo (their
Nerd Fonts builds, so the icons are in them) at 8 to 16 points in Windows Terminal, macOS Terminal (while open),
Ghostty, kitty, the terminal of VS Code, Kiro, Cursor, Windsurf, Antigravity or Zed (their own settings, when TERM_PROGRAM says it runs there) and iTerm2 (a profile of its own, `speedy-code`, that the tab is put on and whose new windows open maximized; set it as the default for new tabs), by `setup/terminal_font.py`. A program in a terminal has no font of its own: the
terminal's settings change, and each file keeps a copy as it first was (`.speedy-font.bak`).
Warp, WezTerm, Alacritty and editors take the font, `JetBrainsMono NF` or `MesloLGS Nerd Font`, in
their own settings. The setup installs both, and ⚙️ → Instalación says whether they are there.

Claude Desktop (Claude's desktop app) has a terminal of its own, xterm.js inside the app: it takes no
terminal settings file, so the font above does not reach it, and its default font has no Nerd Fonts icons
(they show as empty boxes). In Claude Desktop: Settings → Appearance → **Code font family**: `JetBrainsMono NF`,
and the size in **Code font size**. ⚙️ → **Claude Code** says it, and a click on the name or on **Copiar**
copies it. speedy cannot set it: Desktop keeps it in its own storage.

In VS Code (and its forks) the window's zoom must be a whole level (`window.zoomLevel` 0, 1, 2…): at a fractional one the terminal places the clicks in the wrong cells, and the footer's controls do not answer or answer for their neighbor. A terminal opened before the zoom changed keeps the old measures: open a new one.

## Status line

The line and the footer are both drawn in the middle of the terminal's width.

```
claude:v2.1.329 » ⏱  1d 0h 36m │ in 2 out 712 caché 171.2k │ ctx: ▰▱▱▱ 17% 172.4k/1M │ 5hs ▱▱▱▱ 7% ↻ hoy 13:40 │ semana ▰▰▰▱ 86% ↻ hoy 13:40 │ Fable ▰▰▰▰ 93% ↻ mañana 13:00 │ v26.1121(1012)
```

- **claude:v…:** the version of Claude Code running the session, in Claude's orange; Ctrl+click
  (Cmd+click on macOS) opens its notes in the changelog. The model and the effort are the
  footer's, where a click changes them, and so are the folder and the branch.
- **⏱:** how long the session has run, in days, hours and minutes.
- **in / out / caché:** the tokens of the last request: new input, the answer, and input read from
  the prompt cache (cheap and fast).
- **ctx:** the share of the context window **used**, and the tokens it holds out of its size (`0/200k`
  before the first request). It turns yellow at 60% and red at 80%, where `⚠  compactar` asks for
  `/compact`.
- **5hs / semana:** the share of each usage limit used, and when it resets; Ctrl+click (Cmd+click
  on macOS) on the label opens the account's usage page. Every link is in Claude's orange. Yellow at 75%, red and
  `⚠` at 90%.
- **Fable (a model's own weekly limit):** the share used of the weekly limit a model has of its own, named
  by the model, whether or not that model is in use. The session's JSON does not carry it, so the line
  asks Anthropic for the account's usage as Claude Code's own `/usage` does, with the session's sign-in
  (the credentials file, or the keychain on macOS), apart from the line and at most every five minutes;
  the answer is kept in `~/.claude/speedy-code/usage.json`. The sign-in goes nowhere but to Anthropic.
- **vyy.mmdd(hhmm):** speedy-code's version, last: the moment of the newest commit of its two clones
  (this one and OpenCode's, `~/.config/opencode/plugins/speedy-code`), in Buenos Aires time, so Claude
  Code, OpenCode and agy show the same version, on Windows and on macOS alike once both are updated.
  The plugin writes it beside the levels when a session starts.
  It is asked of git every minute. Every hour the plugin also asks GitHub (a `git fetch`, which changes
  no file) whether main has commits the clone lacks: then a yellow `↓` follows the version until 🔄
  takes them.

In a narrow terminal it keeps what matters most, each part whole: the two versions always, then
the 5-hour limit, the weekly one, a model's own weekly limit, the context, the time and the tokens; the limits drop
their reset time before a part is left out. That priority is set in
⚙️ → Barra de Estado; a part keeps its place on the line whatever its priority.

The levels are the defaults; ⚙️ → Barra de Estado changes them. Crossing a red level also shows a
notice once.

## Dictation

Click 🎙️ and speak. It shows 🔵 for the half second the model takes to load, 🔴 while it listens.
The words go into the prompt as you say them, about a second behind your voice; a pause closes the
phrase. Click 🎙️ again to stop: what you were saying is still written. The model is NVIDIA's
Nemotron 3.5 ASR Streaming, the one Handy uses, run by transcribe-cpp on the CPU: the audio never
leaves the machine. ▾ picks the microphone; the choice is kept.

## Settings (⚙️)

- **Instalación:** checks what is in place and installs or repairs it with one button.
- **Barra de Estado:** switches speedy-code's status line on ("Usar barra speedy-code"); the one
  you had is kept and comes back with "Restaurar mi barra". It also sets the levels where
  the context and the limits turn yellow and red, with − and + in steps of 5, and the priority of
  each part where the width is short, with ▲ and ▼. "Restaurar los valores por defecto" brings
  the defaults back, the priority too. The same tab switches the icon set (emojis or Nerd Fonts),
  the controls' names over them (**Ver labels**) and the terminal's font.
- **Redes Sociales:** a user name per network (GitHub, LinkedIn, X, YouTube, Instagram, TikTok,
  Facebook, Twitch, Threads, Reddit, Gmail, Discord); + adds another account of a network and −
  removes an added one (a network always keeps its first). Click a user name to edit it, Enter keeps
  it. An added account left empty goes when the settings close. When the accounts do not fit, they
  go in pages (◀ 1/2 ▶).
- **Claude Code:** **🔧 Configuración de Claude Code** opens Claude Code's own `/config`, as 🔧 on the footer
  does (⚙️ → OpenCode and ⚙️ → agy open theirs). Then Claude Desktop's terminal: the font it needs for the
  icons (`JetBrainsMono NF`) and where Desktop sets it; a click on the name or on **Copiar** puts it on the
  clipboard. And the switch of Claude Code's experimental Code Mode (off unless switched on).
  On, it sets `env.CLAUDE_CODE_EXPERIMENTAL_CODE_MODE` to `"1"` in `~/.claude/settings.json`; off, it
  removes it. Claude Code reads it when it starts: the next session asks once whether to turn Code Mode
  on. In Code Mode Claude writes JavaScript that calls its tools instead of calling them one at a time;
  Claude in Chrome, computer use and Remote Control are off, and a session started in it resumes only
  with it on.

## Command

```text
/speedy          switch the narrator on or off
/speedy on|off
/speedy stop     stop the narration under way
/speedy leer     read the last answer again
/speedy voces    open the voice menu
```

## Antigravity CLI (agy)

The same bar, explorer and status line run around Google's Antigravity CLI: type `agy` in a new terminal
once the setup has run. See [agy/README.md](agy/README.md).

## Requirements

- Windows 10 or 11, with PowerShell 5.1 (it ships with Windows); or macOS.
- On macOS, 🖼️, ⏎ and pasting a kept image press keys through System Events: allow your terminal in
  System Settings → Privacy & Security → Accessibility. The explorer's files, a pasted image, a kept narration
  and the rename and delete dialogs open in popups drawn as the Windows ones (Python with pywebview, which the
  installer adds; without it, Quick Look and macOS's own dialogs, and narrations play with `afplay`). There
  an .xls has no preview and a .doc is read through `textutil`, and the history and image copies live in `~/Library/Application Support/speedy-code`.
- Office is not needed on Windows: with none, Office's old files are read by the readers the setup adds (`msdoc2docx`, `sharepoint-to-text`): a .doc with its headings, bold and tables, an .xls as its sheets, and of a .ppt the words of each slide, not its drawing. With Office they open through it, as before; `SPEEDY_NO_OFFICE=1` in the environment shows them as on a machine with none.
- The setup also looks for what the mod uses beside its own Python (`setup/extras.py`), and ⚙️ → Instalación shows each: ffmpeg, which on Windows it downloads when there is none (gyan.dev's release build, about 120 MB, into the mod's own folder; on macOS it only says how to get it); git; the other machines the explorer reaches by ssh, each tried; and on macOS the Accessibility permission, whose settings' pane it opens when the terminal does not have it.
- ⚙️ → Instalación has two buttons more: **Instalar sin dictado** installs all but the dictation's model (750 MB less; `SPEEDY_NO_DICTATION`), and **Desinstalar**, pressed twice, takes away what the setup put in the mod's own folder (the Python environment, the model and its own ffmpeg; `setup/uninstall.ps1`, `uninstall.sh`) and keeps the audios, images, history and settings, the fonts and uv.
- Another machine's disk in the explorer is reached by ssh (a `Host mac` or `Host windows` in `~/.ssh/config`, with a key that asks no password, and a Python there; `remote.py`). A connection cut at once, as on a network that falters, is tried again twice before the explorer says there is none. On a Mac, a folder that is that machine's disk mounted over the network (`/Volumes/share`) is left out of the disks: the disk shows once, under its machine.
- Internet for the voices: Edge synthesizes them, so each narration's text is sent to Microsoft.
- For 🖋️: a Groq API key in the user variable `GROQ_API_KEY` (on macOS, exported in `~/.zshrc`); the draft is sent to Groq.
- Everything else (uv, Python 3.12, edge-tts, transcribe-cpp, the dictation model) is installed by
  ⚙️ → Instalación, or by `setup/install.ps1` (Windows) or `setup/install.sh` (macOS), under `~/.claude/speedy-code`.
- The setup also sets Claude Code's own preferences the mod wants on every machine (`setup/claude_prefs.py`):
  `defaultToAgentsView: false` in `~/.claude.json`, so `claude` opens a normal session (`claude agents`
  still opens the agents view). Only those keys change; the file as it was is kept as `~/.claude.json.bak`.

## Privacy

What leaves the machine: each narration's text (Microsoft, for the voice), each answer narrated in
another language (Anthropic, Haiku), and the draft when 🖋️ is clicked (Groq). Dictation, settings and
social accounts stay on the machine.

## License

MIT
