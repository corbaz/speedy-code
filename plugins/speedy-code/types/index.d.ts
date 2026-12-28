/** `tag`: what sets a voice apart beside its name (`✦ multi`, a province), or empty. */
export type Voice = { value: string; lang: string; name: string; tag: string; country: string; gender: 'Female' | 'Male' }

/** The voice picked per language code (`es`, `en`, ...), and `active`: the language narrated in. */
export type Picks = Record<string, string>

/** What the narrator is doing: nothing, writing the narration with Haiku, speaking, or paused. */
export type Speech = 'idle' | 'thinking' | 'playing' | 'paused'

/** What the microphone is doing: off; loading the model (it records already) or writing the last phrases after a stop; or listening. */
export type Listening = 'off' | 'loading' | 'on'

/** A commit as 📎 lists it: its short hash, when it was made, its first line and its whole message. */
export type Commit = { hash: string; stamp: string; subject: string; message: string }

/** A phrase heard and not yet written into the prompt: its number and the quick model's preview. */
export type Heard = { number: number; text: string }

/** A menu shown above the prompt: none, the voices, the microphones, the settings, the Claude models, the
 * more panel, the narrations kept (📎), or the texts and the images
 * copied to the clipboard (the arrows beside paste and paste image). */
export type Menu = '' | 'voices' | 'mic' | 'settings' | 'models' | 'more' | 'history' | 'socials' | 'new' | 'sessions' | 'mode' | 'focus' | 'texts' | 'copied'

/** A text copied to the clipboard, as clipboard.py keeps it: its number, the text and when (`yyyy-mm-dd hh:mm`). */
export type CopiedText = { id: number; text: string; at: string }

/** An image copied to the clipboard: its file (a PNG, or the GIF it was), whole path, its size and its thumb, `pixels` row by row (`rrggbb`). */
export type CopiedImage = { id: number; path: string; at: string; width: number; height: number; thumb: { width: number; height: number; pixels: string[] } }

/** A pasted image: its number, as `[Image #N]` names it, and its file; `stamp`, when the mod kept its
 * copy (`yy-mm-dd_hh-mm-ss`), for the mod's own copies. */
export type PastedImage = { id: number; path: string; stamp?: string; session?: string }

/** A narration kept in the history: its MP3 file, whole path, and its name without the extension. */
export type HistoryClip = { path: string; name: string }

/** How Claude Code decides a tool's permission ask, as shift+tab cycles it; empty while not read yet. */
export type PermissionMode = '' | 'default' | 'acceptEdits' | 'plan' | 'auto' | 'bypassPermissions'

/** A conversation kept for the session's folder: its id, its title and when it last changed, in seconds since 1970. */
export type SessionRow = { id: string; title: string; updated: number }

/** The person's user name on each social network, by the network's id (`github`, `x`, ...). */
export type Socials = Record<string, string>

/** The status line's levels, in percent used: where yellow starts and where red starts, for the
 * context and for a limit. */
export type BarLevels = { contextYellow: number; contextRed: number; limitYellow: number; limitRed: number }
export type LevelKey = keyof BarLevels

/** A part of the status line, named as the priority list in levels.json names it. */
export type BarPart = 'core' | 'five_hour' | 'seven_day' | 'scoped' | 'context' | 'time' | 'tokens' | 'app'

/** One step of the setup: not checked yet, under way, in place, or missing, with what it found. */
export type SetupCheck = { state: '' | 'working' | 'ok' | 'fail'; detail: string }

/** One entry of a folder in the explorer pane: a folder, a file, or a link (never followed). */
export type ExplorerEntry = { name: string; kind: 'dir' | 'file' | 'link' }

/** A folder as the explorer read it: its entries, folders first, and how many more it holds past those shown. */
export type ExplorerListing = { entries: ExplorerEntry[]; left: number }

/** The explorer pane: the disks, the one shown, the folders open and what each one read holds (both by
 * path key; `denied` for a folder that could not be read), the session's folder, whether paths ignore case,
 * the first tree row shown (-1: the path found, else the session's folder, in the middle), and the key of the
 * path pasted in the explorer's field and found, marked in the tree. `clip` is the file or the folder 📋 took
 * last, which 📥 copies or moves into another folder; absent: none, and 📥 is grey. `viewed` is the key of
 * the file the viewer was last opened on, marked yellow until another press. `clipKind` says whether `clip` is a
 * folder or a file, for 📥's label. `picked` is the file or the folder last selected in the tree, or gone to by
 * the field: the path's row under the disks shows it; absent, it shows the session's folder. `pickTurn` counts
 * the times the explorer picked that row by itself (after 🗑, the folder that held what went; after ✏, the file
 * under its new name): the tree takes `picked` as its row selected each time it goes up. `foundFile` is the key of
 * the row selected when a filter that is gone had found it: a file, though its folder may not be listed. */
export type Explorer = { drives: string[]; drive: string; open: string[]; listed: Record<string, ExplorerListing | 'denied'>; here: string; caseless: boolean; top: number; found?: string; filter?: ExplorerFilter; cleared?: number; clip?: string; clipKind?: 'dir' | 'file'; viewed?: string; picked?: string; pickTurn?: number; foundFile?: string }

