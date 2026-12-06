# Changelog

## Unreleased

- File popup: the arrows ‹ › (and ← →) of a picture, a sound or a video opened from the explorer go through the pictures, sounds and videos of its folder all together, by name. One of the same kind shows in the same popup; one of another kind the popup hands to the mod (`next` and its path, from view_file.ps1 and view_file.py), which opens a popup of that kind for it, over this one, and closes this one once that one is up; meanwhile the arrows of this one do nothing more. The explorer marks the one shown, and when the last popup closes, its folder is the row selected.
- Explorer filter: `*.imagenes`, `*.videos` and `*.audios` (`*.imagen`, `*.fotos`, `*.video`, `*.audio`, `*.musica`; whatever the case or the accents) find every picture, video or sound by its extension, and no folder (find_files.py `kind_types`, the mods' `kindTypes`); the extension is what is marked. A TypeScript declaration (`.d.mts`) is no video.
- File popup: a sound of the explorer's that had to be converted to play takes its old file's place as an .m4a, as a video does as an .mp4. A picture Windows or macOS does not read (WebP, AVIF, HEIC; .jfif, .avif, .heic and .heif are pictures now) is converted by ffmpeg to a PNG and shown; opened from the explorer, a still one takes its old file's place as a .png, the old one to the Recycle Bin or the Trash (`replaced`). A sound whose channels have no layout said (TTA) converts now (`aformat` before AAC).
- Explorer: the file the popup shows is marked green, as from its press, instead of yellow; the popup closed, the mark goes and the folder the file is in is the row selected; a filter stays on.
- Explorer filter: a pattern with no `/` or `\` finds the folders whose names match too (find_files.py says them with `/` at their end); the rule counts both (`boca: 3 archivos y 1 carpeta`), and an empty search says `(nada coincide)`. A folder found, pressed, opens in the filter's tree with all it holds, instead of going to the whole tree; the filter stays on.
- OpenCode tests: the discovery test finds `opencode` in `~/.opencode/bin` or `~/.bun/bin` when the PATH lacks it (an ssh command reads no profile).
- File popup on Windows: a converted sound or video left in the temporary folder by a popup that was ended (another one opened in its place) is removed at the next conversion.
- File popup: a video of the explorer's that had to be converted to play takes its old file's place once converted: the .mp4 made goes into its folder under the same name, the old one to the Recycle Bin or the Trash (`replaced` and both paths, read by the mod to re-read the folder and mark the new one). Not where an .mp4 of that name is another file; not for a copy of another machine's file.
- File popup: a picture, a sound or a video of this machine opened from the explorer has ‹ and › at each side of its title (and the keys ← and →) to the one before or after it of its kind in its folder, by name, round past the ends, in the same popup; the explorer marks the one shown (`viewing` and its path, from view_file.ps1 and view_file.py with `SPEEDY_SIBLINGS=1`).
- Popups: the title and the frame alone are in the popup's color; the other marks, labels and buttons (✥, Copiar, Guardar, the view switch, the player's controls, Resumen, ⟳ Recargar Imágenes, the dialogs' actions) are light grey. Borrar's **Sí, borrar** and ✕ stay red.
- Popup of the images copied: ⟳ reads **⟳ Recargar Imágenes**, named as **🗑️ Borrar Historial** beside it; the menus' 🗑️ say **Borrar Historial** too.
- Explorer filter: one name with `/` or `\` before or after it (`\videos`, `videos\`, `/videos`, `videos/`) filters folders, not files, on Windows and on a Mac (`/videos` is no longer a path to go to); the rule counts carpetas, and a folder found, pressed, is gone to in the whole tree. On another machine's disk too.
- Labels and titles: the small words after the first stay in small letters (de, del, el, la, las, los, lo, y, o, en, con, a, al, por, para): **Pegar del Portapapeles**, **Historial de Textos**. 📎 is **Historial de Audios**, 🔄 **Recargar Plugins**. Every menu's title reads as its control's label (**Micrófono**, **Redes Sociales**, **Modo de Permisos**), and the popup of the images copied is titled **Historial de Imágenes**.
- Labels (⚙ → Ver labels) and the ⋯ panel: every word starts with a capital. Renamed: ⏵ **Repetir Audio**, 🗜️ **Compactar Chat**, 📋 **Copiar Selección**, 📥 **Pegar Del Portapapeles**, ▾ beside 📥 **Historial De Textos**, ▾ beside 🖼️ **Historial De Imágenes** (their menus' titles too).
- Footer: after 🖋️ come ⏎, ☰, 🗜️ and +, in that order (🗜️ moved there from beside the mode). Renamed: ☰ **Historial de Chats**, + **Nuevo Chat**, ⏎ **Enviar prompt**, 🖋️ **Corregir Prompt**.
- 📎 menu: a row that reads shows a yellow ⏸ from the press, while the text is read and its audio made, and so does its row in the history while its audio is made; ⏸ pressed then ends it and nothing more is made or played.
- 📎 menu: three rows that read, **leer selección** (the selection, else the clipboard), **leer portapapeles** and **✦ resumir selección**. The two that read do it whole: no summary of a long text, a translation whole of one in another language, cut at 8000 characters. With Ver labels on, the pointer on a row says what it does.
- Voice menu: ▶ is green, and a yellow ⏸ from the press until the sample ends, which ends it. A sample once made is kept in `speedy-code/voices` under the app data (`NARRATOR_KEEP_IN` in speak.ps1 and speak.py), shared by both mods: the next ▶ of that voice says it at once.
- Footer: a dim bar `│` between 🗜️ and the narrator, between the microphone and 🖋️, between ☰ and 🔄, and between ✕ and the folder, as the one before the model; each goes with the control after it.
- Voice menu: ▶ left of each voice says a sample with it ("Hola, soy la voz de Jorge y seré tu narrador.", in the voice's language, as a narrator or a narradora): no popup, nothing kept in the history, the voice picked unchanged; green while it sounds.
- Footer: 📸 is the first of the tools, at the left of 📋, instead of beside 🗑️.
- Footer: the ▾ beside 📥, 🖼️ and 🎙️ sits right after its icon, as Windows Terminal draws + ▾, instead of a ▼ a cell apart; with Nerd Fonts it is the thin chevron (U+EAB4).
- Footer: while 📸 waits for the capture, no name (`capturando…`) is drawn over its ⏳: on macOS the pointer stays on the button while the area is marked, and the name was taken in the capture.
- Popups: their signature on the bottom line is drawn in colors, the program in orange, the folder and the branch as the footer has them (cyan, purple), the terminal and the time in grey; on Windows and in the macOS pages. Explorer: a file's menu starts with 📂 Abrir archivo, which opens it in the viewer as a double click does.
- Footer: the popup of images copied opens at once (about 0.2 s instead of 2): one is started ahead, unseen, and ▾ wakes it through a wake file (`SPEEDY_STANDBY`) that says the boxes to check and its signature; a second ▾ while it comes up does nothing. 🧹, left of ×, closes every popup and panel but the explorer (in the ⋯ panel as 🧹 cerrar ventanas). The mode menu says just YOLO. The Audios menu says 🗑️ borrar historial, as the others do.
- Footer: 📸 with the popup of images copied up opens no preview of its own: the capture comes into the popup as its newest card. With the popup closed, the preview opens as before. On macOS the menus and the popup with no copies say to copy one with them open. A box checked where no terminal was found pastes the image as a card pressed does. Clipboard: the history is held (`history.lock`, the same in `clipboard.py` and `clipboard.js`) while a copy is kept, cleared or forgotten, so two of them at once no longer undo each other; an image is turned into pixels after the clipboard is let go; the popup reads only the images of `history.json`. The watcher is version 4.
- Footer: on macOS, while a ▼ menu of copies or the popup of images is open, each copy made meanwhile is kept by clipboard.js (once, by the clipboard's change count); an image pasted from the history goes on the clipboard marked TransientType and is not kept again. The settings rows wrap inside a narrow panel; the ▼ of the copies and the microphone is larger, with a wider target; the popup of images has bigger boxes and 🗑, and a colored number; ⟳ no longer covers Borrar historial. OpenCode's copy button copies the text selected on the screen.
- Footer: a box unchecked in the popup of images copied takes that image out of the prompt (its `[Image #N]`, and its mark in OpenCode); the popup opens with the boxes of the images still in the prompt checked. An image pasted from the history goes on the clipboard marked not for monitors, so it is not kept again: the popup no longer redraws its cards, nor drops the box just checked, at each paste.
- Footer: each card of the popup of images copied has a box and a 🗑️. A box checked pastes that image and leaves the popup up (it hands the keys back to the terminal first), so several images go to the prompt one after another; 🗑️ forgets that image and its file (`clipboard.py forget`, `clipboard.js forget`).
- Footer: the popup of images copied follows the history by itself: an image copied, or a capture of 📸, while it is up comes in within a second, with no press of ⟳; a capture's preview opened over it stays in front.
- Footer: the ▾ menu of texts copied is a grid: number, time and lines first, the text last, so a sign the terminal draws wider than counted (⏎ in Windows Terminal) no longer moves the columns of its row.
- Footer: the popup of images copied has 🗑️ before **Borrar historial** and ⟳ beside it, which reads the history again: an image copied while the popup is up comes in, and the popup grows to its rows.
- Clipboard: an image copied with the file it was saved to is kept: the snipping tool puts both on the clipboard, and the watcher took it for files copied and left it out. Files copied alone are still not kept. The watcher is version 3, so it takes the folder from the one before.
- Footer: the popup of ▾ beside 🖼️ shows the last 12 images copied in 3 columns of 4 rows; the history keeps 12 images (and 15 texts).
- Footer: 👁️ and its menu of the images pasted are gone; the images copied are seen and pasted from ▾ beside 🖼️. The chips above the prompt still open their image.
- Footer: the ▾ menu of texts copied keeps its columns with emoji and wide letters in a text: each is counted as wide as the terminal draws it, and what takes no cell goes.
- Footer: ▾ beside 🖼️ shows the images copied in a popup, as Windows + V does: a card each with the picture itself, sharp, its number, time and size; a card pressed pastes it, and **Borrar historial** forgets them. `copies.ps1` draws it on Windows, `copies.py` and `copies.html` on macOS; the menu of previews in the terminal's cells is left for a Mac with no pywebview.
- Clipboard: a watcher of a newer version takes the folder from an older one, of any session: a session left open from before an update no longer keeps the new watcher waiting behind its old one (the images of the snipping bar were lost that way). `watch.owner` says the version.
- Footer: the ▾ menus of copies read in columns: numbers of two digits (01 to 15), every text cut with … where its row ends, and its lines and time in a column of their own. The previews of the images are twice as large (16 cells by 10 rows at most) and each of their pixels blends the part of the image it stands for.
- Footer: the ▾ menus of copies have **🗑️ borrar historial**, which forgets their texts or their images. On Windows a copy the program that made it still holds (the snipping bar renders its image a moment later) is tried again for five seconds instead of being lost, a blank text beside an image no longer hides the image, and what could not be kept goes to `watch.log` (the kinds the clipboard held, never what it held). On macOS nothing watches the clipboard (endpoint security ends a program that does): `hooks/clipboard.js` keeps what 📥 and 🖼️ paste.
- Footer: ▾ beside 📥 and beside 🖼️, as the microphone has its own. They open the last 15 texts and the last 15 images copied to the clipboard, kept by `hooks/clipboard.py` as Windows + V keeps them, on Windows and macOS, while a session of Claude Code or OpenCode is open; the images as small previews in the terminal's cells. A press pastes the one picked as 📥 and 🖼️ paste.
- Footer: each capture keeps its own preview. 📸 again closes none: the new one opens a step aside from the last (on Windows; on macOS over it), and all of them stay on the screen until each is closed by hand. A capture is kept in a file of its own, which goes as its preview closes.
- Popups: each one signs itself at the right of its bottom line: the program it belongs to (`Claude Code`; `OpenCode` in the port), the session's folder with its git branch, the terminal's name and the time, hours and minutes, kept right as they go by. The terminal's name is no longer at the left of the top line.
- Footer: 📸 pastes in the terminal it was pressed in and no other (the window in front a second later could take the keys), and two presses in a row start one capture. A conversation taken up from `/resume`'s own list shows the explorer again.
- Cleaning: what nothing reached is gone: the two side panels the voices' and the microphones' menus were once drawn in, the lists of what the viewer opened (it opens every file), two widths of the footer, the viewer's `SPEEDY_VIEW` switch and the popups' `SPEEDY_TERMINAL_PID`.
- Footer: 📸, at the left of 🗑️, takes a capture of the screen with the system's own tool (Windows' snipping bar by `hooks/shot.ps1`, macOS' `screencapture`): you go to the screen you want and mark what to take. The image is left on the clipboard, pasted in the prompt as 🖼️ pastes one, and shown in the image popup, where **Guardar** saves it as a PNG in `Pictures\speedy-code` and says where. Escape takes nothing, and the terminal gets the keys back.
- `claude plugin validate` passes with no warning of the mod's code: the four values of the state it lacked are in the contract (`clips`, `clipNow`, `pastedImages`, `draftIds`), and the module and its tests type-check against this Claude Code.
- Another conversation keeps what was chosen: after `/clear`, the footer's `+` or a conversation taken up again (`/resume`, ☰) the footer went back to the emojis and the narrator to off, with the default voice. Claude Code goes on under another session, whose state starts empty, and tells the mod of no start: the choices are laid on it again, noticed by the session's id.
- Explorer: `⏎`, right after the field's text, searches for what the field holds, as Enter does. It stands where the engine drew `⏎ buscar` while the field had the keys: that word is gone, and the line has the one `⏎`, which takes a press.
- Audio menu: a row's text takes the press as its ▶ does, the selection's too: the whole row plays, pauses and goes on.
- Explorer: the field's magnifier is yellow, and a press on it or anywhere on the field's line gives the field the keys; it took a press on its text alone. In Claude Code the magnifier asks the prompt for the keys, which a prompt with text in it keeps: then a toast says to press on the field.
- Explorer: after 🗑 the folder that held what went is the row selected, and the one the path's row shows; after ✏, the file under its new name. The path's row kept the path that was gone, and no row was selected. The tree stays where it was.
- Explorer: a file in the root of a disk of Windows seen from another machine (`pc:/D:`) is gone from the tree once sent to the trash, and shows its new name once renamed. That root was read again under a name the tree does not use, so the row stayed as it was.
- Viewer: a file looked at no longer closes what is sounding. The popup that sounds (a narration, a sound, a video) and the one that shows (a text, a page, a picture) are two kinds, one of each at a time: another of its kind takes its place, and one of the other kind leaves it. Any file shown closed the popup of a sound.
- Explorer: ↗ is named by the system's own file manager, Abrir con Explorer or Abrir con Finder, and opens in it the folder the path's row shows: the row selected, a file's the folder it is in, the session's folder while none is. It opened the session's folder always.
- Explorer: with a filter on, what of each file's name the pattern matched is drawn white and bold: the pattern's own letters, not what `*` and `?` stood for.
- Explorer: its header, made over. The disks are tabs, the one shown filled. Under them, the path: each folder from the disk down to the row selected, or to the session's folder, and one pressed is gone to (`crumbs.tsx`). One field in place of two: a path is gone to, anything else filters. `‖` and `×` stand at the field's right only while a filter is on, and they, ⊟ and ↗ are icons alone, each with its name under the pointer (⚙ → Ver labels).
- Explorer: while a dialog of its own is up (rename, delete, paste, new folder), the explorer holds still: no row fills under the pointer, none is selected or opened, and its header, its scroll bar and the wheel move nothing. The one row filled is the one the dialog is about. The viewer's popup does not hold it.
- Explorer: a click selects a file or a folder, and a double click opens it: a file in the viewer, a folder open or closed, which one click on its ▸ or ▾ does too. A row's tools are a menu inside the explorer, one under the other, each with what it does at its right: the right button on the row, Ctrl and a click, or ⋯ at the end of the row selected open it; a press on a tool does it, a grey one says why, and a press anywhere else closes it. The seven icons at each row's right, and their labels, are gone.
- Explorer: the whole tree is drawn by one surface module (`tree.tsx`) in place of eight for each row shown (a name and seven tools), so it moves and its names change with nothing mounted or let go: in a terminal of 190 by 45, 30 wheel steps sent in 0.3 s are all drawn 0.05 s after the last one, where it took 0.28 s; a row's name has the whole width.
- Explorer: the scroll bar keeps its column whether the tree fits its room or not, its track alone when it does, so the rows are one width and the bar is not taken away and put back as folders open. A thumb whose release was lost (the button let go outside the window) is let go at the next move, where it stayed held and the tree no longer moved; held while the room gets shorter, it keeps within the bar.
- Setup: **Instalar sin dictado** installs all but the dictation's model (`SPEEDY_NO_DICTATION`), and **Desinstalar**, asked twice, removes what the setup installed in the mod's own folder (`setup/uninstall.ps1`, `uninstall.sh`): the Python environment, the model and its own ffmpeg; what is the person's stays.
- Setup: four steps more, checked by `setup/extras.py` and shown in ⚙️ → Instalación: ffmpeg (downloaded on Windows when there is none, into the mod's own folder, where the viewer looks for it too), git, the other machines reached by ssh, and macOS's Accessibility permission.
- Explorer, macOS: a folder that is another machine's disk mounted over the network (`/Volumes/share`, by smb, afp, nfs or webdav; `remote.py mounts`) is left out of the disks where a machine is reached by ssh: that disk is shown once, under its machine. With no machine by ssh it stays.
- Explorer: another machine's disk over a network that falters: a connection cut at once (reset, refused, a name not found for a moment) is tried again, twice, before the explorer says there is none; a machine that does not answer in its whole time is not waited for again.
- Viewer, Windows: Office's old files open with no Office installed, by readers the setup adds (`msdoc2docx`, `sharepoint-to-text`; `legacy_office.py`): a .doc as its pages with its headings, bold and tables, an .xls as its sheets, and a .ppt as slides of its words alone. With Office they open through it as before; `SPEEDY_NO_OFFICE=1` shows them as on a machine with none.
- Viewer: more kinds of sound and video open in the player on both systems (FLV, OGV, MTS, VOB, ASF, RM, AC3, DTS, AMR, APE, WavPack and others): what the system does not play by itself, ffmpeg makes again as one it does.
- Viewer, Windows: the same there: a video or a sound Windows does not play as it is, as AV1 with no decoder for it, is made again by ffmpeg, when there is one, and plays.
- Viewer, macOS: a video or a sound macOS does not play as it is (AV1 on a Mac with no decoder for it, VP9) is made again as H.264 by ffmpeg, when there is one, and plays; with none, the popup says ffmpeg is what is missing.
- Viewer, Windows: a sound is played by Windows' newer player (Windows.Media.Playback), which takes a new speed at once, from where it stands; the one before went silent for a second or two.
- Viewer: a sound's and a video's popup has a switch for the speed, x0.5 x0.75 x1 x1.25 x1.5 x2: after a sound's size, and in a video's bar.
- Narration: with the narrator on, an answer's narration is made whole first (`NARRATOR_ONLY_MAKE`) and then played in the viewer's popup, where there is one; a selection read is spoken as before.
- Explorer: 📥 goes across machines, copied or moved: from another machine here, from here to it, and within it, a folder too (`remote.py pull | push | paste`, by tar over ssh).
- Explorer: the filter's search is held and let go (`‖ pausar` / `▸ seguir`) in place of stopped, by a file `find_files.py` reads (`SPEEDY_PAUSE`); it finds up to 50,000 files, no longer 1,000.
- Explorer: a file pressed is green until its popup is up, then stays marked until another press.
- Explorer: `‖ pausar`, beside the filter's ×, stops a search that still runs; the tree keeps the files found.
- Explorer: a disk's root has the five tools too, to paste into it and to copy its path; 📋, ✏ and 🗑 are grey there.
- Explorer: a file's name pressed is green for a second.
- Explorer: a file 📋 took on another machine is pasted on this one (fetched, then copied; never moved).
- Explorer: 📥, a fifth tool on each row, pastes what 📋 took last: grey until a file or a folder was taken, then it asks whether to copy or to move it into the row's folder, and whether for sure (`paste.py`; a third mode of the dialog). Nothing is written over.
- Explorer: another machine's disk opens at its person's folder, marked and in the middle; one with Windows at its root.
- Explorer: a machine with Windows reached by ssh has a disk too (`windows`, when `~/.ssh/config` has a `Host windows`): its disks under its root, `windows:/C:/Users/ana`; its Python is `python` where there is no `python3`. A file is fetched by the machine's Python, no longer by `cat`.
- Explorer: the scroll bar moves the tree at a pace, so a terminal that reports pixels does not flood it.
- Explorer: the scroll bar stands an empty cell away from the tree's tools, on a dark track; held, its thumb follows the pointer at once and each row is asked for once, so it no longer lags on terminals that report pixels (iTerm2, Ghostty, kitty, WezTerm).
- Explorer: another machine's disk is reached by the first ssh program that connects: on Windows, Git's when Windows' own refuses `~/.ssh/config` ("Bad owner or permissions"), which left the disk at `(sin conexión por ssh)`.
- Explorer: another machine reached by ssh has a disk after this machine's (`mac`, when `~/.ssh/config` has a `Host mac`, or the names in `SPEEDY_REMOTES`): its folders, its files in the viewer (fetched to the temporary folder) and the filter over its disk, by `remote.py`. Nothing is installed on that machine; ✏ and 🗑 are not for its files.
- Viewer: a presentation's bar has `Run` (F5), on Windows and macOS: the slides played one at a time, each whole over the entire screen. The arrows, Space, Enter, the page keys or a click go on and back; Esc ends it.
- Explorer: the filter leaves every `node_modules` and `.git` unread.
- Explorer: a filter under the field for a path. A pattern (`*.pdf`, `a*.docx`), Enter, and the disk shown is searched (`find_files.py`, the session's folder first): the tree holds only the files found, under their folders. `× limpiar` brings the whole tree back.
- Windows: a presentation (pptx, ppt) opens as its slides and a Word document (docx, doc) as its pages, under the bar a PDF has, as on macOS. PowerPoint or Word writes the pages where installed; without them Edge prints the popup's own drawing of a .pptx or a .docx (`office_pages.py`). A notice stands in the middle of the screen while the pages are got ready.
- macOS: a file of the explorer opens in a popup drawn as the Windows one (`view_file.py`), in place of Quick Look: text and code with Copiar and Formateado, Markdown, HTML and SVG with their Preview, a PDF's pages and text, spreadsheets, Word documents, SQLite databases, zip listings, audio and video. A kept narration plays in it, as on Windows.
- macOS: a presentation (pptx) opens as its slides, and a Word document (docx, doc) as its pages on paper, both under the bar a PDF has: go to a page, zoom, fit the width, the whole page. An old .ppt or .xls opens in Quick Look.
- Explorer: the scroll bar's thumb is held and moved with the mouse; a press on its track brings it there.
- Explorer: a scroll bar at the tree's right when it is taller than its room.
- Status line on macOS: the model's weekly share is read again when `~/.claude/.credentials.json` holds no sign-in of Claude's (the keychain is asked).
- macOS: the rename and delete dialogs and the pasted image's popup are drawn as the Windows ones (`dialog.py`, `view.py`: an HTML page in a window by pywebview, which `install.sh` adds). Without pywebview they stay macOS's own dialog and Quick Look. Windows is unchanged.

- Docs: in VS Code the window's zoom must be a whole level, or the footer's clicks land on the wrong cells.
- Status line: the version closes the line, named (`claude:v2.1.329`).
- Terminal font: in an editor's terminal (VS Code, Kiro, Cursor, Windsurf) the editor's `terminal.integrated.fontFamily` and `fontSize` are set, and nothing else; there the Nerd Fonts glyphs showed as squares. Terminal's and iTerm2's window fills the screen again over three seconds, larger font or smaller.
- Terminal font on macOS: only the terminal the session runs in is changed (Terminal, iTerm2 or Ghostty, by TERM_PROGRAM), and Terminal's open tabs too; Terminal's and iTerm2's window, shrunk by a smaller font, fills the screen again.
- Status line: no model nor effort, which the footer shows and changes.
- Footer: the 📎, 👁 and ☰ menus open at once and fill as what they list is read; they waited for PowerShell or Python, seconds on a busy Windows machine. The narrations kept are read from their folder with no program run.
- Terminal font: iTerm2, by a dynamic profile of its own (`speedy-code`) the tab is put on.
- Status line: drawn by `statusline.py` on Windows too, asked for every 5 seconds. The PowerShell script took seconds to start on a busy machine and was asked for every second, so with a few sessions open the line never showed. On macOS the glyphs' gap was written as an octal escape and printed a stray `2`: it is the en space meant.
- Footer: the permission mode in force beside the voice, with a menu that explains each mode and changes to it. No call tells a mod the mode nor sets it: it is put together from the settings, the mode the line under the prompt names as it is left and what a prompt sent says, and it is changed by pressing shift+tab.
- Footer: **☰** after + opens the conversations kept for the session's folder, newest first (the name given by `/rename`, else Claude Code's own title, else what was first asked); a click goes back to one, as `/resume`. `hooks/sessions.py` reads them.
- Footer: the social accounts are one control, **Redes sociales ▾**, whose menu lists them (badge, network, user name); a click opens the profile. The footer no longer holds a button per account.
- Footer: **+** asks the new conversation's name first, then runs `/clear` and, with a name, `/rename`.
- Settings: a second font for the terminal, Meslo (MesloLGS Nerd Font), beside JetBrains Mono; the setup installs both, and ⚙️ → Instalación checks them (**Fuentes de texto**). The settings of ⚙️ → Barra de estado are a table: a name, what is in use, and what changes it.
- Settings: ⚙️ → Barra de estado → **Fuente de la terminal** sets the terminal's font to JetBrains Mono (the Nerd Fonts build, so the icons are in it) at 8 to 16 points. A program in a terminal has no font of its own, so `setup/terminal_font.py` installs the font for the user and changes the terminal's settings: Windows Terminal, macOS Terminal (while open), Ghostty and kitty; each file keeps a copy as it first was (`.speedy-font.bak`). Other terminals take the font in their own settings.
- Icons: each glyph is followed by a cell of its own, in its color, since a terminal draws a glyph wider than its cell: no icon glued to its text or shown in two colors.
- Icons: with Nerd Fonts the menus and the status line are drawn in glyphs too, not the footer alone: the checks, warnings, play and pause of every menu, and the status line's folder, branch, model, clock and reset signs (the mod writes the icon set to `levels.json`, which both status line scripts read). The exit and the close mark are Codicons' thin `close`, `/compact` is two arrows meeting, and the blank after a glyph is a no-break space in the glyph's color, so a glyph drawn wider than its cell shows one color.
- Icons: a second icon set, Nerd Fonts glyphs, beside the emojis. ⚙️ → Barra de estado → **Usar Nerd Fonts** draws the footer and the ⋯ panel with Font Awesome glyphs, one color each and as wide as the emoji they replace; the row shows five glyphs to tell whether the terminal draws them. The setup has a `font` step (`setup/nerd_font.py`) that installs Symbols Nerd Font Mono in the user's own fonts, with no administrator rights. The menus keep their emojis.
- Footer and menus: the exit and the menus' close mark are `×`, in every font, one cell and one color.
- Footer and menus: the exit and the menus' close mark are `╳`, a box-drawing character the terminal draws itself in one color; `✕` came from a fallback font on Windows and showed two tones.
- Footer and status line: both are drawn in the middle of the terminal's width. Claude Code sets the footer against the right edge, so a blank as wide as the room left before it follows it; the status line starts with its blanks after a reset code, since Claude Code strips the ones a line starts with.
- Footer: after ✕, the version, `v:yy.mmdd-(hhmm)`: the moment of the clone's last commit in Buenos Aires time (UTC-3), asked of git once. It is the first thing to go when the row is short, and is not drawn where the mod is not a git clone.
- Footer: + beside ⏎ runs `/clear`, a new conversation in the same terminal with its context empty.
- Setup: a last step sets `defaultToAgentsView: false` in `~/.claude.json` (`setup/claude_prefs.py`), so `claude` opens a normal session; only that key changes, and the file as it was is kept as `~/.claude.json.bak`.
- Install from a clone on macOS: `install.sh` at the root, as `install.ps1` on Windows. The README says step by step how a person or an AI agent installs and updates it on either system.
- Voice: a narration part whose connection to Edge stalls is dropped after 12 seconds and asked again, up to three times; before, the narration went silent after its first part.
- macOS setup: Python verifies HTTPS with the macOS keychain (truststore, loaded by a `.pth` file, since Homebrew's Python hides an environment's `sitecustomize.py`); a network that inspects HTTPS no longer leaves the Edge voices failing. The voices step shows the real error when it fails.
- Microphone menu: the system's default is named after the system running (Windows or macOS).
- Models: Fable 5.2 replaces Fable 5.1 in the model menu.
- Social networks: a fresh install comes with the author's profiles filled in; anyone else writes theirs over them in ⚙️ → Redes sociales. Names saved before are kept as they are.
- macOS: the mod runs on macOS beside Windows, whose commands and scripts stay as they were. The clipboard goes through `pbpaste` and `osascript`, 🖼️/⏎ press Ctrl+V and Return through System Events (the terminal needs the Accessibility permission), links open with `open`, images in Quick Look, and narrations and kept clips play with `afplay` (`speak.py`, `play.py`), paused and resumed as on Windows. The status line is `statusline.py`, drawing the same line as `statusline.ps1`; ⚙️ → Instalación runs `setup/install.sh`; dictation lists Core Audio's microphones. History and image copies live in `~/Library/Application Support/speedy-code`.
- Footer: the model shows without ◆, after a │ that sets it apart from the tools; the gaps after the networks' │ and after the voice are one cell, like the rest.
- Image history of the mod's own: each pasted image is copied to `%LOCALAPPDATA%\speedy-code\images`,
  the newest 15 kept. 🗑️ clears those copies only, never Claude Code's files, and they are not copied
  again. Each row of the 👁️ menu has 🖼️, which pastes that image into the prompt again.
- The draft's `[Image #N]` are painted blue in the prompt, and each has a chip above it that opens the
  image in the popup straight away.
- Images: 👁️ in the footer lists the last 15 `[Image #N]` pasted in this session, newest first, and
  follows new pastes while it is open. A click opens the picture in a popup centered on the screen,
  in its own proportions (up to 80% of the screen, never enlarged), framed by a blue line and a black
  one. Its ✕ or Esc closes the picture and leaves the menu open; closing the menu closes the picture.
  Every folder Claude Code keeps the session's images in is read each time, so a session that changed
  folder still finds them all. 🗑️ deletes the session's images from disk, keeping those the prompt not
  yet sent still names, which Claude Code attaches when it is sent.
- Audio history: stopping a kept narration now ends its sound at once (play.ps1 wakes the mod ten
  times a second, as speak.ps1 does).
- Audio history: every narration is kept as an MP3 in `%LOCALAPPDATA%\speedy-code\audio`, named
  `<description>-yy-mm-dd_hh-mm-ss.mp3`; the newest 10 are kept. 📎 opens the menu: "leer selección"
  first, then the narrations newest first, each with ▶ to play it, and 🗑️ clears them from disk. The
  parts are joined in the background, after playback ends, so no sound waits for it. Beside each MP3
  there is a `.txt` with the text narrated; both go when the history is cleared, or when they pass
  the newest 10. Dictation is not kept, and saying the same text again keeps no second copy.
- Narrow terminals: the footer and the status line fit the width. Short of room, the model and
  the voice go short first, then some tools give way; ⋯ opens the rest with the figures. The
  status line keeps the parts by the priority set in ⚙️ → Barra de estado, and it no longer
  overflows.
- 🗜️ in the footer and in the ⋯ panel runs `/compact`.
- Settings: short tab names, plain status line words, and menus whose chosen option keeps its
  fill under the pointer; a click on the chosen effort takes the pick back.
- Status line: each part in a color of its own, short labels (`ctx:`, `in`, `out`), four-cell
  bars for the context used and the 5-hour and weekly limits, filled in a traffic-light color. The
  context shows its tokens out of the window size; the time goes in days, hours and minutes; the
  effort follows the model. Yellow and red levels are editable in ⚙️ → Barra de estado, and crossing
  a red one shows a notice once. A session start refreshes the copy Claude Code runs.
- Model menu: the ◆ footer button picks a Claude model and an effort; Aplicar runs `/model` and
  `/effort`. The footer shows the effort in force in a traffic-light color and follows `/model` and
  `/effort` typed in the terminal; the menu's title and fills mark what is in use.
- Dictation: NVIDIA's Nemotron 3.5 ASR Streaming, run by transcribe-cpp, replaces Whisper. The
  words go into the prompt as they are said, it loads in half a second, and it is still local.
  One model of about 750 MB instead of two of 1.8 GB.
- Setup: `-SkipModels` is gone; the model always downloads, and is loaded once to check it.

## 0.9.0 — 2026-10-31

First version as `speedy-code` (it was `narrador`, built as a local mod).

- Narration: Edge neural voices, eleven languages, a voice per language, women's and men's voices;
  short answers read as they are, the rest through Haiku; the text in five parts so it starts fast;
  pause, resume, read again with its audio reused.
- Dictation: offline Whisper (`large-v3-turbo`), a live preview (`base`) above the prompt, a
  microphone menu.
- Footer: social accounts, copy, paste text, paste image, the 🖋️ Groq clean-up, send, clear,
  reload, settings, exit with `claude --resume` on the clipboard.
- Settings: an install tab that checks and repairs everything; social networks with several
  accounts each.
- Status line: a colored one, switched on from ⚙️ → Instalación, the previous one kept.
- Setup: `install.ps1` installs uv, Python 3.12, the voices, the dictation and the models with no
  administrator rights; one Python environment for every script.