/** The explorer's filter, while one is on: the pattern typed (`*.pdf`), the folder searched with all under it
 * (`folder`; the disk shown when there is none), the files found there so far, the entries looked at, whether the search still runs, whether it stopped at the most files it
 * shows, and the keys of the folders closed by hand in the tree it draws. `cleared` on the explorer counts
 * the times the filter was cleared: each one empties the field. `isPaused`: its search was stopped by hand.
 * A path found that ends in `/` is a folder, found by its name. `opened`: the keys of the folders opened by
 * hand that hold nothing found, shown with all they hold. `rests`: the key of the row left selected as the
 * popup of a file found closed, or as this filter took the place of the one that found it. */
export type ExplorerFilter = { pattern: string; folder?: string; paths: string[]; seen: number; isBusy: boolean; isCut: boolean; closed: string[]; isPaused?: boolean; opened?: string[]; rests?: string }

/** The mod's own, by another name: inside 'claude-code' the bare name is the engine's own type. */
export type FooterMode = PermissionMode

declare module 'claude-code' {
  interface PluginState {
    'speedy-code': {
      /** The file that tells the session's popups whether the person is in its terminal: a reload goes on with it. */
      hereFile: string
      /** Whether answers are read aloud. */
      isEnabled: boolean
      /** The voices picked, one per language, and the language narrated in. */
      picks: Shaped<Picks>
      /** The neural voices edge-tts offers in the tabs' languages. */
      voices: Shaped<Voice[]>
      /** The language tab open in the picker. */
      tab: string
      /** Whose voices the picker lists: women's or men's. */
      gender: Voice['gender']
      /** The page of voices shown, from 0, when they do not all fit. */
      page: number
      /** The page of social accounts shown, from 0, when they do not all fit. */
      socialPage: number
      /** What the narrator is doing now. */
      speech: Speech
      /** What the microphone is doing now. */
      listening: Listening
      /** The phrases heard and not yet written, shown above the prompt while they are. */
      heard: Heard[]
      /** The menu shown above the prompt. */
      menu: Menu
      /** The user names the social buttons link to. */
      socials: Socials
      /** The settings tab open. */
      settingsTab: string
      /** How many times the settings were opened: their fields start afresh each time. */
      settingsOpened: number
      /** The network whose user name is being edited; empty: none. */
      editing: string
      /** Each setup step's state, by the name install.ps1 gives it. */
      setupChecks: Record<string, SetupCheck>
      /** The last lines install.ps1 printed along the way. */
      setupLog: string[]
      /** Whether install.ps1 is running. */
      isInstalling: boolean
      /** Whether speedy-code's status line is the one in use; empty: not checked yet. */
      statusLine: '' | 'on' | 'off'
      /** Whether the user's settings turn Claude Code's experimental Code Mode on; empty: not read yet. */
      codeMode: '' | 'on' | 'off'
      /** Whether Claude Code's focus view (/focus) is on, as `~/.claude.json` keeps it. */
      focusView: 'on' | 'off'
      /** The voice whose ▶ sounds its sample now, in the voice menu; empty while none does. */
      sampling: string
      /** The language commits are read in, by its code; empty: the narrator's own. */
      commitLang: string
      /** The 📎 menu's list of commits: whether it shows instead of the audios, and what the folder holds (`none`: no repository). */
      commitView: { isOpen: boolean; kind: 'list' | 'empty' | 'none' | 'failed'; list: Commit[] }
      /** The model in use, as the footer last read it: `/model` in the terminal can change it. */
      modelNow: string
      /** The status line's levels, as set in ⚙ → Barra de estado. */
      barLevels: Shaped<BarLevels>
      /** The status line's parts by priority: where the width is short, the first ones go in, each in its place. */
      barOrder: Shaped<BarPart[]>
      /** Whether the wand is cleaning the prompt up with Groq. */
      isPolishing: boolean
      /** Whether 📸 is waiting for a capture to be taken on the screen. */
      isShooting: boolean
      /** The microphones connected, as the system names them. */
      mics: string[]
      /** The conversations kept for the session's folder, newest first, as their menu lists them. */
      sessionRows: SessionRow[]
      /** True while the conversations' menu is open and its list is still being read. */
      isLoadingSessions: boolean
      /** The permission mode in force, read from the line under the prompt. */
      permissionMode: FooterMode
      /** The narrations kept, newest first, as the 📎 menu lists them. */
      clips: HistoryClip[]
      /** The kept narration playing from the 📎 menu: its path; empty when none. */
      clipNow: string
      /** The image numbers the draft names, in order: a chip each above the prompt. */
      draftIds: number[]
      copiedTexts: CopiedText[]
      copiedImages: CopiedImage[]
      /** The size, in points, the terminal's font was last set to from here; 0 while it never was. */
      fontSize: number
      /** The font the terminal was last set to from here. */
      fontFamily: 'jetbrains' | 'meslo'
      /** Whether a footer control's name shows above it while the pointer is on it (⚙ → Ver labels). */
      hasLabels: boolean
      /** The icons the footer is drawn with: emojis, or Nerd Fonts glyphs. */
      icons: 'emoji' | 'nerd'
      /** The microphone dictation listens to; empty: the system's default. */
      mic: string
      /** The model picked in the model menu, not applied yet: an id `/model` takes. */
      modelPick: string
      /** The effort picked in the model menu, not applied yet; empty: left as it is. */
      effortPick: string
      /** The effort in force, as the session's last model request carried it or the menu applied it; empty: unknown. */
      effort: string
      /** The explorer pane the footer's folder opens: its disks, its open folders and what they hold. */
      explorer: Shaped<Explorer>
      /** The explorer's file tool just pressed, green for a second; empty: none. */
      explorerFlash: string
    }
  }
}
