import { expect, mock, test } from 'claude-code/testing'
import type { Engine, TestBody } from 'claude-code/testing'
import type { ModeKnown } from '../hooks/register'

/** The engine runs timers, and its types name none: this one, as the tests use it. */
declare const setTimeout: (run: (value?: unknown) => void, ms: number) => unknown

/** A command as the person types it in the prompt: a bare `/clear` brings no arguments at all. */
const typed = (command: string, args?: string) => ({ command, ...(args === undefined ? {} : { args }) }) as unknown as Parameters<Engine['command']['run']>[0]

/** A test's registrar, as the kit hands it to a test body. */
type On = Parameters<TestBody>[1]

import { repoPage, repoPageOf, offeredModels, newModelNames, newModelsNote, withFolder, leaveCommand, DEFAULT_SOCIALS, MAC, wheeledTop, filterTerms, patternMatches, patternSpans, findsFoldersOnly, joinedField, infoRowsOf, infoText, toBase64Utf8, copiesOf, copiedMeta, withoutImage, copiedNumber, textLine, shotSaid, voiceSample, badFileName, chainOf, cutCells, popupPaste, driveLabel, driveOf, withoutMounted, explorerColumns, fileMention, fromBase64Utf8, listingOf, isPathText, crumbsOf, matchSpans, systemTip, shownPath, popupKind, projectKey, pastedPath, remoteOf, thereOf, cutWhole, narrationAsk, WHOLE_READ, treeRows, filterEnded, filterFolder, filterStarted, filterRows, filterNote, filterLine, filterPattern, filterMoved, windowTop, scrollThumb, MODES, NERD_ICONS, modeAfterHint, nextMode, accountsOf, footerBlank, nerdText, versionLabel, newestCommit, FOCUS_STATES, focusOf, DESKTOP_FONT, DESKTOP_FONT_LINES, DESKTOP_FONT_WHERE, DESKTOP_FONT_COPIED, ascii, barOrderOf, cells, distinctVoices, effortColor, draftImages, footerFit, historyName, historySplit, imageRuns, keptImage, restoreChips, stampOf, shieldChips, guessLanguage, micName, modelLabel, osOf, pythonOf, modelOf, plain, socialLink, startIcons, toolTip, freeName, isInDraft, filterAdded, filterMatches, folderPattern, kindTypes, wakeText } from '../hooks/register'

/** What git answers when asked for the clone's last commit: none, as where the mod is not a clone. */
/** The notices footerSession's sessions showed, in order. */
const TOASTS: string[] = []
/** Where and for how long each of those was asked to show. */
const PLACED: Array<{ text: string; place?: string; key?: string; timeoutMs?: number }> = []
/**
 * What `git` says for the commits menu, as it does in a folder that is a repository with commits (`list`, `log`
 * holding what `git log` prints), one with none (`empty`), or no repository (`none`); `asked` is each folder it was asked in.
 */
/** What the model answers, when a test changes it midway; undefined: the one its world was given. */
const MODEL = { reply: undefined as string | undefined, deaf: undefined as Promise<void> | undefined }
/** Whether the next writes of `stop` to a capture's control file fail. */
const STOP_WRITE = { fails: false, plays: false }
const COMMITS = { mode: '' as '' | 'list' | 'empty' | 'none' | 'failed' | 'missing', log: '', asked: [] as string[], inits: [] as Array<{ env?: Record<string, string>; timeoutMs?: number } | undefined> }
const GIT = { stamp: '', aborts: 0, branch: '', remotes: '', follows: '', remoteFails: false, late: undefined as Promise<void> | undefined, behind: 0, merges: 0, mergeFails: false }
/** `~/.claude.json` as Claude Code keeps it: `briefTranscript` is true while /focus has the focus view on. */
const FOCUS = { json: '{}' }
/** What code_mode.py keeps in the user's settings, and each action it was run with. */
const CODE_MODE = { on: false, ran: [] as string[] }
/** The files the explorer put on the clipboard and sent to the trash, by Windows PowerShell. */
const FILES = { copied: [] as string[], trashed: [] as string[], renamed: [] as string[], made: [] as string[] }
/** What the explorer's paste.py was asked, and what it says. */
const PASTE = { ran: [] as string[], says: 'done' }
/** What 📸 was asked: the captures taken (where each is kept, and whether to paste it), the previews opened, what the capture says and what its popup does. */
const SHOT = { taken: [] as string[], previews: [] as string[], says: 'shot 800x600 attached', popupSays: '', app: '', gate: undefined as Promise<void> | undefined, stays: false, open: 0, shifts: [] as string[], infos: [] as string[] }
/** A pasted image's popup (view.ps1, view.py) but a capture's: what each was told, and what a press on it says. */
const IMAGE_VIEW = { envs: [] as Array<Record<string, string>>, says: '' }
/** The clipboard's text when a test changes it midway; undefined: the one its world was given. */
const CLIPBOARD = { now: undefined as string | undefined, isSlow: false }
/** What the explorer's dialog answers (dialog.ps1), and the modes it was asked in. */
const DIALOG = { answer: 'cancel', asked: [] as string[], files: [] as string[], names: [] as string[], queue: [] as string[], isLate: false, infos: [] as string[] }
/** What file_info.py says of a file (its JSON line), and the paths it was asked. */
const FILE_INFO = { says: JSON.stringify({ rows: [['Nombre', 'notas.txt'], ['Tipo', 'Texto'], ['Tamaño', '13 bytes']] }), asked: [] as string[], briefs: [] as string[] }
/** What the file viewer says after `shown`: a `copied <base64>` line when its Copiar is pressed. */
/** Whether the speaker makes a narration asked to be only made; tests that look at what is spoken leave it off. */
const SPEAKER = { makes: false, isSlow: false }
/** Each setup script run: its name, and `lean` when it was asked without the dictation. */
const SETUP = { ran: [] as string[] }
/**
 * The player popups: what they say, the arrows a test hands them, how many are up. `started` counts the narration
 * popups of an opener's list; from the `failFrom`th one, `fail` makes each not start (`throw`) or end before it is up
 * (`silent`). `closesWaiting`: a popup that said a step is then closed, as the person closing it would.
 */
const VIEWER = { says: '', stays: false, next: [] as string[], media: [] as string[], isLate: false, later: '', open: 0, started: 0, fail: '' as '' | 'throw' | 'silent', failFrom: 99, closesWaiting: false }
/** What find_files.py says, a line each, and what each search was asked. */
const FINDER = { lines: [] as string[], asked: [] as Array<Record<string, string>>, isLong: false }
/** The control file of a sound about to start, written once `gate` opens: what sounded ended and the new one is not up yet. */
const PLAY_WRITE = { gate: undefined as Promise<void> | undefined, waits: 0 }
/** The folders of audios cleared by 🗑️. */
const CLEARED: string[] = []
/** The files written by the mod: each its path and its text. */
const WRITTEN: Array<[string, string]> = []
/** What clipboard.py has kept of the clipboard: its history.json, empty while it has kept nothing. */
/**
 * The history of copies, as clipboard.py keeps it, and its popup (copies.ps1, copies.py): what it says once up
 * (`pick <id>`, `clear`), or `missing` where it does not come up, as copies.py on a Mac with no pywebview.
 */
const COPIES = { gif: 'none', history: '', popupSays: '', isPopupMissing: false, popups: [] as string[], checked: [] as string[], hold: undefined as Promise<void> | undefined, wakes: new Map<string, string>(), waiting: new Map<string, () => void>(), started: 0, said: [] as string[], slow: undefined as Promise<void> | undefined }
/** Another machine's disk, as remote.py answers for it: the machines there are, what was asked, and its folders. */
const REMOTE = {
  hosts: [] as string[],
  /** Where the machine's disk opens: its person's folder; `/` on one with Windows. */
  home: '/',
  /** What went across, and what remote.py says of it. */
  moved: [] as string[],
  says: 'done',
  asked: [] as Array<Record<string, string>>,
  tree: {
    '/': [{ name: 'Users', kind: 'dir', isLink: false }, { name: 'nota.md', kind: 'file', isLink: false }],
    '/Users': [{ name: 'ana', kind: 'dir', isLink: false }]
  } as Record<string, Array<{ name: string, kind: string, isLink: boolean }>>
}
/** What sessions.py answers, once `gate` lets it: the conversations' menu reads them after it opens. */
const SESSIONS = { rows: '', gate: Promise.resolve() }

const PANE = {
  plugin: 'speedy-code',
  component: 'Pane',
  requestId: 'speedy-code',
  props: { title: 'Voz del narrador', isFocused: true, bodyColumns: 90, placement: 'dock', scroll: { offset: 0, bodyRows: 30 }, view: {} },
} as const

const FOOTER = { plugin: 'speedy-code', component: 'SessionMode', requestId: 'footer', props: { modes: [] }, surface: 'terminal' } as const

const JBL = 'Auriculares con micrófono (2- JBL Tune 520BT)'
const G432 = 'Micrófono (G432 Gaming Headset)'

const VOICES = [
  { value: 'es-AR-ElenaNeural', lang: 'es', name: 'Elena', tag: '', country: 'Argentina', gender: 'Female' },
  { value: 'es-CO-GonzaloNeural', lang: 'es', name: 'Gonzalo', tag: '', country: 'Colombia', gender: 'Male' },
  { value: 'es-ES-XimenaMultilingualNeural', lang: 'es', name: 'Ximena', tag: '✦ multi', country: 'España', gender: 'Female' },
]

/** The session's state as the engine would hold it, `state.get` and `state.set` answered from it. */
function holdState (on: On, seed: Record<string, unknown>) {
  const held: Record<string, { value: unknown, version: number } | undefined> = { ...seed } as Record<string, { value: unknown, version: number }>
  held.listening ??= { value: 'off', version: 1 }
  held.isPolishing ??= { value: false, version: 1 }
  held.menu ??= { value: '', version: 1 }
  held.gender ??= { value: 'Female', version: 1 }
  held.page ??= { value: 0, version: 1 }
  held.socialPage ??= { value: 0, version: 1 }
  held.socials ??= { value: {}, version: 1 }
  held.settingsTab ??= { value: 'socials', version: 1 }
  held.settingsOpened ??= { value: 0, version: 1 }
  held.editing ??= { value: '', version: 1 }
  held.setupChecks ??= { value: {}, version: 1 }
  held.setupLog ??= { value: [], version: 1 }
  held.isInstalling ??= { value: false, version: 1 }
  held.statusLine ??= { value: '', version: 1 }
  held.modelNow ??= { value: '', version: 1 }
  held.effort ??= { value: '', version: 1 }
  held.picks ??= { value: { shape: 'picks-1', value: { es: 'es-AR-ElenaNeural', active: 'es' } }, version: 1 }
  on('state.get', (_, e) => ({ value: held[e.key] ?? { value: undefined, version: 0 } }))
  on('state.set', (_, e) => { held[e.key] = { value: e.value, version: 2 }; return { value: { isSet: true, version: 2 } } })
  on('ui.render', ($, e) => { const { Text } = $.ui.resolve(e); return <Text>modes</Text> })
  return held
}

test('the pen keeps pasted images and texts: their chips travel as markers and come back', () => {
  const shielded = shieldChips('mirá [Image #1] y arreglá [Pasted text #2 +40 lines] porfa')
  expect(shielded.text).toBe('mirá [[1]] y arreglá [[2]] porfa')
  expect(shielded.chips).toEqual(['[Image #1]', '[Pasted text #2 +40 lines]'])
  expect(restoreChips('Mirá [[1]] y arreglá [[2]], por favor.', shielded.chips)).toBe('Mirá [Image #1] y arreglá [Pasted text #2 +40 lines], por favor.')
  // A marker the model dropped: its chip goes back at the end, so the attachment stays.
  expect(restoreChips('Mirá y arreglá [[2]].', shielded.chips)).toBe('Mirá y arreglá [Pasted text #2 +40 lines]. [Image #1]')
  expect(shieldChips('sin adjuntos').chips).toEqual([])
})

test('plain drops what a voice cannot say', () => {
  expect(plain('# Title\n\n**Bold** and `code` [link](https://x.y)\n\n```ts\nconst a = 1\n```\n- item')).toBe('Title\n\nBold and code link\nitem')
})

test('guessLanguage tells the language by its common words', () => {
  expect(guessLanguage('El narrador lee la respuesta que te di en voz alta, con la voz de Elena.')).toBe('es')
  expect(guessLanguage('The narrator reads the answer that you asked for, and it is short.')).toBe('en')
  expect(guessLanguage('ok')).toBe('')
})

test('the voices’ menu draws the tabs and the voices of the open language', async ($, on) => {
  holdState(on, {
    menu: { value: 'voices', version: 1 },
    voices: { value: { shape: 'voices-1', value: VOICES }, version: 1 },
    picks: { value: { shape: 'picks-1', value: { es: 'es-CO-GonzaloNeural', active: 'es' } }, version: 1 },
    tab: { value: 'es', version: 1 },
  })
  const ui = await $.ui.mount(BAND)
  // The open tab keeps its fill under the pointer: a Client, read by its key.
  expect((await ui.find({ type: 'Text', in: 'speedy:chosen:lang:es' }))?.text).toContain('Español ▶')
  expect((await ui.find({ type: 'Text', in: 'speedy:gender:Female' }))?.text).toContain('2')
  // A multilingual voice carries the star alone: the cell stays narrow.
  // No ✦ for a multilingual voice: it said nothing worth the room.
  expect(await ui.find({ type: 'Text', text: /✦/ })).toBeUndefined()
  await ui.unmount()
})

test('picking a voice makes its language the one narrated in, and keeps it', async ($, on) => {
  const held = holdState(on, {
    menu: { value: 'voices', version: 1 },
    voices: { value: { shape: 'voices-1', value: VOICES }, version: 1 },
    picks: { value: { shape: 'picks-1', value: { es: 'es-CO-GonzaloNeural', active: 'es' } }, version: 1 },
    tab: { value: 'es', version: 1 },
  })
  const stored: Record<string, unknown> = {}
  on('store.set', (_, e) => { stored[e.key] = e.value; return { value: undefined } })
  on('ui.toast', () => ({ value: undefined }))
  on('ui.close', () => ({ value: undefined }))
  const ui = await $.ui.mount(BAND)
  await ui.press({ key: 'es-AR-ElenaNeural' })
  expect(stored.picks).toEqual({ es: 'es-AR-ElenaNeural', active: 'es' })
  expect(held.picks).toEqual({ value: { shape: 'picks-1', value: { es: 'es-AR-ElenaNeural', active: 'es' } }, version: 2 })
  await ui.unmount()
})

test('idle, the footer switches the narrator off and on', async ($, on) => {
  const held = holdState(on, { isEnabled: { value: true, version: 1 }, speech: { value: 'idle', version: 1 } })
  const stored: Record<string, unknown> = {}
  on('store.set', (_, e) => { stored[e.key] = e.value; return { value: undefined } })
  const ui = await $.ui.mount(FOOTER)
  expect((await ui.find({ type: 'Text', in: 'speedy:switch' }))?.text).toBe(' 🔊 ')
  // The left button going down on the edge of the speaker's region is enough.
  await ui.pointer({ type: 'down', x: 3, y: 0, button: 'left', in: 'speedy:switch' })
  expect(stored.isEnabled).toBe(false)
  expect(held.isEnabled).toEqual({ value: false, version: 2 })
  await ui.unmount()
})

/**
 * A path as the mod wrote it, with `/`. The engine running on macOS takes a path of Windows (`C:/Users/...`) for
 * a relative one and puts its own folder before it: what comes after that folder is the path the mod wrote.
 */
/** A wake file's path as both sides name it: the host writes a macOS path under this machine's drive. */
const wakeKey = (path: string) => asWritten(path).replace(/^[A-Za-z]:/, '')
const asWritten = (path: string) => path.replace(/\\/g, '/').replace(/^\/.*?\/(?=[A-Za-z]:(\/|$))/, '').replace(/^([A-Za-z]:)$/, '$1/')

function world (on: On, store: Record<string, unknown>, reply = '', talks = { on: false }, clipboard = '', mic = { on: false } as { on: boolean; endsOnStop?: boolean }, polish = { reply: '', sent: [] as string[] }, installed = true, line = { on: false }, system: 'windows' | 'mac' = 'windows') {
  const clock = mock.clock(on, { now: 0 })
  const kept: Record<string, unknown> = { ...store }
  const prompts: string[] = []
  const spoken: Array<Record<string, string>> = []
  on('store.get', (_, e) => ({ value: kept[e.key] }))
  on('store.set', (_, e) => { kept[e.key] = e.value; return { value: undefined } })
  // macOS sets no USERPROFILE, LOCALAPPDATA nor TEMP: HOME and TMPDIR are its own.
  const MAC_ENV: Record<string, string | undefined> = { HOME: '/Users/test', TMPDIR: '/var/folders/t/T/', USERPROFILE: undefined, LOCALAPPDATA: undefined, TEMP: undefined, TMP: undefined }
  on('env.get', (_, e) => ({ value: system === 'mac' && e.name in MAC_ENV ? MAC_ENV[e.name] : 'C:/Users/test' }))
  // Every command run or started, its argv whole.
  const ran: string[][] = []
  on('fs.read', async (_, e) => {
    // Read slowly, what the test has the session do goes on meanwhile.
    if (e.path.endsWith('.front') && TERMINAL.isSlow) await clock.sleep(100)
    if (COPIES.history && e.path.replace(/\\/g, '/').endsWith('speedy-code/clipboard/history.json')) return { value: COPIES.history }
    if (e.path.replace(/\\/g, '/').endsWith('/.claude.json')) return { value: FOCUS.json }
    if (e.path.endsWith('.front') && !TERMINAL.fails && TERMINAL.front !== undefined) return { value: TERMINAL.front }
    throw new Error('missing')
  })
  // What is installed beside the code: all of it, unless the test says nothing is.
  on('fs.exists', () => ({ value: installed }))
  const written: Array<{ path: string; text: string }> = []
  const files: string[] = []
  // A commits mock left on by a test that failed does not answer the tests after it.
  COMMITS.mode = ''
  on('fs.write', async (_, e) => {
    if (e.path.endsWith('.front')) TERMINAL.fronts.push(`write ${asWritten(e.path)}`)
    if (PLAY_WRITE.gate && e.text === 'play') { PLAY_WRITE.waits += 1; await PLAY_WRITE.gate }
    if (STOP_WRITE.fails && e.text === 'stop') throw new Error('EPERM')
    if (STOP_WRITE.plays && e.text === 'play') throw new Error('EPERM')
    if (e.path.endsWith('levels.json')) files.push(e.text)
    else if (/[\\/]here-/.test(e.path)) {
      if (TERMINAL.fails) throw new Error('EBUSY')
      if (e.path.endsWith('.front')) TERMINAL.front = e.text
      TERMINAL.said.push(`${e.path.endsWith('.front') ? 'front ' : ''}${e.text}`)
      return { value: undefined }
    }
    else written.push({ path: asWritten(e.path), text: e.text })
    WRITTEN.push([asWritten(e.path), e.text])
    // A wake file: the popup of images standing by on it comes up.
    if (e.path.endsWith('.wake')) {
      COPIES.wakes.set(wakeKey(e.path), e.text)
      COPIES.waiting.get(wakeKey(e.path))?.()
      COPIES.waiting.delete(wakeKey(e.path))
    }
    return { value: undefined }
  })
  on('ui.log', () => ({ value: undefined }))
  // edge-tts lists the voices of VOICES; PowerShell answers the clipboard.
  on('process.run', async (_, e) => {
    ran.push([...e.argv])
    if (e.init?.env?.SPEEDY_HISTORY) CLEARED.push(e.init.env.SPEEDY_HISTORY)
    // The history's own commands: clipboard.py or clipboard.js forget a kind; clipboard.js keeps a paste on macOS.
    if (e.argv.some(arg => arg.endsWith('clipboard.py') || arg.endsWith('clipboard.js'))) {
      return { value: { exitCode: 0, stdout: (e.argv.includes('clear') ? 'cleared' : e.argv.includes('forget') ? 'forgot' : e.argv.includes('keep-gif') ? COPIES.gif : 'text') + String.fromCharCode(10), stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    if (e.argv.some(arg => arg.endsWith('sessions.py'))) {
      await SESSIONS.gate
      return { value: { exitCode: 0, stdout: SESSIONS.rows, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // macOS: pbpaste answers the clipboard; System Events presses the keys.
    // git says when the clone's last commit was made: the footer's version.
    // A run cut off, as a reload of the plugin cuts the runs under way.
    // The commits the 📎 menu lists: git as it answers in a repository, in an empty one, or outside any.
    if (e.argv[0] === 'git' && COMMITS.mode && (e.argv.includes('--max-count=20') || e.argv.includes('rev-parse'))) {
      COMMITS.asked.push(e.argv[e.argv.indexOf('-C') + 1] ?? '')
      COMMITS.inits.push(e.init)
      const answer = (exitCode: number, stdout: string, stderr: string) => ({ value: { exitCode, stdout, stderr, isStdoutTruncated: false, isStderrTruncated: false } })
      // No git to run: the run itself fails.
      if (COMMITS.mode === 'missing') throw new Error('spawn git ENOENT')
      if (COMMITS.mode === 'none') return answer(128, '', 'fatal: not a git repository (or any of the parent directories): .git\n')
      if (e.argv.includes('rev-parse')) return answer(0, 'true\n', '')
      if (COMMITS.mode === 'failed') return answer(128, '', 'fatal: bad object HEAD\n')
      return COMMITS.mode === 'empty' ? answer(128, '', "fatal: your current branch 'main' does not have any commits yet\n") : answer(0, COMMITS.log, '')
    }
    if (e.argv[0] === 'git' && GIT.aborts > 0) { GIT.aborts -= 1; throw new Error('$.process.run(git) aborted') }
    // GitHub as the update check sees it: commits on origin/main the clone lacks, and the merge that takes them.
    if (e.argv[0] === 'git' && e.argv.includes('fetch')) return { value: { exitCode: 0, stdout: '', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    if (e.argv[0] === 'git' && e.argv.includes('rev-list')) return { value: { exitCode: 0, stdout: `${GIT.behind}\n`, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    if (e.argv[0] === 'git' && e.argv.includes('merge')) {
      GIT.merges += 1
      if (GIT.mergeFails) return { value: { exitCode: 1, stdout: '', stderr: 'error: Your local changes would be overwritten by merge\n', isStdoutTruncated: false, isStderrTruncated: false } }
      GIT.behind = 0
      return { value: { exitCode: 0, stdout: 'Fast-forward\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // The repository's remotes, and the one the branch follows.
    if (e.argv[0] === 'git' && e.argv.includes('remote') && GIT.late) {
      // The one that answers late, and fails.
      const late = GIT.late
      GIT.late = undefined
      await late
      return { value: { exitCode: 128, stdout: '', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    if (e.argv[0] === 'git' && (e.argv.includes('remote') || e.argv.includes('--get'))) return { value: { exitCode: GIT.remoteFails ? 128 : 0, stdout: e.argv.includes('remote') ? GIT.remotes : e.argv.at(-1) === `branch.${GIT.branch}.remote` ? GIT.follows : '', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    if (e.argv[0] === 'git' && e.argv.includes('branch')) return { value: { exitCode: GIT.branch ? 0 : 128, stdout: GIT.branch ? `${GIT.branch}\n` : '', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    if (e.argv[0] === 'git') return { value: { exitCode: GIT.stamp ? 0 : 1, stdout: GIT.stamp ? `${GIT.stamp}\n` : '', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    if (e.argv[0] === 'pbpaste') return { value: { exitCode: 0, stdout: clipboard, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    if (e.argv.some(arg => arg.includes('clipboard info'))) return { value: { exitCode: 0, stdout: clipboard === 'image' ? 'pasted\n' : 'none\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    if (e.argv.some(arg => arg.includes('key code 36'))) return { value: { exitCode: 0, stdout: 'sent\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    if (e.argv.includes('edge_tts')) return { value: { exitCode: 0, stdout: VOICES.map(v => `${v.value}  ${v.gender}  General  Friendly`).join('\n'), stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    // A clipboard slow to be read (PowerShell slow to start) answers when the test lets it.
    while (CLIPBOARD.isSlow && e.argv.some(arg => arg.includes('Get-Clipboard -Raw'))) await clock.sleep(100)
    if (e.argv.some(arg => arg.includes('Get-Clipboard -Raw'))) return { value: { exitCode: 0, stdout: CLIPBOARD.now ?? clipboard, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    // A social button: PowerShell opens the link in the browser.
    // The folder after ✕: open_folder.ps1 opens it in Explorer and brings its window to the front.
    if (e.argv.some(arg => arg.endsWith('open_folder.ps1'))) { opened.push(`folder ${e.init?.env?.SPEEDY_FOLDER ?? ''}`); return { value: { exitCode: 0, stdout: '', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } } }
    if (e.argv.some(arg => arg.startsWith('Start-Process'))) {
      opened.push(e.argv.at(-1) ?? '')
      return { value: { exitCode: 0, stdout: '', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // A mode of the menu: shift+tab pressed, by PowerShell or by System Events.
    if (e.argv.some(arg => arg.includes("SendWait('+{TAB}')") || arg.includes('key code 48'))) {
      pressed.push('shift+tab')
      return { value: { exitCode: 0, stdout: 'sent\r\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // The send button: PowerShell presses Enter.
    if (e.argv.some(arg => arg.includes("SendWait('{ENTER}')"))) {
      pressed.push(e.argv.join(' '))
      return { value: { exitCode: 0, stdout: 'sent\r\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // On macOS, clipboard.js puts it on the clipboard marked for no history, then System Events presses Ctrl+V.
    if (e.argv[0] === '/bin/sh' && e.argv.some(arg => arg.includes('"$SPEEDY_CLIPBOARD_JS" put "$SPEEDY_IMAGE"') && arg.includes('keystroke "v" using control down'))) {
      pressed.push(`mac image ${e.init?.env?.SPEEDY_IMAGE ?? ''} by ${e.init?.env?.SPEEDY_CLIPBOARD_JS ?? ''}`)
      return { value: { exitCode: 0, stdout: 'pasted\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // An image file pasted: PowerShell puts it on the clipboard, then presses Alt+V.
    if (e.argv.some(arg => arg.includes('SetImage') && arg.includes("SendWait('%v')"))) {
      pressed.push(`image ${e.init?.env?.SPEEDY_IMAGE ?? ''}`)
      return { value: { exitCode: 0, stdout: 'pasted\r\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // The image button: PowerShell presses Alt+V when the clipboard holds an image.
    if (e.argv.some(arg => arg.includes('ContainsImage'))) {
      pressed.push(e.argv.join(' '))
      return { value: { exitCode: 0, stdout: clipboard === 'image' ? 'pasted\r\n' : 'none\r\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // Leaving: the resume command goes to the clipboard by PowerShell.
    if (e.argv.some(arg => arg.startsWith('Set-Clipboard'))) {
      // The text itself is a value of the environment: the script names the variable alone.
      copied.push(e.argv.at(-1) === 'Set-Clipboard -Value $env:SPEEDY_TEXT' ? `env ${e.init?.env?.SPEEDY_TEXT ?? ''}` : e.argv.at(-1) ?? '')
      return { value: { exitCode: 0, stdout: '', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // Another machine's disk: remote.py answers by its mode, as the machine would by ssh.
    if (e.argv.some(arg => arg.endsWith('remote.py'))) {
      const mode = e.argv.at(-1) ?? ''
      const path = e.init?.env?.SPEEDY_PATH ?? ''
      // A file or a folder across: from the machine, to it, or within it.
      if (mode === 'pull' || mode === 'push' || mode === 'paste') {
        const env = e.init?.env ?? {}
        REMOTE.moved.push(`${mode} ${env.SPEEDY_VERB ?? ''} ${env.SPEEDY_HOST ?? ''} ${mode === 'push' ? env.SPEEDY_FILE ?? '' : path} -> ${mode === 'push' ? path : env.SPEEDY_TARGET ?? ''}`)
        return { value: { exitCode: 0, stdout: `${JSON.stringify({ said: REMOTE.says })}\n`, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
      }
      // A folder made there.
      if (mode === 'mkdir') {
        REMOTE.moved.push(`mkdir ${e.init?.env?.SPEEDY_HOST ?? ''} ${path}`)
        return { value: { exitCode: 0, stdout: JSON.stringify({ said: 'made' }), stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
      }
      // ✏ and 🗑 there: renamed in its folder, or sent to that machine's Recycle Bin or Trash.
      if (mode === 'rename' || mode === 'trash') {
        REMOTE.moved.push(`${mode} ${e.init?.env?.SPEEDY_HOST ?? ''} ${path}${mode === 'rename' ? ` -> ${e.init?.env?.SPEEDY_NAME ?? ''}` : ''}`)
        const said = REMOTE.says === 'error' ? 'error' : mode === 'rename' ? 'renamed' : 'trashed'
        return { value: { exitCode: 0, stdout: JSON.stringify({ said }), stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
      }
      if (mode !== 'hosts') REMOTE.asked.push({ mode, host: e.init?.env?.SPEEDY_HOST ?? '', path, ...(e.init?.env?.SPEEDY_BRIEF ? { brief: e.init.env.SPEEDY_BRIEF } : {}) })
      const folder = REMOTE.tree[path]
      const isFile = Object.entries(REMOTE.tree).some(([parent, entries]) => entries.some(entry => `${parent === '/' ? '' : parent}/${entry.name}` === path))
      const said = mode === 'hosts'
        ? REMOTE.hosts
        : mode === 'home'
          ? { home: REMOTE.home }
        : mode === 'info'
          ? { rows: [['Nombre', path.split('/').pop() ?? ''], ['Ruta', path]] }
        : mode === 'list'
          ? (folder ? { entries: folder } : { error: 'not reached' })
          : mode === 'stat'
            ? { kind: folder ? 'dir' : isFile ? 'file' : '' }
            : { file: `C:/Temp/speedy-remote/ab12/${path.split('/').pop() ?? ''}` }
      return { value: { exitCode: 0, stdout: `${JSON.stringify(said)}\n`, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // The explorer's 📋 and 🗑: a file to the clipboard, a file to the Recycle Bin.
    if (e.argv.some(arg => arg.includes('SetFileDropList'))) {
      FILES.copied.push(e.init?.env?.SPEEDY_FILE ?? '')
      return { value: { exitCode: 0, stdout: 'copied\r\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // 📸: shot.ps1 on Windows, screencapture on macOS, takes the capture.
    if (e.argv.some(arg => arg.endsWith('shot.ps1') || arg.includes('screencapture'))) {
      SHOT.taken.push(`${e.argv.some(arg => arg.endsWith('shot.ps1')) ? 'windows' : 'mac'} ${e.init?.env?.SPEEDY_SHOT ?? ''}${e.init?.env?.SPEEDY_ATTACH === '1' ? ' attach' : ''}`)
      // The capture under way, for as long as the test holds it.
      if (SHOT.gate) await SHOT.gate
      return { value: { exitCode: 0, stdout: `${SHOT.says}\r\n`, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // ℹ: file_info.py reads a file of this machine.
    if (e.argv.some(arg => arg.endsWith('file_info.py'))) {
      FILE_INFO.asked.push(e.init?.env?.SPEEDY_FILE ?? '')
      FILE_INFO.briefs.push(e.init?.env?.SPEEDY_BRIEF ?? '')
      return { value: { exitCode: 0, stdout: `${FILE_INFO.says}\r\n`, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    if (e.argv.some(arg => arg.endsWith('paste.py'))) {
      PASTE.ran.push(`${e.init?.env?.SPEEDY_VERB ?? ''} ${e.init?.env?.SPEEDY_FILE ?? ''} -> ${e.init?.env?.SPEEDY_TARGET ?? ''}`)
      return { value: { exitCode: 0, stdout: `${PASTE.says}\r\n`, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    if (e.argv.some(arg => arg.endsWith('dialog.ps1'))) {
      DIALOG.files.push(e.init?.env?.SPEEDY_FILE ?? '')
      DIALOG.asked.push([e.init?.env?.SPEEDY_MODE ?? '', e.init?.env?.SPEEDY_KIND === 'dir' ? 'dir' : '', e.init?.env?.SPEEDY_ONLY === 'copy' ? 'only copy' : ''].filter(Boolean).join(' '))
      DIALOG.names.push(e.init?.env?.SPEEDY_NAME ?? '')
      DIALOG.infos.push(fromBase64Utf8(e.init?.env?.SPEEDY_INFO ?? ''))
      // A dialog left up answers nothing until the test lets it.
      while (DIALOG.isLate) await clock.sleep(100)
      // Answers given one after the other, for a dialog that follows another; then the one answer.
      return { value: { exitCode: 0, stdout: `${DIALOG.queue.shift() ?? DIALOG.answer}\r\n`, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    if (e.argv.some(arg => arg.includes('Rename-Item'))) {
      FILES.renamed.push(`${e.init?.env?.SPEEDY_FILE ?? ''} -> ${e.init?.env?.SPEEDY_NAME ?? ''}`)
      return { value: { exitCode: 0, stdout: 'renamed\r\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    if (e.argv.some(arg => arg.includes('CreateDirectory'))) {
      FILES.made.push(e.init?.env?.SPEEDY_TARGET ?? '')
      return { value: { exitCode: 0, stdout: 'made\r\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    if (e.argv.some(arg => arg.includes('SendToRecycleBin'))) {
      FILES.trashed.push(e.init?.env?.SPEEDY_FILE ?? '')
      return { value: { exitCode: 0, stdout: 'deleted\r\n', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // Code Mode's switch answers what the settings hold.
    if (e.argv.some(arg => arg.endsWith('code_mode.py'))) {
      CODE_MODE.ran.push(e.argv.at(-1) ?? '')
      if (e.argv.at(-1) === 'on') CODE_MODE.on = true
      if (e.argv.at(-1) === 'off') CODE_MODE.on = false
      return { value: { exitCode: 0, stdout: `${CODE_MODE.on ? 'on' : 'off'}\r\n`, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // The status line switch answers what is in use.
    if (e.argv.some(arg => arg.endsWith('switch.py'))) {
      switched.push(e.argv.at(-1) ?? '')
      if (e.argv.at(-1) === 'on') line.on = true
      if (e.argv.at(-1) === 'off') line.on = false
      return { value: { exitCode: 0, stdout: `${line.on ? 'on' : 'off'}\r\n`, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    }
    // The terminal's font: the script says the font, the size and the terminals it changed.
    if (e.argv.some(arg => arg.endsWith('terminal_font.py'))) return { value: { exitCode: 0, stdout: `JetBrainsMono NFM, ${e.argv.at(-1)} pt: Windows Terminal
`, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    if (e.argv.includes('--list')) return { value: { exitCode: 0, stdout: `mic ${JBL}\r\nmic ${G432}\r\n`, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
    return { value: { exitCode: 1, stdout: '', stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
  })
  on('command.register', (_, e) => ({ value: { command: e.name } }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.end', (_, e) => ({ sessionId: e.sessionId }))
  on('turn.complete', (_, e) => ({ text: e.reason === 'answer' ? e.answer : '' }))
  on('model.complete', async (_, e) => {
    prompts.push(String(e.prompt))
    if (MODEL.deaf) await MODEL.deaf
    return { value: { isAnswered: true, text: MODEL.reply ?? reply, usage: { input_tokens: 0, output_tokens: 0, cache_read_input_tokens: 0, cache_creation_input_tokens: 0 } } }
  })
  const listened: string[][] = []
  const pressed: string[] = []
  const copied: string[] = []
  const opened: string[] = []
  const switched: string[] = []
  on('process.spawn', async function * (_, e) {
    ran.push([...e.argv])
    // The popup of the images copied: up, then what a press in it said; or it never comes up.
    if (e.argv.some(arg => arg.endsWith('copies.ps1') || arg.endsWith('copies.py'))) {
      COPIES.started += 1
      if (COPIES.isPopupMissing) return { value: { code: 3, signal: null } }
      // It stands by, unseen, until its wake file is written (before it starts, or later).
      const wake = wakeKey(e.env?.SPEEDY_STANDBY ?? '')
      if (!COPIES.wakes.has(wake)) await new Promise<void>(resolve => { COPIES.waiting.set(wake, resolve) })
      const said = COPIES.wakes.get(wake) ?? ''
      COPIES.wakes.delete(wake)
      COPIES.popups.push(`${(e.argv.at(-1) ?? '').split('/').at(-1)} ${e.env?.SPEEDY_COPIES ?? ''}`)
      COPIES.checked.push(/^checked (.*)$/m.exec(said)?.[1] ?? '')
      COPIES.said.push(said)
      // Slow to come up, until the test lets it.
      if (COPIES.slow) await COPIES.slow
      yield { stream: 'stdout' as const, text: `shown\r\n.\r\n${COPIES.popupSays}` }
      // Held up until the test lets it go, as the person leaves it open.
      if (COPIES.hold) await COPIES.hold
      return { value: { code: 0, signal: null } }
    }
    // The clipboard's watcher says it watches, and keeps on until the session ends.
    if (e.argv.some(arg => arg.endsWith('clipboard.py'))) {
      yield { stream: 'stdout' as const, text: 'watching\n' }
      return { value: { code: 0, signal: null } }
    }
    // The setup: install.ps1 says each step as it starts and ends.
    if (e.argv.some(arg => arg.endsWith('uninstall.ps1'))) {
      SETUP.ran.push('uninstall')
      yield { stream: 'stdout' as const, text: 'info venv: borrado\ndone\n' }
      return { value: { code: 0, signal: null } }
    }
    if (e.argv.some(arg => arg.endsWith('install.ps1'))) {
      SETUP.ran.push((e as { env?: Record<string, string> }).env?.SPEEDY_NO_DICTATION ? 'install lean' : 'install')
      yield { stream: 'stdout' as const, text: 'step python Creando el entorno\ninfo Using Python 3.12\nok python Python 3.12.16\n' }
      yield { stream: 'stdout' as const, text: 'step groq Buscando la clave\nfail groq falta GROQ_API_KEY (opcional: solo la usa la pluma)\ndone con avisos\n' }
      return { value: { code: 0, signal: null } }
    }
    // The wand: polish.py reads the ask on stdin and answers JSON, in ASCII, as Python's json.dumps writes it.
    if (e.argv.some(arg => arg.endsWith('polish.py'))) {
      polish.sent.push(e.input ?? '')
      yield { stream: 'stdout' as const, text: `${polish.reply}\n` }
      return { value: { code: 0, signal: null } }
    }
    // The microphone: listen.py says it is ready, then two phrases, as their words are committed;
    // a phrase's first piece starts with a space, and a word can come in two pieces ("end", "point.").
    // A capture's preview, the image popup with Guardar: it says what a press on it did.
    if (e.env?.SPEEDY_SAVE) {
      SHOT.previews.push(`${e.argv.some(arg => arg.endsWith('view.ps1')) ? 'view.ps1' : (e.env.SPEEDY_POPUP ?? '').split('/').pop()} ${e.env.SPEEDY_IMAGE ?? ''} as ${e.env.SPEEDY_SAVE}`)
      SHOT.app = `${e.env.SPEEDY_APP ?? ''} | ${typeof e.env.SPEEDY_PLACE} | ${typeof e.env.SPEEDY_BRANCH}`
      SHOT.shifts.push(e.env.SPEEDY_SHIFT ?? '')
      SHOT.infos.push(e.env.SPEEDY_HAS_INFO ?? '')
      // A preview left open stays so until the test closes it, or the mod ends it.
      SHOT.open += 1
      try {
        yield { stream: 'stdout' as const, text: `shown\r\n${SHOT.popupSays}` }
        while (SHOT.stays) {
          await clock.sleep(100)
          yield { stream: 'stdout' as const, text: '.\r\n' }
        }
      } finally {
        SHOT.open -= 1
      }
      return { value: { code: 0, signal: null } }
    }
    if (e.argv.some(arg => arg.endsWith('view.ps1')) || (e.env?.SPEEDY_POPUP ?? '').endsWith('view.py')) {
      IMAGE_VIEW.envs.push(e.env ?? {})
      yield { stream: 'stdout' as const, text: `shown\r\n${IMAGE_VIEW.says}` }
      return { value: { code: 0, signal: null } }
    }
    if (e.argv.some(arg => arg.endsWith('view_file.ps1'))) {
      spoken.push(e.env ?? {})
      if (e.env?.SPEEDY_STEPS === '1' && VIEWER.started++ >= VIEWER.failFrom && VIEWER.fail) {
        if (VIEWER.fail === 'throw') throw new Error('no popup')
        return { value: { code: 1, signal: null } }
      }
      // The popups up, until each ends or the mod ends it.
      VIEWER.open += 1
      try {
        // A popup that is slow to come up says nothing until the test lets it.
        while (VIEWER.isLate) await clock.sleep(100)
        // What the popup says a moment after it is up: an arrow pressed there. What the test set as it opened.
        const later = VIEWER.later
        yield { stream: 'stdout' as const, text: `shown\r\n${VIEWER.says}` }
        if (later) {
          await clock.sleep(300)
          yield { stream: 'stdout' as const, text: later }
        }
        // A popup left open says what a test hands it, a line at a time, until the test closes it.
        // A popup of an opener's list (SPEEDY_STEPS) says one step and takes no more arrows, as the real one does.
        let isStepped = false
        while (VIEWER.stays) {
          await clock.sleep(100)
          // What a test hands: `next` for the popup that sounds a narration, `media` for one that shows a file.
          const handed = isStepped ? undefined : e.env?.SPEEDY_CONTROL ? VIEWER.next.shift() : VIEWER.media.shift()
          if (handed?.startsWith('step ')) isStepped = true
          yield { stream: 'stdout' as const, text: `${handed ?? '.'}\r\n` }
          if (isStepped && VIEWER.closesWaiting) break
        }
      } finally {
        VIEWER.open -= 1
      }
      return { value: { code: 0, signal: null } }
    }
    // The filter on another machine's disk: remote.py says what find_files.py found there.
    if (e.argv.some(arg => arg.endsWith('remote.py'))) {
      REMOTE.asked.push({ mode: e.argv.at(-1) ?? '', host: e.env?.SPEEDY_HOST ?? '', pattern: e.env?.SPEEDY_PATTERN ?? '', root: e.env?.SPEEDY_ROOT ?? '' })
      for (const line of FINDER.lines) yield { stream: 'stdout' as const, text: `${line}\n` }
      return { value: { code: 0, signal: null } }
    }
    // The explorer's filter: find_files.py says the files found, a line at a time.
    if (e.argv.some(arg => arg.endsWith('find_files.py'))) {
      FINDER.asked.push({ ...e.env })
      // A search that takes long says it is still there until the test lets it end.
      while (FINDER.isLong) {
        await clock.sleep(100)
        yield { stream: 'stdout' as const, text: `${JSON.stringify({ paths: [], seen: 5 })}\n` }
      }
      for (const line of FINDER.lines) yield { stream: 'stdout' as const, text: `${line}\n` }
      return { value: { code: 0, signal: null } }
    }
    if (e.argv.some(arg => arg.endsWith('listen.py'))) {
      listened.push([...e.argv])
      yield { stream: 'stdout' as const, text: 'ready\npartial 1 Hola quiero\ntext 1  Hola, quiero hacer un\n' }
      yield { stream: 'stdout' as const, text: 'partial 2 refactor del en\n' }
      // A microphone left on stops between the preview of phrase 2 and its text.
      // `endsOnStop`: the capture ends once its control file says `stop`, as listen.py does.
      const stopFile = asWritten(e.argv.at(-2) ?? '')
      while (mic.on && !(mic.endsOnStop && written.some(one => one.path === stopFile && one.text === 'stop'))) await clock.sleep(100)
      yield { stream: 'stdout' as const, text: 'text 2  refactor del end\ntext 2 point.\n' }
      return { value: { code: 0, signal: null } }
    }
    spoken.push(e.env ?? {})
    // A voice slow to make its audio says nothing until the test lets it.
    while (SPEAKER.isSlow) await clock.sleep(100)
    // A narration only made says so once its file is whole, and plays nothing.
    if (SPEAKER.makes && e.env?.NARRATOR_ONLY_MAKE === '1') {
      yield { stream: 'stdout' as const, text: '.\nmade\n' }
      return { value: { code: 0, signal: null } }
    }
    yield { stream: 'stdout' as const, text: 'voice x\n' }
    // A voice that talks on until the test lets it end.
    while (talks.on) {
      await clock.sleep(100)
      yield { stream: 'stdout' as const, text: '.\n' }
    }
    return { value: { code: 0, signal: null } }
  })
  return { clock, kept, prompts, spoken, written, listened, pressed, copied, opened, switched, files, ran }
}

const answer = ($: Engine, text: string) =>
  $.turn.complete({ reason: 'answer', answer: text, durationMs: 1, isAborted: false, turnId: 't1' })

test('a short answer in the language narrated in is spoken as it is, with no model call', async ($, on) => {
  const w = world(on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await answer($, 'Listo, ya funciona la voz de Elena en el pie de la pantalla.')
  await w.clock.settle()
  expect(w.prompts).toEqual([])
  expect(w.spoken[0]?.NARRATOR_TEXT).toBe('Listo, ya funciona la voz de Elena en el pie de la pantalla.')
  expect(w.spoken[0]?.NARRATOR_VOICE).toBe('es-AR-ElenaNeural')
})

test('an answer in another language than the one narrated in goes through Haiku', async ($, on) => {
  const w = world(on, { picks: { es: 'es-AR-ElenaNeural', pt: 'pt-BR-AntonioNeural', active: 'pt' } }, 'Pronto, a voz já funciona.')
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await answer($, 'Listo, ya funciona la voz de Elena en el pie de la pantalla.')
  await w.clock.settle()
  expect(w.prompts[0]).toContain('Translate this reply into Portuguese')
  expect(w.spoken[0]?.NARRATOR_TEXT).toBe('Pronto, a voz já funciona.')
  expect(w.spoken[0]?.NARRATOR_VOICE).toBe('pt-BR-AntonioNeural')
})

test('switched off, it says nothing', async ($, on) => {
  const w = world(on, { isEnabled: false })
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await answer($, 'Hola, esto es una prueba de la voz.')
  await w.clock.settle()
  expect(w.spoken).toEqual([])
})

test('a session nobody is at is not narrated', async ($, on) => {
  const w = world(on, {})
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: false })
  await answer($, 'Hola, esto es una prueba de la voz.')
  await w.clock.settle()
  expect(w.spoken).toEqual([])
})

test('with nothing read yet, the play button is gray, the narrator on or off', async ($, on) => {
  holdState(on, { isEnabled: { value: false, version: 1 }, speech: { value: 'idle', version: 1 } })
  const ui = await $.ui.mount(FOOTER)
  expect((await ui.find({ type: 'Text', in: 'speedy:switch' }))?.text).toBe(' 🔇 ')
  expect((await ui.find({ type: 'Text', in: 'speedy:play' }))?.props.color).toBe('#495057')
  await ui.unmount()
})

test('once it has read, the play button reads the last answer again', async ($, on) => {
  const w = world(on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  on('ui.render', ($, e) => { const { Text } = $.ui.resolve(e); return <Text>modes</Text> })
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await answer($, 'Listo, ya funciona la voz de Elena en el pie de la pantalla.')
  await w.clock.settle()
  const ui = await $.ui.mount(FOOTER)
  expect((await ui.find({ type: 'Text', in: 'speedy:play' }))?.text).toBe(' ⏵ ')
  await ui.post({ isClicked: true }, { in: 'speedy:play' })
  await w.clock.settle()
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual([
    'Listo, ya funciona la voz de Elena en el pie de la pantalla.',
    'Listo, ya funciona la voz de Elena en el pie de la pantalla.',
  ])
  await ui.unmount()
})

test('reading the last answer again calls Haiku no more', async ($, on) => {
  const w = world(on, { picks: { es: 'es-AR-ElenaNeural', pt: 'pt-BR-AntonioNeural', active: 'pt' } }, 'Pronto, a voz já funciona.')
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await answer($, 'Listo, ya funciona la voz de Elena en el pie de la pantalla.')
  await w.clock.settle()
  await $.command.run({ command: 'speedy', args: 'leer', origin: { kind: 'composer' }, presentation: { isFullscreen: false, columns: 100 } })
  await w.clock.settle()
  expect(w.prompts.length).toBe(1)
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual(['Pronto, a voz já funciona.', 'Pronto, a voz já funciona.'])
})

test('while it speaks, the footer pauses its own narration and goes on', { timeoutMs: 30000 }, async ($, on) => {
  const talks = { on: true }
  const w = world(on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', talks)
  on('ui.render', ($, e) => { const { Text } = $.ui.resolve(e); return <Text>modes</Text> })
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await answer($, 'Listo, ya funciona la voz de Elena en el pie de la pantalla.')
  await w.clock.advance(200)
  const control = w.written[0]?.path ?? ''
  // A pause file of its own, under ~/.claude/speedy-code, that speak.ps1 is told of.
  expect(control).toMatch(/^C:\/Users\/test\/\.claude\/speedy-code\/control-[0-9a-f-]+\.txt$/)
  expect(w.spoken[0]?.NARRATOR_CONTROL?.split('\\').join('/')).toBe(control)
  const ui = await $.ui.mount(FOOTER)
  expect((await ui.find({ type: 'Text', in: 'speedy:play' }))?.text).toBe(' ⏸︎ ')
  await ui.post({ isClicked: true }, { in: 'speedy:play' })
  await ui.post({ isClicked: true }, { in: 'speedy:play' })
  expect(w.written.map(one => `${one.path === control ? 'own' : one.path}=${one.text}`)).toEqual(['own=play', 'own=pause', 'own=play'])
  talks.on = false
  await w.clock.advance(200)
  await ui.unmount()
})

test('switched off while it speaks, it pauses; switched on, it goes on', { timeoutMs: 30000 }, async ($, on) => {
  const talks = { on: true }
  const w = world(on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', talks)
  on('ui.render', ($, e) => { const { Text } = $.ui.resolve(e); return <Text>modes</Text> })
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await answer($, 'Listo, ya funciona la voz de Elena en el pie de la pantalla.')
  await w.clock.advance(200)
  const ui = await $.ui.mount(FOOTER)
  await ui.post({ isClicked: true }, { in: 'speedy:switch' })
  await ui.post({ isClicked: true }, { in: 'speedy:switch' })
  expect(w.written.map(one => one.text)).toEqual(['play', 'pause', 'play'])
  expect(w.spoken.length).toBe(1)
  talks.on = false
  await w.clock.advance(200)
  await ui.unmount()
})


/**
 * Every button in every state: starting from a narration under way, each row clicks the footer's
 * controls in order and states what reaches speak.ps1 (the words in its pause file, after the
 * `play` it starts with), how many times the voice was started, and what the footer shows last.
 * `end` lets the voice finish first, so the row starts from a narration read to its end.
 */
const BUTTONS: ReadonlyArray<{ name: string; steps: ReadonlyArray<'play' | 'switch' | 'end'>; words: string[]; starts: number; last: string; speaker: string }> = [
  { name: 'reading: play pauses', steps: ['play'], words: ['pause'], starts: 1, last: ' ⏵ ', speaker: ' 🔊 ' },
  { name: 'reading: play twice pauses and goes on', steps: ['play', 'play'], words: ['pause', 'play'], starts: 1, last: ' ⏸︎ ', speaker: ' 🔊 ' },
  { name: 'reading: the speaker pauses, and play goes on with it off', steps: ['switch', 'play'], words: ['pause', 'play'], starts: 1, last: ' ⏸︎ ', speaker: ' 🔇 ' },
  { name: 'reading: the speaker off and on goes on', steps: ['switch', 'switch'], words: ['pause', 'play'], starts: 1, last: ' ⏸︎ ', speaker: ' 🔊 ' },
  { name: 'paused: the speaker off and on stays paused', steps: ['play', 'switch', 'switch'], words: ['pause'], starts: 1, last: ' ⏵ ', speaker: ' 🔊 ' },
  { name: 'paused: the speaker off and on, then play goes on', steps: ['play', 'switch', 'switch', 'play'], words: ['pause', 'play'], starts: 1, last: ' ⏸︎ ', speaker: ' 🔊 ' },
  { name: 'read to its end: play reads it again', steps: ['end', 'play'], words: [], starts: 2, last: ' ⏸︎ ', speaker: ' 🔊 ' },
  { name: 'read to its end: the speaker off, play reads it again all the same', steps: ['end', 'switch', 'play'], words: [], starts: 2, last: ' ⏸︎ ', speaker: ' 🔇 ' },
  { name: 'read to its end: the speaker off and on, play shows', steps: ['end', 'switch', 'switch'], words: [], starts: 1, last: ' ⏵ ', speaker: ' 🔊 ' },
  { name: 'read to its end: off, on, play reads it again', steps: ['end', 'switch', 'switch', 'play'], words: [], starts: 2, last: ' ⏸︎ ', speaker: ' 🔊 ' },
]

for (const row of BUTTONS) {
  test(`buttons, ${row.name}`, { timeoutMs: 30000 }, async ($, on) => {
    const talks = { on: true }
    const w = world(on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', talks)
    on('ui.render', ($, e) => { const { Text } = $.ui.resolve(e); return <Text>modes</Text> })
    await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
    await answer($, 'Listo, ya funciona la voz de Elena en el pie de la pantalla.')
    await w.clock.advance(200)
    const ui = await $.ui.mount(FOOTER)
    for (const step of row.steps) {
      if (step === 'end') {
        talks.on = false
        await w.clock.advance(200)
        talks.on = true
      } else {
        await ui.post({ isClicked: true }, { in: `speedy:${step}` })
        await w.clock.advance(200)
      }
    }
    // Each narration starts by writing `play` to a pause file of its own: those are left out.
    const words = w.written.filter((one, index) => !(one.text === 'play' && w.written.findIndex(first => first.path === one.path) === index)).map(one => one.text)
    expect(words).toEqual(row.words)
    expect(w.spoken.length).toBe(row.starts)
    const play = await ui.find({ type: 'Text', in: 'speedy:play' })
    expect(play?.text).toBe(row.last)
    // The speaker off only keeps the answers from being read on their own: play is never gray for it.
    expect(play?.props.color === '#495057').toBe(false)
    expect((await ui.find({ type: 'Text', in: 'speedy:switch' }))?.text).toBe(row.speaker)
    talks.on = false
    await w.clock.advance(200)
    await ui.unmount()
  })
}

/** A session with the footer drawn, the voice done talking at once. */
async function footerSession ($: Engine, on: On, store: Record<string, unknown>, clipboard = '', mic = { on: false } as { on: boolean; endsOnStop?: boolean }, polish = { reply: '', sent: [] as string[] }, system: 'windows' | 'mac' = 'windows', talks = { on: false }, reply = '') {
  const w = world(on, store, reply, talks, clipboard, mic, polish, true, { on: false }, system)
  on('ui.render', ($, e) => { const { Text } = $.ui.resolve(e); return <Text>modes</Text> })
  on('ui.toast', (_, e) => { TOASTS.push(e.text); PLACED.push({ text: e.text, place: e.place, key: e.key, timeoutMs: e.timeoutMs }); return { value: undefined } })
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  return { w, ui: await $.ui.mount(FOOTER) }
}

/** The answers a session whose narrations play in the popup ends, one after another, and what was made of each. */
async function readingSession ($: Engine, on: On, store: Record<string, unknown> = {}) {
  on('fs.stat', (_, e) => {
    if (!e.path.endsWith('.mp3')) throw new Error('ENOENT')
    return { value: { kind: 'file', size: 1, mtimeMs: 0, isLink: false } }
  })
  on('prompt.submit', (_, e) => ({ text: e.text }))
  const session = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, ...store })
  const ended = async (text: string) => { await answer($, text); await session.w.clock.advance(300) }
  /** The first word of each narration made, in order. */
  const made = () => session.w.spoken.flatMap(env => env.NARRATOR_TEXT ? [env.NARRATOR_TEXT.split(' ')[0]] : [])
  return { ...session, ended, made }
}
const FIRST = 'Primera respuesta, que se lee en voz alta por la voz de Elena.'
const SECOND = 'Segunda respuesta, que se lee cuando la de antes termina.'
const THIRD = 'Tercera respuesta, que se lee la última de las tres.'
const FOURTH = 'Cuarta respuesta, que se lee después de las tres.'

test('an answer that ends while another is read waits for it: read in order, as each one before ends or its popup is closed', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui, ended, made } = await readingSession($, on)
  SPEAKER.makes = true
  VIEWER.stays = true
  try {
    await ended(FIRST)
    await ended(SECOND)
    await ended(THIRD)
    // The first goes on sounding in its popup, and nothing else is made.
    expect([made(), VIEWER.open]).toEqual([['Primera'], 1])
    // Paused, it is still being listened to: the ones after wait.
    VIEWER.next.push('media paused')
    await w.clock.advance(300)
    expect(made()).toEqual(['Primera'])
    VIEWER.next.push('media playing')
    await w.clock.advance(300)
    // Its sound over, the next one takes its popup's place.
    VIEWER.next.push('media ended')
    await w.clock.advance(600)
    expect([made(), VIEWER.open]).toEqual([['Primera', 'Segunda'], 1])
    // Its popup closed by the person: the one after goes on.
    VIEWER.stays = false
    await w.clock.advance(600)
    expect([made(), VIEWER.open]).toEqual([['Primera', 'Segunda', 'Tercera'], 0])
  } finally {
    SPEAKER.makes = false
    VIEWER.stays = false
    VIEWER.next.length = 0
  }
  await ui.unmount()
})

/** The terminal of a session gets or loses the focus: the engine's own value, looked at again now and then. */
const TERMINAL: { focus: 'focused' | 'blurred' | 'unknown'; front: string | undefined; said: string[]; fails: boolean; isSlow: boolean; fronts: string[] } = { focus: 'unknown', front: undefined, said: [], fails: false, isSlow: false, fronts: [] }
const heldFocus = (on: On) => {
  Object.assign(TERMINAL, { focus: 'focused', front: undefined, said: [], fails: false, isSlow: false, fronts: [] })
  on('state.get', { plugin: 'engine', key: 'focus' }, () => ({ value: { value: TERMINAL.focus, version: 1 } }))
}
const focusTold = async (w: { clock: { advance: (ms: number) => Promise<void> } }, focus: 'focused' | 'blurred') => {
  TERMINAL.focus = focus
  await w.clock.advance(1100)
}

test('the popups are told whether the person is in this terminal: a file of the session’s says here or away, and goes as it ends', { timeoutMs: 30000 }, async ($, on) => {
  heldFocus(on)
  const removed: string[] = []
  on('fs.remove', (_, e) => { removed.push(asWritten(e.path)); return { value: undefined } })
  const { w, ui, ended } = await readingSession($, on)
  SPEAKER.makes = true
  VIEWER.stays = true
  try {
    await ended(FIRST)
    const popup = w.spoken.at(-1) ?? {}
    const file = asWritten(popup.SPEEDY_HERE ?? '')
    expect(file).toMatch(/\/\.claude\/speedy-code\/here-[0-9a-f-]{36}\.txt$/)
    // What the session says in its file, and beside it.
    expect(TERMINAL.said).toEqual(['here', 'front '])
    await focusTold(w, 'blurred')
    await w.clock.advance(50)
    // Back, no popup is the one in front any more: the terminal is.
    await focusTold(w, 'focused')
    await w.clock.advance(50)
    expect(TERMINAL.said).toEqual(['here', 'front ', 'away', 'here', 'front '])
    // An answer read comes by itself: it opens out of sight while the person is in any other program.
    expect([popup.SPEEDY_CAME, w.written.find(one => one.path === asWritten(popup.SPEEDY_CONTROL ?? ''))?.text]).toEqual(['1', 'play'])
    VIEWER.stays = false
    await w.clock.advance(300)
    // The popup's own control file goes with it.
    expect(removed).toContain(asWritten(popup.SPEEDY_CONTROL ?? ''))
    await $.session.end({ reason: 'prompt_input_exit', sessionId: 'a1b2-c3', resume: { id: 'a1b2-c3' } })
    expect(removed.filter(path => path.startsWith(file))).toEqual([file, `${file}.front`])
  } finally {
    SPEAKER.makes = false
    VIEWER.stays = false
  }
  await ui.unmount()
})

test('an answer that ends while the person is elsewhere opens paused, and so do the ones that wait for it; once they press play, those are read on', { timeoutMs: 30000 }, async ($, on) => {
  heldFocus(on)
  const { w, ui, ended, made } = await readingSession($, on)
  SPEAKER.makes = true
  VIEWER.stays = true
  const controls = () => w.spoken.flatMap(env => env.SPEEDY_CONTROL ? [w.written.find(one => one.path === asWritten(env.SPEEDY_CONTROL ?? ''))?.text] : [])
  try {
    await focusTold(w, 'blurred')
    await ended(FIRST)
    await ended(SECOND)
    // They come back: what ended without them is there, paused, and the footer offers to play it.
    await focusTold(w, 'focused')
    await w.clock.advance(300)
    expect([made(), controls()]).toEqual([['Primera'], ['pause']])
    expect((await ui.find({ type: 'Text', in: 'speedy:play' }))?.text).toContain('⏵')
    // What sounds again by itself, as they are back, is no press: the next one still waits for one.
    VIEWER.next.push('media back')
    await w.clock.advance(300)
    expect((await ui.find({ type: 'Text', in: 'speedy:play' }))?.text).toContain('⏸')
    VIEWER.next.push('media ended')
    await w.clock.advance(600)
    expect([made(), controls()]).toEqual([['Primera', 'Segunda'], ['pause', 'pause']])
    // Away again, the third ends; back, they press play on the second: the third is read after it.
    await focusTold(w, 'blurred')
    await ended(THIRD)
    await focusTold(w, 'focused')
    VIEWER.next.push('media playing')
    await w.clock.advance(300)
    VIEWER.next.push('media ended')
    await w.clock.advance(600)
    expect([made(), controls()]).toEqual([['Primera', 'Segunda', 'Tercera'], ['pause', 'pause', 'play']])
  } finally {
    SPEAKER.makes = false
    VIEWER.stays = false
    VIEWER.next.length = 0
  }
  await w.clock.advance(300)
  await ui.unmount()
})

test('an answer that ends with the person here takes the place of one that waits unplayed, before the late ones; its audio ready with them gone, it waits too', { timeoutMs: 30000 }, async ($, on) => {
  heldFocus(on)
  const { w, ui, ended, made } = await readingSession($, on)
  SPEAKER.makes = true
  VIEWER.stays = true
  const controls = () => w.spoken.flatMap(env => env.SPEEDY_CONTROL ? [w.written.find(one => one.path === asWritten(env.SPEEDY_CONTROL ?? ''))?.text] : [])
  try {
    await focusTold(w, 'blurred')
    await ended(FIRST)
    await ended(SECOND)
    await focusTold(w, 'focused')
    await ended(THIRD)
    await w.clock.advance(300)
    expect([made(), controls()]).toEqual([['Primera', 'Tercera'], ['pause', 'play']])
    // It sounds by itself, no press: the late one after it is there paused all the same.
    VIEWER.next.push('media ended')
    await w.clock.advance(600)
    expect([made(), controls()]).toEqual([['Primera', 'Tercera', 'Segunda'], ['pause', 'play', 'pause']])
    // One that ended with them here, its audio made while they went elsewhere.
    SPEAKER.isSlow = true
    await ended(FOURTH)
    await focusTold(w, 'blurred')
    SPEAKER.isSlow = false
    await w.clock.advance(600)
    expect([made(), controls()]).toEqual([['Primera', 'Tercera', 'Segunda', 'Cuarta'], ['pause', 'play', 'pause', 'pause']])
  } finally {
    SPEAKER.makes = false
    SPEAKER.isSlow = false
    VIEWER.stays = false
    VIEWER.next.length = 0
  }
  await w.clock.advance(300)
  await ui.unmount()
})

test('a terminal that tells nothing of its window: an answer its popup says came late waits paused, and the ones that end meanwhile wait too', { timeoutMs: 30000 }, async ($, on) => {
  heldFocus(on)
  const { w, ui, ended, made } = await readingSession($, on)
  SPEAKER.makes = true
  VIEWER.stays = true
  const controls = () => w.spoken.flatMap(env => env.SPEEDY_CONTROL ? [w.written.findLast(one => one.path === asWritten(env.SPEEDY_CONTROL ?? ''))?.text] : [])
  const play = async () => (await ui.find({ type: 'Text', in: 'speedy:play' }))?.text
  try {
    // herdr minimized: the session was told nothing, the popup sees it.
    VIEWER.says = 'media late\r\nterminal away\r\n'
    await ended(FIRST)
    await w.clock.advance(300)
    expect([made(), controls(), await play()]).toEqual([['Primera'], ['pause'], expect.stringContaining('⏵')])
    await ended(SECOND)
    await w.clock.advance(300)
    expect(made()).toEqual(['Primera'])
    // Back in the terminal, one that ends takes the place of the one nobody played.
    VIEWER.says = ''
    VIEWER.next.push('terminal here')
    await w.clock.advance(300)
    await ended(THIRD)
    await w.clock.advance(300)
    expect([made(), controls()]).toEqual([['Primera', 'Tercera'], ['pause', 'play']])
    // The popup that saw them go is over: what it saw goes with it.
    VIEWER.next.push('terminal away')
    await w.clock.advance(300)
    VIEWER.stays = false
    await w.clock.advance(600)
    expect([made(), controls().at(-1)]).toEqual([['Primera', 'Tercera', 'Segunda'], 'pause'])
    await w.clock.advance(600)
    await ended(FOURTH)
    expect([made().at(-1), controls().at(-1)]).toEqual(['Cuarta', 'play'])
  } finally {
    SPEAKER.makes = false
    VIEWER.stays = false
    VIEWER.says = ''
    VIEWER.next.length = 0
  }
  await w.clock.advance(300)
  await ui.unmount()
})

test('the answers that end before the first one’s popup says the person is not there wait with it: none takes its place unseen', { timeoutMs: 30000 }, async ($, on) => {
  heldFocus(on)
  const { w, ui, ended, made } = await readingSession($, on)
  SPEAKER.makes = true
  SPEAKER.isSlow = true
  VIEWER.stays = true
  const controls = () => w.spoken.flatMap(env => env.SPEEDY_CONTROL ? [w.written.findLast(one => one.path === asWritten(env.SPEEDY_CONTROL ?? ''))?.text] : [])
  try {
    // herdr minimized: the session is told nothing.
    VIEWER.says = 'media late\r\nterminal away\r\n'
    await ended(FIRST)
    await ended(SECOND)
    await ended(THIRD)
    SPEAKER.isSlow = false
    await w.clock.advance(1200)
    expect([made(), controls()]).toEqual([['Primera'], ['pause']])
    // They come, and play it: the ones after it are read as it ends.
    VIEWER.says = ''
    VIEWER.next.push('terminal here', 'media playing')
    await w.clock.advance(400)
    VIEWER.next.push('media ended')
    await w.clock.advance(600)
    expect([made(), controls().at(-1)]).toEqual([['Primera', 'Segunda'], 'play'])
  } finally {
    SPEAKER.makes = false
    SPEAKER.isSlow = false
    VIEWER.stays = false
    VIEWER.says = ''
    VIEWER.next.length = 0
  }
  await w.clock.advance(600)
  await ui.unmount()
})

test('the person gone while an answer is made: the ones that ended meanwhile, with them here, wait with it', { timeoutMs: 30000 }, async ($, on) => {
  heldFocus(on)
  const { w, ui, ended, made } = await readingSession($, on)
  SPEAKER.makes = true
  SPEAKER.isSlow = true
  VIEWER.stays = true
  try {
    await ended(FIRST)
    await ended(SECOND)
    await ended(THIRD)
    await focusTold(w, 'blurred')
    SPEAKER.isSlow = false
    await w.clock.advance(1200)
    expect(made()).toEqual(['Primera'])
  } finally {
    SPEAKER.makes = false
    SPEAKER.isSlow = false
    VIEWER.stays = false
  }
  await w.clock.advance(600)
  await ui.unmount()
})

test('an answer that ends while the person is in a popup of this session is read as always: they are here', { timeoutMs: 30000 }, async ($, on) => {
  heldFocus(on)
  const { w, ui, ended } = await readingSession($, on)
  TERMINAL.front = '4321'
  SPEAKER.makes = true
  try {
    await focusTold(w, 'blurred')
    await ended(FIRST)
    const control = asWritten(w.spoken.at(-1)?.SPEEDY_CONTROL ?? '')
    expect(w.written.find(one => one.path === control)?.text).toBe('play')
  } finally {
    SPEAKER.makes = false
  }
  await w.clock.advance(300)
  await ui.unmount()
})

test('a popup that ends in front takes its process from beside the session’s file: the person is no longer there', { timeoutMs: 30000 }, async ($, on) => {
  heldFocus(on)
  const { w, ui, ended } = await readingSession($, on)
  SPEAKER.makes = true
  VIEWER.stays = true
  const control = () => w.written.find(one => one.path === asWritten(w.spoken.at(-1)?.SPEEDY_CONTROL ?? ''))?.text
  try {
    await ended(FIRST)
    await focusTold(w, 'blurred')
    TERMINAL.front = '4321'
    VIEWER.stays = false
    await w.clock.advance(300)
    expect([control(), TERMINAL.front]).toEqual(['play', ''])
    VIEWER.stays = true
    await ended(SECOND)
    expect(control()).toBe('pause')
  } finally {
    SPEAKER.makes = false
    VIEWER.stays = false
  }
  await w.clock.advance(300)
  await ui.unmount()
})

test('a session that starts with the person elsewhere: its first answer waits for them, paused', { timeoutMs: 30000 }, async ($, on) => {
  heldFocus(on)
  TERMINAL.focus = 'blurred'
  const { w, ui, ended } = await readingSession($, on)
  SPEAKER.makes = true
  try {
    await ended(FIRST)
    const control = asWritten(w.spoken.at(-1)?.SPEEDY_CONTROL ?? '')
    expect([TERMINAL.said[0], w.written.find(one => one.path === control)?.text]).toEqual(['away', 'pause'])
  } finally {
    SPEAKER.makes = false
  }
  await w.clock.advance(300)
  await ui.unmount()
})

test('a popup in front that ends just before the session leaves no file behind', { timeoutMs: 30000 }, async ($, on) => {
  heldFocus(on)
  on('fs.remove', (_, e) => { if (e.path.endsWith('.front')) TERMINAL.fronts.push(`remove ${asWritten(e.path)}`); return { value: undefined } })
  const { w, ui, ended } = await readingSession($, on)
  SPEAKER.makes = true
  VIEWER.stays = true
  try {
    await ended(FIRST)
    await focusTold(w, 'blurred')
    TERMINAL.front = '4321'
    TERMINAL.fronts.length = 0
    TERMINAL.isSlow = true
    VIEWER.stays = false
    // The popup is over, and the file beside the session's being read.
    await w.clock.advance(150)
    const over = $.session.end({ reason: 'prompt_input_exit', sessionId: 'a1b2-c3', resume: { id: 'a1b2-c3' } })
    await w.clock.advance(300)
    await over
    await w.clock.advance(300)
    expect(TERMINAL.fronts.at(-1)).toMatch(/^remove .+here-[0-9a-f-]{36}\.txt\.front$/)
    expect(TERMINAL.fronts.filter(one => !/here-/.test(one))).toEqual([])
  } finally {
    TERMINAL.isSlow = false
    SPEAKER.makes = false
    VIEWER.stays = false
  }
  await ui.unmount()
})

test('a focus the session’s file could not take is written at the next look; while none can be, the person is here', { timeoutMs: 30000 }, async ($, on) => {
  heldFocus(on)
  const { w, ui, ended } = await readingSession($, on)
  SPEAKER.makes = true
  try {
    TERMINAL.fails = true
    await focusTold(w, 'blurred')
    await ended(FIRST)
    const control = asWritten(w.spoken.at(-1)?.SPEEDY_CONTROL ?? '')
    expect([TERMINAL.said, w.written.find(one => one.path === control)?.text]).toEqual([['here', 'front '], 'play'])
    TERMINAL.fails = false
    await w.clock.advance(1100)
    expect(TERMINAL.said).toEqual(['here', 'front ', 'away'])
  } finally {
    SPEAKER.makes = false
    TERMINAL.fails = false
  }
  await w.clock.advance(300)
  await ui.unmount()
})

for (const [where, system] of [['in its popup', undefined], ['with no popup', 'mac']] as const) {
  test(`an answer that ends with the person here while a late one is still being made takes its place once it is there, ${where}`, { timeoutMs: 30000 }, async ($, on) => {
    heldFocus(on)
    const talks = { on: true }
    const { w, ui } = system ? await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', undefined, undefined, system, talks) : await readingSession($, on)
    const said = () => w.spoken.flatMap(env => env.NARRATOR_TEXT ? [env.NARRATOR_TEXT.split(' ')[0]] : [])
    SPEAKER.makes = !system
    SPEAKER.isSlow = true
    VIEWER.stays = true
    try {
      await focusTold(w, 'blurred')
      await answer($, FIRST)
      await w.clock.advance(200)
      await focusTold(w, 'focused')
      await answer($, SECOND)
      await w.clock.advance(200)
      expect(said()).toEqual(['Primera'])
      SPEAKER.isSlow = false
      await w.clock.advance(600)
      expect(said()).toEqual(['Primera', 'Segunda'])
      expect((await ui.find({ type: 'Text', in: 'speedy:play' }))?.text).toContain('⏸')
    } finally {
      talks.on = false
      SPEAKER.makes = SPEAKER.isSlow = VIEWER.stays = false
    }
    await w.clock.advance(300)
    await ui.unmount()
  })
}

test('with no popup an answer waits for the voice too, and one stopped while it is made leaves its place to the next', { timeoutMs: 30000 }, async ($, on) => {
  const talks = { on: true }
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', undefined, undefined, 'mac', talks)
  const said = () => w.spoken.flatMap(env => env.NARRATOR_TEXT ? [env.NARRATOR_TEXT.split(' ')[0]] : [])
  await answer($, FIRST)
  await w.clock.advance(200)
  await answer($, SECOND)
  await w.clock.advance(200)
  expect(said()).toEqual(['Primera'])
  SPEAKER.isSlow = true
  try {
    talks.on = false
    await w.clock.advance(300)
    expect(said()).toEqual(['Primera', 'Segunda'])
    // The second is being made: ⏸ ends it, and the third, which came meanwhile, is read.
    await answer($, THIRD)
    await w.clock.advance(200)
    expect(said()).toEqual(['Primera', 'Segunda'])
    await ui.post({ isClicked: true }, { in: 'speedy:play' })
    await w.clock.advance(200)
    expect(said()).toEqual(['Primera', 'Segunda', 'Tercera'])
  } finally {
    SPEAKER.isSlow = false
  }
  await w.clock.advance(300)
  await ui.unmount()
})

test('a narration the person presses still takes the place of the one sounding at once, and the answers waiting go on after it', { timeoutMs: 30000 }, async ($, on) => {
  on('fs.list', (_, e) => ({ value: e.path.replace(/\\/g, '/').includes('speedy-code/audio') ? [{ name: 'Guardado-26-11-19_20-30-00.mp3', kind: 'file', size: 1, mtimeMs: 0, isLink: false }] : [] }))
  const { w, ui, ended, made } = await readingSession($, on)
  SPEAKER.makes = true
  VIEWER.stays = true
  try {
    await ended(FIRST)
    await ended(SECOND)
    await ui.post({ isClicked: true }, { in: 'speedy:clip' })
    const band = await $.ui.mount(BAND)
    await band.post({ isClicked: true }, { in: 'speedy:clip-play:0' })
    await w.clock.advance(300)
    expect(w.spoken.at(-1)?.SPEEDY_FILE).toContain('Guardado-')
    expect([made(), VIEWER.open]).toEqual([['Primera'], 1])
    VIEWER.next.push('media ended')
    await w.clock.advance(600)
    expect(made()).toEqual(['Primera', 'Segunda'])
    await band.unmount()
  } finally {
    SPEAKER.makes = false
    VIEWER.stays = false
    VIEWER.next.length = 0
  }
  await w.clock.advance(300)
  await ui.unmount()
})

test('a sound or a video the person opens takes the voice: the answers wait for its end, or its popup’s, and none closes it', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui, ended, made } = await readingSession($, on)
  const tree = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 48 }, surface: 'terminal' })
  const shown = () => w.spoken.flatMap(env => env.SPEEDY_FILE ? [/([^\\/-]+)[^\\/]*$/.exec(env.SPEEDY_FILE)?.[1]] : [])
  SPEAKER.makes = true
  VIEWER.stays = true
  try {
    await ended(FIRST)
    await ended(SECOND)
    // Opened while the first is read, it takes its place, and the second goes on waiting.
    await openRow(tree, 'C:/datos/video.mp4')
    await w.clock.advance(1000)
    expect([made(), shown().at(-1), VIEWER.open]).toEqual([['Primera'], 'video.mp4', 1])
    VIEWER.media.push('media paused')
    await w.clock.advance(500)
    expect(made()).toEqual(['Primera'])
    // Its end lets the next one be read, in its place.
    VIEWER.media.push('media ended')
    await w.clock.advance(1000)
    expect([made(), shown().at(-1), VIEWER.open]).toEqual([['Primera', 'Segunda'], 'Segunda', 1])
    // Played again as an answer waits, it takes the voice again: that one is not read over it.
    VIEWER.media.push('media ended', 'media playing')
    await openRow(tree, 'C:/datos/tercero.mp4')
    await w.clock.advance(800)
    await ended(THIRD)
    await w.clock.advance(500)
    expect([made(), shown().at(-1), VIEWER.open]).toEqual([['Primera', 'Segunda'], 'tercero.mp4', 1])
    // An arrow from a video to a picture: nothing sounds any more, and the one that waited is read beside it.
    await openRow(tree, 'C:/datos/otro.mp4')
    await w.clock.advance(600)
    expect([made(), shown().at(-1), VIEWER.open]).toEqual([['Primera', 'Segunda'], 'otro.mp4', 1])
    VIEWER.media.push(`next ${btoa('C:\\datos\\foto.png')}`)
    await w.clock.advance(1500)
    expect([made(), shown().slice(-2), VIEWER.open]).toEqual([['Primera', 'Segunda', 'Tercera'], ['foto.png', 'Tercera'], 2])
  } finally {
    SPEAKER.makes = false
    VIEWER.stays = false
    VIEWER.media.length = 0
  }
  await w.clock.advance(300)
  await tree.unmount()
  await ui.unmount()
})

test('a video played again after its end takes the voice from the answer being made, and the one that waits is not read over it', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui, made } = await readingSession($, on)
  const tree = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 48 }, surface: 'terminal' })
  SPEAKER.makes = true
  VIEWER.stays = true
  try {
    await openRow(tree, 'C:/datos/video.mp4')
    await w.clock.advance(500)
    VIEWER.media.push('media ended')
    await w.clock.advance(500)
    SPEAKER.isSlow = true
    await answer($, FIRST)
    await w.clock.advance(100)
    await answer($, SECOND)
    await w.clock.advance(100)
    expect(made()).toEqual(['Primera'])
    VIEWER.media.push('media playing')
    await w.clock.advance(800)
    SPEAKER.isSlow = false
    await w.clock.advance(2000)
    expect([made(), VIEWER.open]).toEqual([['Primera'], 1])
    VIEWER.media.push('media ended')
    await w.clock.advance(1500)
    expect(made()).toEqual(['Primera', 'Segunda'])
  } finally {
    SPEAKER.makes = false
    SPEAKER.isSlow = false
    VIEWER.stays = false
    VIEWER.media.length = 0
  }
  await w.clock.advance(300)
  await tree.unmount()
  await ui.unmount()
})

test('🧹 ends the narration being made too: its popup does not come up after the others went', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui, made } = await readingSession($, on)
  SPEAKER.makes = true
  SPEAKER.isSlow = true
  try {
    await answer($, FIRST)
    await w.clock.advance(100)
    expect(made()).toEqual(['Primera'])
    await ui.post({ isClicked: true }, { in: 'speedy:closeall' })
    SPEAKER.isSlow = false
    await w.clock.advance(3000)
    expect(w.spoken.some(env => env.SPEEDY_FILE)).toBe(false)
  } finally {
    SPEAKER.makes = false
    SPEAKER.isSlow = false
  }
  await ui.unmount()
})

test('a narration the model never writes is given up after a while: the answers waiting are read', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui, ended, made } = await readingSession($, on)
  let hear = () => {}
  MODEL.deaf = new Promise(resolve => { hear = resolve })
  try {
    await ended(`${FIRST} `.repeat(60))
    await ended(SECOND)
    await w.clock.advance(60000)
    expect(made()).toEqual([])
    await w.clock.advance(31000)
    expect(made()).toEqual(['Segunda'])
  } finally {
    MODEL.deaf = undefined
    hear()
  }
  await w.clock.advance(300)
  await ui.unmount()
})

test('an answer that ends just as a press puts another sound in place of the one before waits for that one', { timeoutMs: 30000 }, async ($, on) => {
  on('fs.list', (_, e) => ({ value: e.path.replace(/\\/g, '/').includes('speedy-code/audio') ? [{ name: 'Guardado-26-11-19_20-30-00.mp3', kind: 'file', size: 1, mtimeMs: 0, isLink: false }] : [] }))
  const { w, ui, made } = await readingSession($, on)
  SPEAKER.makes = true
  VIEWER.stays = true
  try {
    await ui.post({ isClicked: true }, { in: 'speedy:clip' })
    const band = await $.ui.mount(BAND)
    let open = () => {}
    PLAY_WRITE.gate = new Promise(resolve => { open = resolve })
    PLAY_WRITE.waits = 0
    const press = band.post({ isClicked: true }, { in: 'speedy:clip-play:0' })
    for (let tries = 0; tries < 50 && PLAY_WRITE.waits === 0; tries += 1) await realWait(10)
    await answer($, FIRST)
    await realWait(50)
    open()
    await press
    await w.clock.advance(300)
    expect(w.spoken.at(-1)?.SPEEDY_FILE).toContain('Guardado-')
    expect([made(), VIEWER.open]).toEqual([[], 1])
    VIEWER.next.push('media ended')
    await w.clock.advance(600)
    expect([made(), VIEWER.open]).toEqual([['Primera'], 1])
    await band.unmount()
  } finally {
    PLAY_WRITE.gate = undefined
    SPEAKER.makes = false
    VIEWER.stays = false
    VIEWER.next.length = 0
  }
  await w.clock.advance(300)
  await ui.unmount()
})

test('a background task’s notification leaves the voice and the answers waiting; the person’s own prompt silences them', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui, ended, made } = await readingSession($, on)
  SPEAKER.makes = true
  VIEWER.stays = true
  try {
    await ended(FIRST)
    await $.prompt.submit({ text: '<task-notification>done</task-notification>', origin: { kind: 'task-notification' }, wait: false })
    await w.clock.advance(300)
    expect(VIEWER.open).toBe(1)
    await ended(SECOND)
    await $.prompt.submit({ text: 'otra cosa', origin: { kind: 'composer' }, wait: false })
    await w.clock.advance(300)
    expect([made(), VIEWER.open]).toEqual([['Primera'], 0])
    // Nothing is left waiting: the next answer is the one read.
    await ended(THIRD)
    expect(made()).toEqual(['Primera', 'Tercera'])
  } finally {
    SPEAKER.makes = false
    VIEWER.stays = false
  }
  await w.clock.advance(300)
  await ui.unmount()
})

test('the narrator switched off, /speedy stop and 🧹 forget the answers waiting', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui, ended, made } = await readingSession($, on)
  const quiets: Array<() => Promise<unknown>> = [
    async () => { await ui.post({ isClicked: true }, { in: 'speedy:switch' }); await ui.post({ isClicked: true }, { in: 'speedy:switch' }) },
    () => $.command.run({ command: 'speedy', args: 'stop', origin: { kind: 'composer' }, presentation: { isFullscreen: false, columns: 100 } }),
    () => ui.post({ isClicked: true }, { in: 'speedy:closeall' })
  ]
  SPEAKER.makes = true
  try {
    for (const quiet of quiets) {
      const before = made().length
      VIEWER.stays = true
      await ended(FIRST)
      await ended(SECOND)
      await quiet()
      await w.clock.advance(300)
      VIEWER.stays = false
      await w.clock.advance(600)
      expect(made().slice(before)).not.toContain('Segunda')
    }
  } finally {
    SPEAKER.makes = false
    VIEWER.stays = false
  }
  await ui.unmount()
})

test('the audios are kept by repository: 📎 lists, keeps and clears only the ones of the repository the session works in', { timeoutMs: 30000 }, async ($, on) => {
  const place = { repo: 'C:\\www\\Mi App' as string | null, root: 'C:\\www\\Mi App\\src' }
  on('session.repo', () => ({ value: place.repo ? { root: place.repo, remote: null, internal: false, name: null } : null }))
  on('session.root', () => ({ value: place.root }))
  const audio = (name: string) => ({ name: `${name}-26-11-19_20-30-00.mp3`, kind: 'file' as const, size: 1, mtimeMs: 0, isLink: false })
  on('fs.list', (_, e) => {
    const folder = /speedy-code\/audio(.*)$/.exec(e.path.replace(/\\/g, '/'))?.[1]
    return { value: folder === `/${projectKey('C:\\www\\Mi App')}` ? [audio('De-aquí')] : folder === `/${projectKey('C:\\www\\otro')}` ? [audio('De-otro')] : folder === '' ? [audio('De-antes')] : [] }
  })
  CLEARED.length = 0
  const { w, ui, ended } = await readingSession($, on)
  const listed = async () => {
    await ui.post({ isClicked: true }, { in: 'speedy:clip' })
    const band = await $.ui.mount(BAND)
    const row = (await band.find({ type: 'Text', in: 'speedy:clip-name:0' }))?.text?.trim().split(' ')[0]
    const second = await band.find({ key: 'speedy:clip-name:1' })
    if (place.repo === null) await band.post({ isClicked: true }, { in: 'speedy:clip-clear' })
    await band.unmount()
    await ui.post({ isClicked: true }, { in: 'speedy:clip' })
    return [row, second === undefined]
  }
  await ended(FIRST)
  expect(w.spoken[0]?.NARRATOR_SAVE_AS?.replace(/\\/g, '/')).toMatch(/\/speedy-code\/audio\/c-www-mi-app-[0-9a-f]{8}\/Primera-[^/]+\.mp3$/)
  expect(await listed()).toEqual(['De-aquí', true])
  // In no repository, the folder the session works in.
  place.repo = null
  place.root = 'C:\\www\\otro'
  expect(await listed()).toEqual(['De-otro', true])
  expect(CLEARED.map(path => path.replace(/\\/g, '/').replace(/^.*\/speedy-code/, 'speedy-code'))).toEqual([`speedy-code/audio/${projectKey('C:\\www\\otro')}`])
  await ui.unmount()
})

test('a project’s folder of audios is named as its path, the same for every way of writing it', () => {
  // The same names in agy's test_speedy.py and OpenCode's history.test.ts.
  expect(projectKey('C:\\Users\\Sancho\\.claude\\local-mods')).toBe('c-users-sancho-claude-local-mods-f46a23bd')
  expect(projectKey('c:/users/sancho/.claude/local-mods/')).toBe('c-users-sancho-claude-local-mods-f46a23bd')
  expect(projectKey('/Users/ana/Canción nº 2')).toBe('users-ana-canción-nº-2-8823bdf3')
  expect(projectKey('/Users/ana/Cancio\u0301n')).toBe('users-ana-canción-e73dd9b7')
  expect(projectKey('/')).toBe('root-811c9dc5')
  // A path too long for a file name keeps its end.
  expect(projectKey(`/${'a'.repeat(200)}/fin`)).toBe(`${'a'.repeat(76)}-fin-c163d3ac`)
  // Two projects whose paths differ in their marks alone.
  expect([projectKey('C:\\www\\mi-app'), projectKey('C:\\www\\mi\\app')]).toEqual(['c-www-mi-app-dd9bccbd', 'c-www-mi-app-973f3c1b'])
})

test('clearing the history blanks the selection’s row too: nothing is left to read until another text is taken', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: { text: 'Hola, este es el texto que seleccioné en la terminal.' } }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-clear' })
  await w.clock.advance(200)
  await band.post({ isClicked: true }, { in: 'speedy:clip-read' })
  await w.clock.advance(200)
  expect(w.spoken.filter(env => env.NARRATOR_TEXT)).toEqual([])
  expect(TOASTS.at(-1)).toBe('speedy-code: seleccioná o copiá un texto primero.')
  await band.unmount()
  await ui.unmount()
})

test('the clip opens the menu; its first row reads the selection taken, and play reads it again', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: { text: 'Hola, este es el texto que seleccioné en la terminal.' } }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  // Opening the menu reads nothing yet.
  expect(w.spoken).toEqual([])
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-read' })
  await w.clock.advance(200)
  await band.unmount()
  await ui.post({ isClicked: true }, { in: 'speedy:play' })
  await w.clock.advance(200)
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual([
    'Hola, este es el texto que seleccioné en la terminal.',
    'Hola, este es el texto que seleccioné en la terminal.',
  ])
  await ui.unmount()
})

test('a selection read goes to the history at once: its row there shows ⏸, ⏵ and ▶, and the selection’s row stays ready for the next text', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: { text: 'Hola, este es el texto que seleccioné en la terminal.' } }))
  const talks = { on: true }
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', { on: false }, undefined, 'windows', talks)
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  const row = async () => (await band.find({ type: 'Text', in: 'speedy:clip-read' }))?.text
  const kept = async () => (await band.find({ type: 'Text', in: 'speedy:clip-play:0' }))?.text
  expect(await band.find({ key: 'speedy:clip-play:0' })).toBeUndefined()
  // The selection's text takes the press as its ▶ does.
  expect((await band.find({ type: 'Text', in: 'speedy:clip-name:read' }))?.text).toBe(' leer selección')
  await band.post({ isClicked: true }, { in: 'speedy:clip-name:read' })
  await w.clock.advance(300)
  // It is in the history as it starts, the first row there, and that row is the one playing.
  expect(await kept()).toBe(' ⏸︎ ')
  expect(await row()).toBe(' ▶ ')
  expect((await band.find({ type: 'Text', in: 'speedy:clip-name:0' }))?.text).toMatch(/Hola,-este-es/)
  // Its row pauses it and goes on, not a new reading.
  await band.post({ isClicked: true }, { in: 'speedy:clip-play:0' })
  await w.clock.advance(200)
  expect(await kept()).toBe(' ⏵ ')
  expect(w.spoken.length).toBe(1)
  await band.post({ isClicked: true }, { in: 'speedy:clip-play:0' })
  await w.clock.advance(200)
  expect(await kept()).toBe(' ⏸︎ ')
  // A press on the row's text does what one on its ▶ does: it pauses, and goes on.
  expect((await band.find({ type: 'Text', in: 'speedy:clip-name:0' }))?.text).toMatch(/Hola,-este-es/)
  await band.post({ isClicked: true }, { in: 'speedy:clip-name:0' })
  await w.clock.advance(200)
  expect(await kept()).toBe(' ⏵ ')
  await band.post({ isClicked: true }, { in: 'speedy:clip-name:0' })
  await w.clock.advance(200)
  expect(await kept()).toBe(' ⏸︎ ')
  expect(w.spoken.length).toBe(1)
  talks.on = false
  await w.clock.advance(500)
  expect(await kept()).toBe(' ▶ ')
  expect(await row()).toBe(' ▶ ')
  await band.unmount()
  await ui.unmount()
})

test('the 📎 menu with no narration kept says so, and clear is always there', { timeoutMs: 30000 }, async ($, on) => {
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  const band = await $.ui.mount(BAND)
  expect(await band.find({ type: 'Text', text: /Todavía no hay audios/ })).toBeDefined()
  // Borrar Historial, as the menus of copies and the popup of images call it.
  expect((await band.find({ type: 'Text', in: 'speedy:clip-clear' }))?.text).toBe(' 🗑️ Borrar Historial ')
  // The selection's row plays with ▶, as the narrations kept do; 📎 is in the title.
  expect((await band.find({ type: 'Text', in: 'speedy:clip-read' }))?.text).toBe(' ▶ ')
  expect((await band.find({ type: 'Text', in: 'speedy:clip-name:read' }))?.text).toBe(' leer selección')
  expect(await band.find({ type: 'Text', text: / 📎 Historial de Audios / })).toBeDefined()
  await band.unmount()
  await ui.unmount()
})

test('a dim bar sets the footer’s parts off: before the model, the narrator, the pen, reload and the folder', { timeoutMs: 30000 }, async ($, on) => {
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  // The drawing in order, each Client by its key and each bar as │.
  const drawn = (await ui.findAll({})).flatMap(element => element.type === 'Client' ? [String(element.key ?? '')] : element.type === 'Text' && element.text === '│' ? ['│'] : [])
  const before = (key: string) => drawn[drawn.indexOf(key) - 1]
  expect(before('speedy:model')).toBe('│')
  expect(drawn.slice(drawn.indexOf('speedy:mode'), drawn.indexOf('speedy:mode') + 4)).toEqual(['speedy:mode', 'speedy:focus', '│', 'speedy:switch'])
  expect(drawn.slice(drawn.indexOf('speedy:mics'), drawn.indexOf('speedy:mics') + 3)).toEqual(['speedy:mics', '│', 'speedy:polish'])
  // Send, the chats kept, /compact and a new chat, in that order, then the bar before reload.
  expect(drawn.slice(drawn.indexOf('speedy:send'), drawn.indexOf('speedy:send') + 6)).toEqual(['speedy:send', 'speedy:sessions', 'speedy:compact', 'speedy:new', '│', 'speedy:reload'])
  await ui.unmount()
})

test('the footer has no 👁️: the images copied are seen from ▾ beside 🖼️', { timeoutMs: 30000 }, async ($, on) => {
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  const missing = await ui.find({ type: 'Text', in: 'speedy:images' }).then(() => '', (error: unknown) => String(error))
  expect(missing).toMatch(/no Client keyed "speedy:images"/)
  expect((await ui.find({ type: 'Text', in: 'speedy:copied' }))?.text).toBe('▾ ')
  await ui.unmount()
})

test('a ▾ of its own sits right after its icon, as Windows Terminal draws + ▾; with Nerd Fonts it is a thin chevron', { timeoutMs: 30000 }, async ($, on) => {
  const labels = async (ui: { find: (query: { type: string, in: string }) => Promise<{ text?: string } | undefined> }) => {
    const said: string[] = []
    for (const key of ['speedy:paste', 'speedy:texts', 'speedy:image', 'speedy:copied', 'speedy:mic', 'speedy:mics']) said.push((await ui.find({ type: 'Text', in: key }))?.text ?? '')
    return said
  }
  const emoji = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, icons: 'emoji' })
  expect(await labels(emoji.ui)).toEqual([' 📥', '▾ ', ' 🖼️', '▾ ', ' 🎙️', '▾ '])
  await emoji.ui.unmount()
})

test('with Nerd Fonts a ▾ of its own is the thin chevron right after its icon’s glyph', { timeoutMs: 30000 }, async ($, on) => {
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, icons: 'nerd' })
  const said: string[] = []
  for (const key of ['speedy:paste', 'speedy:texts', 'speedy:copied', 'speedy:mics']) said.push((await ui.find({ type: 'Text', in: key }))?.text ?? '')
  expect(said).toEqual([nerdText(' 📥'), '\ueab4 ', '\ueab4 ', '\ueab4 '])
  await ui.unmount()
})

test('with nothing selected, the menu reads the clipboard', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, 'Texto que copié de otro lado, en el portapapeles.\r\n')
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-read' })
  await w.clock.advance(200)
  await band.unmount()
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual(['Texto que copié de otro lado, en el portapapeles.'])
  await ui.unmount()
})

test('the clipboard’s text there when the history was cleared is not read again: the menu opened anew still has nothing to read', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, 'Texto viejo, que ya estaba en el portapapeles.')
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-clear' })
  await w.clock.advance(200)
  await band.unmount()
  // Closed and opened again: the clipboard still holds the same text, and it is passed over.
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const again = await $.ui.mount(BAND)
  await again.post({ isClicked: true }, { in: 'speedy:clip-read' })
  await w.clock.advance(200)
  expect(w.spoken.filter(env => env.NARRATOR_TEXT)).toEqual([])
  expect(TOASTS.at(-1)).toBe('speedy-code: seleccioná o copiá un texto primero.')
  await again.unmount()
  await ui.unmount()
})

test('a text copied while the menu is open is read at once: the first row reads the clipboard as it is when pressed', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: undefined }))
  // The clipboard, which changes while the menu is open.
  CLIPBOARD.now = ''
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-read' })
  await w.clock.advance(200)
  expect(TOASTS.at(-1)).toBe('speedy-code: seleccioná o copiá un texto primero.')
  CLIPBOARD.now = 'Texto que copié de otro lado, en el portapapeles.'
  await band.post({ isClicked: true }, { in: 'speedy:clip-read' })
  await w.clock.advance(200)
  await w.clock.settle()
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual(['Texto que copié de otro lado, en el portapapeles.'])
  CLIPBOARD.now = undefined
  await band.unmount()
  await ui.unmount()
})

test('cutWhole: a text longer than a 📎 row reads is cut at the sentence end before the limit', () => {
  expect(cutWhole('Corto.')).toBe('Corto.')
  expect(WHOLE_READ).toBe(8000)
  const sentence = 'Esta es una oración del texto largo. '
  const long = sentence.repeat(300)
  const cut = cutWhole(long)
  expect(cut.length).toBeLessThanOrEqual(WHOLE_READ)
  expect(cut.endsWith('largo.')).toBe(true)
  // With no sentence end in its second half, at the limit.
  expect(cutWhole('a'.repeat(9000)).length).toBe(WHOLE_READ)
})

test('narrationAsk: an answer is told short when long; a whole text is read as it is, or translated whole; a summary is always asked', () => {
  const spanish = 'Este es el texto que quiero escuchar, con las palabras de siempre para que se sepa que es español. '
  const english = 'This is the text that I want to hear, with the words of the language so that it is known it is English. '
  expect(narrationAsk(spanish, 'es', 'Spanish')).toBeUndefined()
  expect(narrationAsk(spanish.repeat(40), 'es', 'Spanish')).toContain('two to four short sentences')
  expect(narrationAsk(spanish.repeat(40), 'es', 'Spanish', 'whole')).toBeUndefined()
  expect(narrationAsk(english.repeat(40), 'es', 'Spanish', 'whole')).toContain('Translate this reply into Spanish, faithfully and completely')
  expect(narrationAsk(spanish, 'es', 'Spanish', 'summary')).toContain('two to four short sentences')
})

test('leer selección reads the selection even after a text is copied; leer portapapeles reads the clipboard even with a selection there', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: { text: 'Hola, este es el texto que seleccioné en la terminal.' } }))
  CLIPBOARD.now = ''
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-read-clipboard' })
  await w.clock.settle()
  expect(TOASTS.at(-1)).toBe('speedy-code: copiá un texto primero.')
  CLIPBOARD.now = 'Texto que copié de otro lado, en el portapapeles.'
  await band.post({ isClicked: true }, { in: 'speedy:clip-read' })
  await w.clock.settle()
  await band.post({ isClicked: true }, { in: 'speedy:clip-name:read-clipboard' })
  await w.clock.settle()
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual([
    'Hola, este es el texto que seleccioné en la terminal.',
    'Texto que copié de otro lado, en el portapapeles.',
  ])
  CLIPBOARD.now = undefined
  await band.unmount()
  await ui.unmount()
})

test('a text selected while the 📎 menu is open is the one leer selección reads', { timeoutMs: 30000 }, async ($, on) => {
  let selected: string | undefined
  on('ui.selection', () => ({ value: selected === undefined ? undefined : { text: selected } }))
  CLIPBOARD.now = 'Texto que copié de otro lado, en el portapapeles.'
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  // Nothing selected as the menu opened; then a text is selected, and its row pressed.
  selected = 'Hola, este es el texto que seleccioné con el menú abierto.'
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-name:read' })
  await w.clock.settle()
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual(['Hola, este es el texto que seleccioné con el menú abierto.'])
  CLIPBOARD.now = undefined
  await band.unmount()
  await ui.unmount()
})

test('a 📎 row pressed shows a yellow ⏸ at once, while the text is read and its audio made; ⏸ pressed ends it', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: undefined }))
  CLIPBOARD.now = 'Texto que copié de otro lado, en el portapapeles.'
  CLIPBOARD.isSlow = true
  SPEAKER.isSlow = true
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await ui.post({ isClicked: true }, { in: 'speedy:clip' })
    await w.clock.advance(200)
    const sign = async (key: string) => {
      const band = await $.ui.mount(BAND)
      const found = await band.find({ type: 'Text', in: key })
      await band.unmount()
      return [found?.text, found?.props.color]
    }
    const press = async (key: string) => {
      const band = await $.ui.mount(BAND)
      await band.post({ isClicked: true }, { in: key })
      await band.unmount()
    }
    // From the press, before the clipboard is even read.
    await press('speedy:clip-name:read-clipboard')
    await w.clock.advance(50)
    expect(await sign('speedy:clip-read-clipboard')).toEqual([' ⏸︎ ', '#ffd43b'])
    // Read: it is the newest audio, its ⏸ yellow while the audio is made; the row that read is ready again.
    CLIPBOARD.isSlow = false
    await w.clock.advance(300)
    expect(w.spoken.length).toBe(1)
    expect(await sign('speedy:clip-play:0')).toEqual([' ⏸︎ ', '#ffd43b'])
    expect(await sign('speedy:clip-read-clipboard')).toEqual([' ▶ ', '#63e6be'])
    // ⏸ pressed while it is made ends it: ▶ again, and nothing plays after.
    await press('speedy:clip-play:0')
    await w.clock.advance(200)
    expect(await sign('speedy:clip-play:0')).toEqual([' ▶ ', '#63e6be'])
    SPEAKER.isSlow = false
    await w.clock.advance(500)
    expect(await sign('speedy:clip-play:0')).toEqual([' ▶ ', '#63e6be'])
    expect(w.spoken.length).toBe(1)
    // The row's own ⏸, pressed while the clipboard is still being read, ends it before anything is made.
    CLIPBOARD.isSlow = true
    await press('speedy:clip-read-clipboard')
    await w.clock.advance(50)
    expect(await sign('speedy:clip-read-clipboard')).toEqual([' ⏸︎ ', '#ffd43b'])
    await press('speedy:clip-read-clipboard')
    await w.clock.advance(50)
    expect(await sign('speedy:clip-read-clipboard')).toEqual([' ▶ ', '#63e6be'])
    CLIPBOARD.isSlow = false
    await w.clock.advance(500)
    expect(w.spoken.length).toBe(1)
    expect(await sign('speedy:clip-read-clipboard')).toEqual([' ▶ ', '#63e6be'])
    await ui.unmount()
  } finally {
    CLIPBOARD.isSlow = false
    SPEAKER.isSlow = false
    CLIPBOARD.now = undefined
  }
})

test('leer selección reads a long text whole, never told short; resumir selección tells even a short one in a few sentences', { timeoutMs: 30000 }, async ($, on) => {
  const long = 'Este es el texto que quiero escuchar entero, con las palabras de siempre para que se sepa que es español. '.repeat(40).trim()
  let selected = long
  on('ui.selection', () => ({ value: { text: selected } }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-read' })
  await w.clock.settle()
  expect(w.prompts).toEqual([])
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual([long])
  // The same text told short is a narration of its own: Haiku is asked, even for a short one.
  selected = 'Un texto corto que quiero que me resuma en pocas palabras para que sea más fácil.'
  await band.unmount()
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const menu = await $.ui.mount(BAND)
  await menu.post({ isClicked: true }, { in: 'speedy:clip-read-summary' })
  await w.clock.settle()
  expect(w.prompts.length).toBe(1)
  expect(w.prompts[0]).toContain('in two to four short sentences')
  expect(w.prompts[0]).toContain(selected)
  await menu.unmount()
  await ui.unmount()
})

test('the 📎 menu reads from three rows: leer selección, leer portapapeles, resumir selección; with labels on, the pointer on each shows what it does', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, {})
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  const text = async (key: string) => (await band.find({ type: 'Text', in: key }))?.text
  expect([await text('speedy:clip-read'), await text('speedy:clip-name:read')]).toEqual([' ▶ ', ' leer selección'])
  expect([await text('speedy:clip-read-clipboard'), await text('speedy:clip-name:read-clipboard')]).toEqual([' ▶ ', ' leer portapapeles'])
  expect([await text('speedy:clip-read-summary'), await text('speedy:clip-name:read-summary')]).toEqual([' ✦ ', ' resumir selección'])
  for (const tip of [' Lee Todo lo Marcado ', ' Lee Todo lo Último Copiado ', ' Lo Resume en Pocas Oraciones ']) {
    expect(Boolean(await band.find({ type: 'Text', text: tip }))).toBe(true)
  }
  await band.unmount()
  await ui.unmount()
})

test('the 📎 menu reads from three rows: leer selección, leer portapapeles, resumir selección; with labels off, none says it', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { labels: false })
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  const text = async (key: string) => (await band.find({ type: 'Text', in: key }))?.text
  expect([await text('speedy:clip-read'), await text('speedy:clip-name:read')]).toEqual([' ▶ ', ' leer selección'])
  expect([await text('speedy:clip-read-clipboard'), await text('speedy:clip-name:read-clipboard')]).toEqual([' ▶ ', ' leer portapapeles'])
  expect([await text('speedy:clip-read-summary'), await text('speedy:clip-name:read-summary')]).toEqual([' ✦ ', ' resumir selección'])
  for (const tip of [' Lee Todo lo Marcado ', ' Lee Todo lo Último Copiado ', ' Lo Resume en Pocas Oraciones ']) {
    expect(Boolean(await band.find({ type: 'Text', text: tip }))).toBe(false)
  }
  await band.unmount()
  await ui.unmount()
})

test('a short text whose language cannot be told is read as it is, never sent to be translated', { timeoutMs: 30000 }, async ($, on) => {
  // Too few common words to tell its language: a model asked to translate it answers about it instead.
  on('ui.selection', () => ({ value: { text: 'Al terminar el audio vuelve a play.' } }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-read' })
  await w.clock.settle()
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual(['Al terminar el audio vuelve a play.'])
  await band.unmount()
  await ui.unmount()
})

test('switched off, the clip stays lit and reads the selection: off only keeps the answers from being read on their own', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: { text: 'Hola, este es el texto que seleccioné en la terminal.' } }))
  const { w, ui } = await footerSession($, on, { isEnabled: false })
  expect((await ui.find({ type: 'Text', in: 'speedy:clip' }))?.props.color).toBe('#ffd43b')
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-read' })
  await w.clock.advance(200)
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual(['Hola, este es el texto que seleccioné en la terminal.'])
  await band.unmount()
  await ui.unmount()
})

test('after another voice is picked, play reads the last answer with it', { timeoutMs: 30000 }, async ($, on) => {
  const w = world(on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  on('ui.render', ($, e) => { const { Text } = $.ui.resolve(e); return <Text>modes</Text> })
  on('ui.toast', () => ({ value: undefined }))
  on('ui.close', () => ({ value: undefined }))
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await answer($, 'Listo, ya funciona la voz de Elena en el pie de la pantalla.')
  await w.clock.advance(200)
  const footer = await $.ui.mount(FOOTER)
  await footer.post({ isClicked: true }, { in: 'speedy:voice' })
  await footer.unmount()
  const pane = await $.ui.mount(BAND)
  await pane.post({ isClicked: true }, { in: 'speedy:gender:Male' })
  await pane.press({ key: 'es-CO-GonzaloNeural' })
  await pane.unmount()
  const ui = await $.ui.mount(FOOTER)
  await ui.post({ isClicked: true }, { in: 'speedy:play' })
  await w.clock.advance(200)
  expect(w.spoken.map(env => env.NARRATOR_VOICE)).toEqual(['es-AR-ElenaNeural', 'es-CO-GonzaloNeural'])
  expect(w.prompts).toEqual([])
  await ui.unmount()
})

test('the microphone appends each phrase said to the prompt', { timeoutMs: 30000 }, async ($, on) => {
  const filled: Array<{ text: string; mode?: string }> = []
  let draft = 'Tengo una duda:'
  on('prompt.read', () => ({ value: { text: draft, cursor: draft.length } }))
  on('prompt.fill', (_, e) => { filled.push({ text: e.text, mode: e.mode }); draft += e.text; return { isFilled: true } })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:mic' })
  await w.clock.advance(200)
  // listen.py LANGUAGE CONTROL_FILE MICROPHONE: the model is fixed, so it is no argument.
  expect(w.listened[0]?.slice(-4, -2).map(arg => arg.split(/[\\/]/).pop())).toEqual(['listen.py', 'es'])
  expect(filled).toEqual([{ text: ' Hola, quiero hacer un', mode: 'append' }, { text: ' refactor del end', mode: 'append' }, { text: 'point.', mode: 'append' }])
  expect(draft).toBe('Tengo una duda: Hola, quiero hacer un refactor del endpoint.')
  await ui.unmount()
})

test('a session starts with the microphone gray, even if a reload left it red', { timeoutMs: 30000 }, async ($, on) => {
  // A reload ends the dictation without writing its end: the stored state says on, with nothing listening.
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, listening: 'on' })
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#adb5bd')
  await ui.unmount()
})

test('clicked again, the microphone is asked to stop, and it goes back to gray', { timeoutMs: 30000 }, async ($, on) => {
  const mic = { on: true }
  on('prompt.read', () => ({ value: { text: '', cursor: 0 } }))
  on('prompt.fill', () => ({ isFilled: true }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', mic)
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#adb5bd')
  await ui.post({ isClicked: true }, { in: 'speedy:mic' })
  await w.clock.advance(200)
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#ff6b6b')
  // An emoji takes no color: the glyph itself is red while it records.
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.text).toBe(' 🔴')
  await ui.post({ isClicked: true }, { in: 'speedy:mic' })
  const file = w.listened[0]?.at(-2)?.split('\\').join('/') ?? ''
  expect(w.written.filter(one => one.path === file).map(one => one.text)).toEqual(['listen', 'stop'])
  // Blue while the last phrases are written.
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#748ffc')
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.text).toBe(' 🔵')
  mic.on = false
  await w.clock.advance(200)
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#adb5bd')
  await ui.unmount()
})

test('micName keeps the device, not its kind', () => {
  expect(micName(JBL)).toBe('JBL Tune 520BT')
  expect(micName(G432)).toBe('G432 Gaming Headset')
  expect(micName('USB Mic')).toBe('USB Mic')
})

test('on a Mac the microphone menu names macOS’s default', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.close', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', { on: false }, undefined, 'mac')
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:mics' })
  await w.clock.advance(200)
  const menu = await $.ui.mount(BAND)
  expect((await menu.find({ type: 'Text', in: 'speedy:chosen:mic:' }))?.text).toBe(' ● Predeterminado de macOS ')
  await menu.unmount()
  await ui.unmount()
})

test('the microphone menu lists the default and every microphone; the one picked is kept and listened to', { timeoutMs: 30000 }, async ($, on) => {
  const mic = { on: false }
  on('prompt.read', () => ({ value: { text: '', cursor: 0 } }))
  on('prompt.fill', () => ({ isFilled: true }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.close', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', mic)
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:mics' })
  await w.clock.advance(200)
  const menu = await $.ui.mount(BAND)
  expect((await menu.find({ type: 'Text', in: 'speedy:chosen:mic:' }))?.text).toBe(' ● Predeterminado de Windows ')
  expect((await menu.findAll({ type: 'Text', text: /^ ○ / })).map(text => text.text)).toEqual([
    ' ○ JBL Tune 520BT ',
    ' ○ G432 Gaming Headset ',
  ])
  await menu.press({ key: `mic:${JBL}` })
  await menu.unmount()
  expect(w.kept.mic).toBe(JBL)
  await ui.post({ isClicked: true }, { in: 'speedy:mic' })
  await w.clock.advance(200)
  expect(w.listened[0]?.at(-1)).toBe(JBL)
  await ui.unmount()
})

const BAND = { plugin: 'speedy-code', component: 'AbovePrompt', requestId: 'band', props: { hasSurvey: false, isCollapsed: false, isWorking: false, maxRows: 30, bodyColumns: 130, scroll: { offset: 0, bodyRows: 30 }, view: {} }, surface: 'terminal' } as const

test('above the prompt, what is heard shows while it is said, and leaves once it is written', { timeoutMs: 30000 }, async ($, on) => {
  const mic = { on: true }
  let draft = ''
  on('prompt.read', () => ({ value: { text: draft, cursor: draft.length } }))
  on('prompt.fill', (_, e) => { draft += e.text; return { isFilled: true } })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', mic)
  await ui.post({ isClicked: true }, { in: 'speedy:mic' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /^🔴 escuchando$/ }))?.text).toBe('🔴 escuchando')
  expect((await band.find({ type: 'Text', text: /refactor/ }))?.text).toBe('  refactor del en')
  expect(draft).toBe('Hola, quiero hacer un')
  await band.unmount()
  mic.on = false
  await w.clock.advance(200)
  expect(draft).toBe('Hola, quiero hacer un refactor del endpoint.')
  const after = await $.ui.mount(BAND)
  expect(await after.find({ type: 'Text', text: /escuchando|refactor/ })).toBeUndefined()
  await after.unmount()
  await ui.unmount()
})

/** Opens the microphone menu of a footer session and presses the device `name` in it. */
async function pickMicOf ($: Engine, w: { clock: { advance: (ms: number) => Promise<unknown> } }, ui: { post: (...args: any[]) => Promise<unknown> }, name: string, isChosen = false) {
  await ui.post({ isClicked: true }, { in: 'speedy:mics' })
  await w.clock.advance(200)
  const menu = await $.ui.mount(BAND)
  // The device in use is drawn as the chosen one, a Client; the others are Buttons.
  if (isChosen) await menu.post({ isClicked: true }, { in: `speedy:chosen:mic:${name}` })
  else await menu.press({ key: `mic:${name}` })
  await menu.unmount()
}

test('a microphone picked while the dictation is on ends the capture and starts it again with that device: blue while it loads, then red', { timeoutMs: 30000 }, async ($, on) => {
  const mic = { on: true, endsOnStop: true }
  on('prompt.read', () => ({ value: { text: '', cursor: 0 } }))
  on('prompt.fill', () => ({ isFilled: true }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.close', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, mic: JBL }, '', mic)
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:mic' })
  await w.clock.advance(200)
  expect(w.listened.length).toBe(1)
  expect(w.listened[0]?.at(-1)).toBe(JBL)
  TOASTS.length = 0
  await pickMicOf($, w, ui, G432)
  // The message stays as it was, and the microphone is loading (blue) from the pick, never off, until the new capture is ready.
  expect(TOASTS).toEqual(['speedy-code: dicto con G432 Gaming Headset'])
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#748ffc')
  await w.clock.advance(500)
  expect(w.listened.length).toBe(2)
  expect(w.listened[1]?.at(-1)).toBe(G432)
  // The capture under way was ended through its own file, and the new one has a file of its own.
  const first = w.listened[0]?.at(-2)?.split('\\').join('/') ?? ''
  expect(w.written.filter(one => one.path === first).map(one => one.text)).toEqual(['listen', 'stop'])
  expect(w.listened[1]?.at(-2)).not.toBe(w.listened[0]?.at(-2))
  expect(w.kept.mic).toBe(G432)
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#ff6b6b')
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.text).toBe(' 🔴')
  // Clicked off once, it ends for good: the restart did not leave it recording.
  await ui.post({ isClicked: true }, { in: 'speedy:mic' })
  await w.clock.advance(500)
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#adb5bd')
  expect(w.listened.length).toBe(2)
  await ui.unmount()
})

test('a restart whose stop cannot be written leaves the microphone as it was, red and capturing, and a later pick restarts normally', { timeoutMs: 30000 }, async ($, on) => {
  const mic = { on: true, endsOnStop: true }
  on('prompt.read', () => ({ value: { text: '', cursor: 0 } }))
  on('prompt.fill', () => ({ isFilled: true }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.close', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, mic: JBL }, '', mic)
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:mic' })
  await w.clock.advance(200)
  STOP_WRITE.fails = true
  TOASTS.length = 0
  try {
    await pickMicOf($, w, ui, G432)
    await w.clock.advance(500)
  } finally {
    STOP_WRITE.fails = false
  }
  // The person is told the capture goes on with the old device.
  expect(TOASTS).toContain('speedy-code: no se pudo reiniciar el dictado; el micrófono elegido se usará la próxima vez que lo enciendas')
  // The capture under way was never ended: it is still there, and the button says so, not blue forever.
  expect(w.listened.length).toBe(1)
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#ff6b6b')
  await pickMicOf($, w, ui, JBL)
  await w.clock.advance(500)
  expect(w.listened.length).toBe(2)
  expect(w.listened[1]?.at(-1)).toBe(JBL)
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#ff6b6b')
  await ui.post({ isClicked: true }, { in: 'speedy:mic' })
  await w.clock.advance(500)
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#adb5bd')
  await ui.unmount()
})

test('a microphone picked while the dictation is off is only kept: nothing starts', { timeoutMs: 30000 }, async ($, on) => {
  const mic = { on: false, endsOnStop: true }
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.close', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, mic: JBL }, '', mic)
  await w.clock.advance(200)
  await pickMicOf($, w, ui, G432)
  await w.clock.advance(500)
  expect(w.kept.mic).toBe(G432)
  expect(w.listened).toEqual([])
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#adb5bd')
  await ui.unmount()
})

test('picking the microphone already in use while the dictation is on does not restart it', { timeoutMs: 30000 }, async ($, on) => {
  const mic = { on: true, endsOnStop: true }
  on('prompt.read', () => ({ value: { text: '', cursor: 0 } }))
  on('prompt.fill', () => ({ isFilled: true }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.close', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, mic: JBL }, '', mic)
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:mic' })
  await w.clock.advance(200)
  await pickMicOf($, w, ui, JBL, true)
  await w.clock.advance(500)
  expect(w.listened.length).toBe(1)
  expect(w.written.filter(one => one.text === 'stop')).toEqual([])
  expect((await ui.find({ type: 'Text', in: 'speedy:mic' }))?.props.color).toBe('#ff6b6b')
  mic.on = false
  await w.clock.advance(200)
  await ui.unmount()
})

/**
 * What `git log --format=%H%x1f%ct%x1f%s%x1f%b%x1e` prints for `count` commits (`change 1` … `change <count>`, one a
 * day at 10:20:30 local time, the newest, `change <count>`, with a body unless `subjects` names them), newest first as git lists them, and the
 * hash of each.
 */
function commitLog (count: number, subjects: string[] = []) {
  const rows = Array.from({ length: count }, (_, index) => {
    const n = count - index
    const hash = n.toString(16).padStart(2, '0').repeat(20)
    const when = Math.floor(new Date(2026, 2, n, 10, 20, 30).getTime() / 1000)
    return { hash, text: `${hash}\x1f${when}\x1f${subjects[n - 1] ?? `change ${n}`}\x1f${n === count && subjects.length === 0 ? 'The body says more.\n' : ''}\x1e\n` }
  })
  return { log: rows.map(row => row.text).join(''), hashes: rows.map(row => row.hash) }
}

/** Whether the drawing holds a control keyed `key`: asking for one that is not there is an error. */
const hasKey = (band: { find: (query: { type: string; in: string }) => Promise<unknown> }, key: string) => band.find({ type: 'Text', in: key }).then(() => true, () => false)

/** A footer session whose folder is `/work/app`, git answering as `mode` says, and its 📎 menu open. */
async function commitsSession ($: Engine, on: On, mode: 'list' | 'empty' | 'none' | 'failed' | 'missing', log = '', extra: { labels?: boolean; reply?: string; talks?: { on: boolean }; store?: Record<string, unknown> } = {}) {
  on('session.cwd', () => ({ value: '/work/app' }))
  on('session.root', () => ({ value: '/work/app' }))
  on('ui.selection', () => ({ value: undefined }))
  const { labels, reply, talks } = extra
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, ...extra.store, ...(labels === false ? { labels: false } : {}) }, '', undefined, undefined, 'windows', talks, reply)
  COMMITS.mode = mode
  COMMITS.log = log
  COMMITS.asked = []
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  return { w, ui, band: await $.ui.mount(BAND) }
}

test('the 📎 menu has a fourth row, leer los últimos commits, with the colors of the rows beside it and its tip with labels on', { timeoutMs: 30000 }, async ($, on) => {
  const { ui, band } = await commitsSession($, on, 'list', commitLog(1).log)
  const row = async (key: string) => (await band.find({ type: 'Text', in: key }))
  expect([(await row('speedy:clip-commits'))?.text, (await row('speedy:clip-name:commits'))?.text]).toEqual([' ≡ ', ' leer los últimos commits'])
  expect([(await row('speedy:clip-commits'))?.props.color, (await row('speedy:clip-name:commits'))?.props.color]).toEqual([(await row('speedy:clip-read-summary'))?.props.color, (await row('speedy:clip-name:read-summary'))?.props.color])
  expect(Boolean(await band.find({ type: 'Text', text: ' Muestra los Commits de Esta Carpeta, del Último al Primero ' }))).toBe(true)
  COMMITS.mode = ''
  await band.unmount()
  await ui.unmount()
})

test('pressed, leer los últimos commits lists the commits of the folder, newest first, each with ▶, subject, short hash and date; ‹ volver al historial goes back', { timeoutMs: 60000 }, async ($, on) => {
  const { log, hashes } = commitLog(20)
  const { w, ui, band } = await commitsSession($, on, 'list', log)
  await band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
  await w.clock.advance(500)
  const names = await Promise.all(Array.from({ length: 20 }, async (_, index) => (await band.find({ type: 'Text', in: `speedy:clip-name:commit:${index}` }))?.text))
  // Only the last 20 are listed.
  expect(await hasKey(band, 'speedy:clip-name:commit:20')).toBe(false)
  expect(names[0]).toMatch(new RegExp(`^ change 20\\s+${hashes[0]!.slice(0, 7)} 26-03-20_10-20-30$`))
  expect(names[19]).toMatch(new RegExp(`^ change 1\\s+${hashes[19]!.slice(0, 7)} 26-03-01_10-20-30$`))
  // Every stamp starts in one column, the audios' own.
  expect(new Set(names.map(name => name?.length)).size).toBe(1)
  expect((await band.find({ type: 'Text', in: 'speedy:clip-commit:0' }))?.text).toBe(' ▶ ')
  // Asked in the folder the session works in, the last 20 only.
  expect(COMMITS.asked.every(folder => folder === '/work/app')).toBe(true)
  expect(w.ran.some(argv => argv[0] === 'git' && argv.includes('--max-count=20'))).toBe(true)
  // The audios are not listed meanwhile.
  expect(await hasKey(band, 'speedy:clip-name:read')).toBe(false)
  expect((await band.find({ type: 'Text', in: 'speedy:clip-commits-back' }))?.text).toBe(' ‹ volver al historial')
  await band.post({ isClicked: true }, { in: 'speedy:clip-commits-back' })
  await w.clock.advance(200)
  expect((await band.find({ type: 'Text', in: 'speedy:clip-name:read' }))?.text).toBe(' leer selección')
  expect(await hasKey(band, 'speedy:clip-commit:0')).toBe(false)
  COMMITS.mode = ''
  await band.unmount()
  await ui.unmount()
})

test('leer los últimos commits says so where the folder is no git repository, or has no commits', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui, band } = await commitsSession($, on, 'none')
  for (const [mode, said] of [['none', '  Esta carpeta no es un repositorio git.'], ['empty', '  Esta carpeta no tiene commits.']] as const) {
    COMMITS.mode = mode
    await band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
    await w.clock.advance(500)
    expect((await band.find({ type: 'Text', text: said }))?.text).toBe(said)
    expect(await hasKey(band, 'speedy:clip-commit:0')).toBe(false)
    expect((await band.find({ type: 'Text', in: 'speedy:clip-commits-back' }))?.text).toBe(' ‹ volver al historial')
    await band.post({ isClicked: true }, { in: 'speedy:clip-commits-back' })
    await w.clock.advance(200)
  }
  COMMITS.mode = ''
  await band.unmount()
  await ui.unmount()
})

test('a git that cannot be run, or that fails in a repository, says so: it is neither no repository nor no commits', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui, band } = await commitsSession($, on, 'failed')
  for (const mode of ['failed', 'missing'] as const) {
    COMMITS.mode = mode
    await band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
    await w.clock.advance(500)
    expect((await band.find({ type: 'Text', text: '  No se pudieron leer los commits de esta carpeta.' }))?.text).toBe('  No se pudieron leer los commits de esta carpeta.')
    expect(await band.findAll({ type: 'Text', text: /no es un repositorio|no tiene commits/ })).toEqual([])
    expect((await band.find({ type: 'Text', in: 'speedy:clip-commits-back' }))?.text).toBe(' ‹ volver al historial')
    await band.post({ isClicked: true }, { in: 'speedy:clip-commits-back' })
    await w.clock.advance(200)
  }
  // The date is the committer's.
  const logs = w.ran.filter(argv => argv[0] === 'git' && argv.includes('--max-count=20'))
  expect(logs.length).toBeGreaterThan(0)
  expect(logs.every(argv => argv.some(arg => arg.includes('%ct')))).toBe(true)
  // Every git run of the list has its 3 seconds and git's words in English.
  expect(COMMITS.inits.length).toBeGreaterThan(0)
  expect(COMMITS.inits.every(init => init?.timeoutMs === 3000 && init?.env?.LC_ALL === 'C')).toBe(true)
  await band.unmount()
  await ui.unmount()
})

test('▶ on a commit reads its whole message through the translating path, an English one in Spanish even when short; its row shows ⏸ while it sounds, and the audio is kept', { timeoutMs: 60000 }, async ($, on) => {
  const talks = { on: true }
  // `change 1` and its body have too few common words for their language to be told: still asked to be translated.
  const { w, ui, band } = await commitsSession($, on, 'list', commitLog(1).log, { reply: 'cambio 1. El cuerpo dice más.', talks })
  await band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
  await w.clock.advance(500)
  await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
  await w.clock.advance(500)
  expect(w.prompts.length).toBe(1)
  expect(w.prompts[0]).toContain('into Spanish')
  expect(w.prompts[0]).toContain('change 1')
  expect(w.prompts[0]).toContain('The body says more.')
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual(['cambio 1. El cuerpo dice más.'])
  expect(w.spoken[0]?.NARRATOR_SAVE_AS).toMatch(/\.mp3$/)
  expect(w.spoken[0]?.NARRATOR_VOICE).toBe('es-AR-ElenaNeural')
  expect([(await band.find({ type: 'Text', in: 'speedy:clip-commit:0' }))?.text, (await band.find({ type: 'Text', in: 'speedy:clip-commit:0' }))?.props.color]).toEqual([' ⏸︎ ', '#ffd43b'])
  talks.on = false
  await w.clock.advance(500)
  COMMITS.mode = ''
  await band.unmount()
  await ui.unmount()
})

test('▶ pressed again on a commit that was read is not kept again: its audio plays from the history', { timeoutMs: 60000 }, async ($, on) => {
  on('fs.stat', (_, e) => {
    if (!e.path.endsWith('.mp3')) throw new Error('ENOENT')
    return { value: { kind: 'file', size: 1, mtimeMs: 0, isLink: false } }
  })
  const { w, ui, band } = await commitsSession($, on, 'list', commitLog(1).log, { reply: 'cambio 1. El cuerpo dice más.' })
  SPEAKER.makes = true
  try {
    await band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
    await w.clock.advance(500)
    for (let press = 0; press < 3; press += 1) {
      await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
      await w.clock.advance(800)
    }
    // One audio made and kept, one translation asked; each press after it plays that file in the popup.
    const made = w.spoken.filter(env => env.NARRATOR_TEXT !== undefined)
    expect(made.length).toBe(1)
    expect(w.prompts.length).toBe(1)
    const shown = w.spoken.filter(env => env.SPEEDY_FILE !== undefined).map(env => env.SPEEDY_FILE)
    expect(shown).toEqual([made[0]?.NARRATOR_SAVE_AS, made[0]?.NARRATOR_SAVE_AS, made[0]?.NARRATOR_SAVE_AS])
  } finally {
    SPEAKER.makes = false
    COMMITS.mode = ''
  }
  await band.unmount()
  await ui.unmount()
})

test('▶ on a commit read before is not kept again even after another narration came between: its audio plays from the history', { timeoutMs: 60000 }, async ($, on) => {
  on('fs.stat', (_, e) => {
    if (!e.path.endsWith('.mp3')) throw new Error('ENOENT')
    return { value: { kind: 'file', size: 1, mtimeMs: 0, isLink: false } }
  })
  const { w, ui, band } = await commitsSession($, on, 'list', commitLog(1).log, { reply: 'cambio 1. El cuerpo dice más.' })
  SPEAKER.makes = true
  try {
    await band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
    await w.clock.advance(500)
    await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
    await w.clock.advance(800)
    // An answer narrated meanwhile takes the place of the last narration the mod remembers.
    await answer($, 'Listo, ya funciona la voz de Elena en el pie de la pantalla.')
    await w.clock.advance(800)
    await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
    await w.clock.advance(800)
    const mine = w.spoken.filter(env => env.NARRATOR_TEXT === 'cambio 1. El cuerpo dice más.')
    expect(mine.length).toBe(1)
    expect(w.prompts.length).toBe(1)
    const shown = w.spoken.filter(env => env.SPEEDY_FILE === mine[0]?.NARRATOR_SAVE_AS)
    expect(shown.length).toBe(2)
  } finally {
    SPEAKER.makes = false
    COMMITS.mode = ''
  }
  await band.unmount()
  await ui.unmount()
})

test('the text asked of the model for a commit is the translation alone, with the message set apart as the text to translate', () => {
  const ask = narrationAsk('docs: the last review follow-ups', 'es', 'Spanish', 'commit') ?? ''
  expect(ask).toContain('<message>\ndocs: the last review follow-ups\n</message>')
  expect(ask).toContain('Answer with the translation alone')
  expect(ask).toContain('no remark')
  expect(ask).toMatch(/never say (which|what) language/)
  expect(ask).toMatch(/never quote the original/)
  expect(ask).not.toContain('Translate this reply')
})

test('⚙ → Barra de Estado → Commits: Narrador by default, ‹ and › go round the narrator’s languages, and the choice is kept', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'settings:bar' })
  await band.unmount()
  const setup = await $.ui.mount(BAND)
  expect((await setup.find({ type: 'Text', text: /◈  Iconos / }))?.text).toBeDefined()
  expect(Boolean(await setup.find({ type: 'Text', text: /Commits / }))).toBe(true)
  expect(Boolean(await setup.find({ type: 'Text', text: '○ Narrador' }))).toBe(true)
  const state = async () => (await setup.find({ type: 'Text', text: /^[●○] (Narrador|Español|Inglés|Francés|Urdu)$/ }))?.text
  await setup.press({ key: 'bar:commits:next' })
  expect(await state()).toBe('● Español')
  await setup.press({ key: 'bar:commits:next' })
  expect(await state()).toBe('● Inglés')
  expect(w.kept.commitLang).toBe('en')
  // Back past the first value: round to the last language, then to Narrador again.
  await setup.press({ key: 'bar:commits:prev' })
  await setup.press({ key: 'bar:commits:prev' })
  expect(await state()).toBe('○ Narrador')
  expect(w.kept.commitLang).toBe('')
  await setup.press({ key: 'bar:commits:prev' })
  expect(await state()).toBe('● Urdu')
  expect(w.kept.commitLang).toBe('ur')
  await setup.press({ key: 'bar:commits:next' })
  expect(await state()).toBe('○ Narrador')
  await setup.unmount()
  await ui.unmount()
})

test('▶ on a commit reads it in the language set for commits, with the voice the narrator would use for it, and keeps the audio under that language', { timeoutMs: 60000 }, async ($, on) => {
  on('fs.stat', (_, e) => {
    if (!e.path.endsWith('.mp3')) throw new Error('ENOENT')
    return { value: { kind: 'file', size: 1, mtimeMs: 0, isLink: false } }
  })
  // The setting is kept: a session that starts with it reads in it, the narrator's own language being Spanish.
  const { w, ui, band } = await commitsSession($, on, 'list', commitLog(1).log, { reply: 'change 1. The body says more, in English.', store: { commitLang: 'en', picks: { es: 'es-AR-ElenaNeural', en: 'en-US-AriaNeural', active: 'es' } } })
  await band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
  await w.clock.advance(500)
  await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
  await w.clock.advance(800)
  expect(w.prompts.length).toBe(1)
  expect(w.prompts[0]).toContain('into English')
  expect(w.spoken[0]?.NARRATOR_VOICE).toBe('en-US-AriaNeural')
  // Pressed again: the audio kept for this commit in English plays, nothing is asked or made again.
  await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
  await w.clock.advance(800)
  expect(w.prompts.length).toBe(1)
  expect(w.spoken.filter(env => env.NARRATOR_TEXT !== undefined).length).toBe(1)
  COMMITS.mode = ''
  await band.unmount()
  await ui.unmount()
})

test('a commit already in the language set for commits is read as it is, with no model call', { timeoutMs: 60000 }, async ($, on) => {
  const message = 'fix the wheel when it stays near the top of the tree and the first row of it'
  const { w, ui, band } = await commitsSession($, on, 'list', commitLog(1, [message]).log, { store: { commitLang: 'en', picks: { es: 'es-AR-ElenaNeural', active: 'es' } } })
  await band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
  await w.clock.advance(500)
  await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
  await w.clock.settle()
  expect(w.prompts).toEqual([])
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual([message])
  // No voice was picked for English: it is read with that language's own, never with the Spanish one.
  expect(w.spoken[0]?.NARRATOR_VOICE).toBe('en-US-AriaNeural')
  COMMITS.mode = ''
  await band.unmount()
  await ui.unmount()
})

/** Two commits listed (`change 2`, then `change 1`), the narrator making audio to play in the popup, a `step` queue for the popups. */
async function steppingSession ($: Engine, on: On, steps: string[]) {
  // A popup a failed test left up is no one's now: the count starts again.
  VIEWER.open = 0
  on('fs.stat', (_, e) => {
    if (!e.path.endsWith('.mp3')) throw new Error('ENOENT')
    return { value: { kind: 'file', size: 1, mtimeMs: 0, isLink: false } }
  })
  const made = commitLog(2)
  const session = await commitsSession($, on, 'list', made.log, { reply: 'cambio.' })
  SPEAKER.makes = true
  VIEWER.stays = true
  VIEWER.next.push(...steps)
  await session.band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
  await session.w.clock.advance(500)
  return { ...session, hashes: made.hashes.map(hash => hash.slice(0, 7)) }
}
const titlesOf = (spoken: Array<Record<string, string>>) => spoken.filter(env => env.SPEEDY_TITLE !== undefined).map(env => fromBase64Utf8(env.SPEEDY_TITLE ?? ''))
const endStepping = () => { SPEAKER.makes = false; SPEAKER.isSlow = false; STOP_WRITE.plays = false; VIEWER.stays = false; VIEWER.next.length = 0; VIEWER.started = 0; VIEWER.fail = ''; VIEWER.failFrom = 99; VIEWER.closesWaiting = false; MODEL.reply = undefined; COMMITS.mode = '' }

test('▶ on a commit opens the popup with its title (hash, two spaces, subject) and the opener’s list for the arrows', { timeoutMs: 60000 }, async ($, on) => {
  const { w, ui, band, hashes } = await steppingSession($, on, [])
  try {
    await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
    await w.clock.advance(800)
    const popup = w.spoken.find(env => env.SPEEDY_FILE !== undefined)
    expect(fromBase64Utf8(popup?.SPEEDY_TITLE ?? '')).toBe(`${hashes[0]}  change 2`)
    expect(popup?.SPEEDY_STEPS).toBe('1')
    expect(popup?.SPEEDY_SIBLINGS).toBeUndefined()
  } finally {
    endStepping()
  }
  await w.clock.advance(300)
  await band.unmount()
  await ui.unmount()
})

test('a step from the popup reads the commit after or before in the list, round past the ends, in a popup that takes the waiting one’s place, and the marked row follows', { timeoutMs: 60000 }, async ($, on) => {
  // From the first, › goes to the second; from the second, › goes round to the first; then ‹ goes round to the second.
  const { w, ui, band, hashes } = await steppingSession($, on, ['step 1', 'step 1', 'step -1'])
  try {
    await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
    await w.clock.advance(1500)
    expect(titlesOf(w.spoken)).toEqual([`${hashes[0]}  change 2`, `${hashes[1]}  change 1`, `${hashes[0]}  change 2`, `${hashes[1]}  change 1`])
    // Each took its predecessor's place: one popup stands, and its commit's row is the one marked.
    expect(VIEWER.open).toBe(1)
    expect((await band.find({ type: 'Text', in: 'speedy:clip-commit:1' }))?.text).toBe(' ⏸︎ ')
    expect((await band.find({ type: 'Text', in: 'speedy:clip-commit:0' }))?.text).toBe(' ▶ ')
  } finally {
    endStepping()
  }
  await w.clock.advance(300)
  await band.unmount()
  await ui.unmount()
})

test('the arrow of a commit popup wraps by the list as it is now: reloaded longer while it plays, › from its last row gives the first', { timeoutMs: 60000 }, async ($, on) => {
  const { w, ui, band } = await steppingSession($, on, [])
  try {
    // The list ends with `change 1`; it is read from its last row.
    await band.post({ isClicked: true }, { in: 'speedy:clip-commit:1' })
    await w.clock.advance(500)
    // The list is read again, longer, with `change 1` still last.
    COMMITS.log = commitLog(3).log
    await band.post({ isClicked: true }, { in: 'speedy:clip-commits-back' })
    await w.clock.advance(200)
    await band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
    await w.clock.advance(500)
    VIEWER.next.push('step 1')
    await w.clock.advance(1500)
    expect(titlesOf(w.spoken).map(title => title.split('  ')[1])).toEqual(['change 1', 'change 3'])
  } finally {
    endStepping()
  }
  await w.clock.advance(300)
  await band.unmount()
  await ui.unmount()
})

test('an arrow whose commit is no longer in the list closes the popup and clears the mark and the speech state', { timeoutMs: 60000 }, async ($, on) => {
  const { w, ui, band } = await steppingSession($, on, [])
  const idle = (await ui.find({ type: 'Text', in: 'speedy:play' }))?.text
  try {
    await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
    await w.clock.advance(500)
    expect((await ui.find({ type: 'Text', in: 'speedy:play' }))?.text).not.toBe(idle)
    // The list is read again without the commit playing.
    COMMITS.log = commitLog(1).log
    await band.post({ isClicked: true }, { in: 'speedy:clip-commits-back' })
    await w.clock.advance(200)
    await band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
    await w.clock.advance(500)
    VIEWER.next.push('step 1')
    await w.clock.advance(1500)
    expect(VIEWER.open).toBe(0)
    expect(w.spoken.filter(env => env.SPEEDY_FILE !== undefined).length).toBe(1)
    expect((await ui.find({ type: 'Text', in: 'speedy:play' }))?.text).toBe(idle)
  } finally {
    endStepping()
  }
  await band.unmount()
  await ui.unmount()
})

test('⚙ → Barra de Estado → Commits: its tip shows only where the layout is not narrow and the text fits in one line', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'settings:bar' })
  await band.unmount()
  const tip = /idioma en que se leen los commits/
  const wide = await $.ui.mount(BAND)
  expect(Boolean(await wide.find({ type: 'Text', text: tip }))).toBe(true)
  await wide.unmount()
  const narrow = await $.ui.mount({ ...BAND, props: { ...BAND.props, bodyColumns: 40 } })
  expect(Boolean(await narrow.find({ type: 'Text', text: /Commits / }))).toBe(true)
  expect(await narrow.find({ type: 'Text', text: tip })).toBeUndefined()
  await narrow.unmount()
  await ui.unmount()
})

test('a waiting popup the person closes before the next one is up cancels that reading: nothing opens, nothing sounds, the mark clears', { timeoutMs: 60000 }, async ($, on) => {
  const { w, ui, band } = await steppingSession($, on, [])
  try {
    await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
    await w.clock.advance(500)
    expect(VIEWER.open).toBe(1)
    // The next reading is slow to be made; the waiting popup is closed meanwhile.
    SPEAKER.isSlow = true
    VIEWER.closesWaiting = true
    VIEWER.next.push('step 1')
    await w.clock.advance(1000)
    expect(VIEWER.open).toBe(0)
    SPEAKER.isSlow = false
    await w.clock.advance(1500)
    expect(w.spoken.filter(env => env.SPEEDY_FILE !== undefined).length).toBe(1)
    expect(VIEWER.open).toBe(0)
    expect((await band.find({ type: 'Text', in: 'speedy:clip-commit:0' }))?.text).toBe(' ▶ ')
    expect((await band.find({ type: 'Text', in: 'speedy:clip-commit:1' }))?.text).toBe(' ▶ ')
  } finally {
    endStepping()
  }
  await band.unmount()
  await ui.unmount()
})

for (const mode of ['throw', 'silent'] as const) {
  test(`a next popup that ${mode === 'throw' ? 'cannot be started' : 'ends before it is up'} closes the waiting popup`, { timeoutMs: 60000 }, async ($, on) => {
    const { w, ui, band } = await steppingSession($, on, ['step 1'])
    try {
      VIEWER.fail = mode
      VIEWER.failFrom = 1
      await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
      await w.clock.advance(1500)
      expect(VIEWER.started).toBe(2)
      expect(VIEWER.open).toBe(0)
      expect((await band.find({ type: 'Text', in: 'speedy:clip-commit:1' }))?.text).toBe(' ▶ ')
    } finally {
      endStepping()
    }
    await band.unmount()
    await ui.unmount()
  })
}

test('a failure before the next reading starts closes the waiting popup and is left unhandled nowhere', { timeoutMs: 60000 }, async ($, on) => {
  const { w, ui, band } = await steppingSession($, on, [])
  try {
    // The second commit is read once, its popup ending at once: its audio is kept for the step to find.
    VIEWER.stays = false
    await band.post({ isClicked: true }, { in: 'speedy:clip-commit:1' })
    await w.clock.advance(800)
    VIEWER.stays = true
    await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
    await w.clock.advance(500)
    expect(VIEWER.open).toBe(1)
    // The step finds that audio, and the write that opens its popup fails.
    STOP_WRITE.plays = true
    VIEWER.next.push('step 1')
    await w.clock.advance(1500)
    expect(VIEWER.open).toBe(0)
    expect((await band.find({ type: 'Text', in: 'speedy:clip-commit:0' }))?.text).toBe(' ▶ ')
  } finally {
    endStepping()
  }
  await band.unmount()
  await ui.unmount()
})

test('a step whose reading cannot be made closes the waiting popup', { timeoutMs: 60000 }, async ($, on) => {
  const { w, ui, band } = await steppingSession($, on, ['step 1'])
  try {
    await band.post({ isClicked: true }, { in: 'speedy:clip-commit:0' })
    // The model gives nothing for the next one: nothing to read.
    MODEL.reply = ''
    await w.clock.advance(1500)
    expect(titlesOf(w.spoken).length).toBe(1)
    expect(VIEWER.open).toBe(0)
  } finally {
    endStepping()
  }
  await band.unmount()
  await ui.unmount()
})

test('a commit already in the narrator’s language is read as it is, with no model call; its text takes the press as its ▶ does', { timeoutMs: 60000 }, async ($, on) => {
  const message = 'arreglar la rueda del explorador cuando está cerca de la raíz del árbol'
  const { w, ui, band } = await commitsSession($, on, 'list', commitLog(1, [message]).log)
  await band.post({ isClicked: true }, { in: 'speedy:clip-commits' })
  await w.clock.advance(500)
  await band.post({ isClicked: true }, { in: 'speedy:clip-name:commit:0' })
  await w.clock.settle()
  expect(w.prompts).toEqual([])
  expect(w.spoken.map(env => env.NARRATOR_TEXT)).toEqual([message])
  COMMITS.mode = ''
  await band.unmount()
  await ui.unmount()
})

test('narrationAsk for a commit asks for a translation unless it is known to be in the narrator’s language; the other modes read as before', () => {
  expect(narrationAsk('fix login', 'es', 'Spanish', 'commit')).toContain('into Spanish')
  expect(narrationAsk('arreglar la rueda del explorador cuando está cerca de la raíz del árbol', 'es', 'Spanish', 'commit')).toBeUndefined()
  expect(narrationAsk('fix login', 'es', 'Spanish', 'whole')).toBeUndefined()
  expect(narrationAsk('fix login', 'es', 'Spanish')).toBeUndefined()
})

/** The session the folder tests drive: its id and folder as the engine holds them, /cd moving the folder and /clear giving a new id. */
function movingSession (on: On, init: { id: string; root: string; here?: string }, dirs: string[]) {
  const state = { id: init.id, root: init.root, isBlocked: false }
  const commands: Array<[string, string]> = []
  on('session.id', () => ({ value: state.id }))
  on('session.root', () => ({ value: state.root }))
  on('session.cwd', () => ({ value: state.root }))
  on('command.run', (_, e) => {
    commands.push([e.command, e.args ?? ''])
    if (e.command === 'cd' && !state.isBlocked) state.root = e.args ?? state.root
    if (e.command === 'clear') state.id = 'nueva'
    return { text: '' }
  })
  on('fs.stat', (_, e) => {
    if (!dirs.includes(asWritten(e.path))) throw new Error('ENOENT')
    return { value: { kind: 'dir', size: 0, mtimeMs: 0, isLink: false } }
  })
  return { state, commands }
}

const BEFORE = 'C:\\Users\\test\\proyectos'
const MOVED = 'C:\\Users\\test\\facturas'

test('withFolder: a conversation recorded again is the newest, and only the newest 200 stay', () => {
  expect(withFolder([{ id: 'a', folder: 'x' }, { id: 'b', folder: 'y' }], 'a', 'z')).toEqual([{ id: 'b', folder: 'y' }, { id: 'a', folder: 'z' }])
  const many = Array.from({ length: 205 }, (_, n) => ({ id: `s${n}`, folder: 'f' }))
  const kept = withFolder(many, 'nuevo', 'g')
  expect(kept.length).toBe(200)
  expect(kept.at(-1)).toEqual({ id: 'nuevo', folder: 'g' })
  expect(kept[0]?.id).toBe('s6')
})

test('a session whose conversation has a recorded folder, started in another, moves there by /cd and says so', { timeoutMs: 30000 }, async ($, on) => {
  TOASTS.length = 0
  const { commands, state } = movingSession(on, { id: 's1', root: BEFORE }, ['C:/Users/test/facturas'])
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, sessionFolders: [{ id: 'otra', folder: BEFORE }, { id: 's1', folder: MOVED }] })
  await w.clock.advance(100)
  expect(commands).toEqual([['cd', MOVED]])
  expect(state.root).toBe(MOVED)
  expect(TOASTS).toContain(`speedy-code: esta conversación sigue en ${MOVED}`)
  // Not twice: later ticks find it there.
  await w.clock.advance(12000)
  expect(commands).toEqual([['cd', MOVED]])
  await ui.unmount()
})

test('a session with no record, one already in its recorded folder, or whose recorded folder is gone, starts where it is', { timeoutMs: 30000 }, async ($, on) => {
  TOASTS.length = 0
  const { commands } = movingSession(on, { id: 's1', root: BEFORE }, [])
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, sessionFolders: [{ id: 's1', folder: MOVED }] })
  await w.clock.advance(100)
  // The recorded folder does not exist any more: nothing moves, nothing is said.
  expect(commands).toEqual([])
  expect(TOASTS.some(text => text.includes('esta conversación sigue en'))).toBe(false)
  await ui.unmount()
})

test('no record for the conversation, or its recorded folder is the one it starts in: nothing moves', { timeoutMs: 30000 }, async ($, on) => {
  const { commands } = movingSession(on, { id: 's1', root: MOVED }, ['C:/Users/test/facturas', 'C:/Users/test/proyectos'])
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, sessionFolders: [{ id: 's1', folder: MOVED.toLowerCase() }, { id: 'otra', folder: BEFORE }] })
  await w.clock.advance(100)
  expect(commands).toEqual([])
  await ui.unmount()
})

test('a /cd typed by hand is recorded under the session’s id', { timeoutMs: 30000 }, async ($, on) => {
  const { commands } = movingSession(on, { id: 's1', root: BEFORE }, [])
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(100)
  expect(w.kept.sessionFolders).toBeUndefined()
  await $.command.run(typed('cd', MOVED))
  await w.clock.advance(6000)
  expect(commands).toEqual([['cd', MOVED]])
  expect(w.kept.sessionFolders).toEqual([{ id: 's1', folder: MOVED }])
  await ui.unmount()
})

test('Seguir esta and Nuevo Chat record the folder under the id the session has after the move', { timeoutMs: 30000 }, async ($, on) => {
  const { commands, state } = movingSession(on, { id: 's1', root: BEFORE }, ['C:/Users/test/facturas', 'C:/Users/test/proyectos'])
  const panes: string[] = []
  on('ui.open', (_, e) => { if (!panes.includes(e.id)) panes.push(e.id); return { value: { isPlaced: true } } })
  on('ui.panes', () => ({ value: panes.map(id => ({ id, title: id, isShown: true, isFocused: false, isPlaced: true })) }))
  on('fs.list', (_, e) => {
    const TREE: Record<string, Array<{ name: string, kind: 'file' | 'dir' }>> = {
      'c:/': [{ name: 'Users', kind: 'dir' }], 'c:/users': [{ name: 'test', kind: 'dir' }],
      'c:/users/test': [{ name: 'facturas', kind: 'dir' }, { name: 'proyectos', kind: 'dir' }], 'c:/users/test/proyectos': [], 'c:/users/test/facturas': []
    }
    const entries = TREE[asWritten(e.path ?? '').toLowerCase()]
    if (!entries) throw new Error('EPERM')
    return { value: entries.map(entry => ({ size: 0, mtimeMs: 0, isLink: false, ...entry })) }
  })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(100)
  const pane = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 60, scroll: { offset: 0, bodyRows: 20 } }, surface: 'terminal' })
  const ask = async () => { state.root = BEFORE; await menuAct(pane, 'work', 'C:/Users/test/facturas'); return $.ui.mount(BAND) }
  const kept = await ask()
  await kept.press({ key: 'new:keep' })
  await kept.unmount()
  expect(commands).toEqual([['cd', MOVED]])
  expect(w.kept.sessionFolders).toEqual([{ id: 's1', folder: MOVED }])
  // Nuevo Chat: /clear gives it another id, and that one is recorded.
  commands.length = 0
  const fresh = await ask()
  await fresh.press({ key: 'new:start' })
  await fresh.unmount()
  expect(commands.map(([command]) => command)).toEqual(['cd', 'clear', 'rename'])
  expect(w.kept.sessionFolders).toEqual([{ id: 's1', folder: MOVED }, { id: 'nueva', folder: MOVED }])
  await pane.unmount()
  await ui.unmount()
})

test('the prompt buttons copy the draft, paste the clipboard and clear it all', { timeoutMs: 30000 }, async ($, on) => {
  const fills: Array<{ text: string; mode?: string }> = []
  const copies: string[] = []
  on('prompt.read', () => ({ value: { text: 'Mi pregunta sobre React', cursor: 0 } }))
  on('prompt.fill', (_, e) => { fills.push({ text: e.text, mode: e.mode }); return { isFilled: true } })
  on('ui.copy', (_, e) => { copies.push(e.text); return { value: { isCopied: true } } })
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, 'useEffect(() => {})\r\n')
  await ui.post({ isClicked: true }, { in: 'speedy:copy' })
  await ui.post({ isClicked: true }, { in: 'speedy:paste' })
  await ui.post({ isClicked: true }, { in: 'speedy:clear' })
  expect(copies).toEqual(['Mi pregunta sobre React'])
  expect(fills).toEqual([{ text: 'useEffect(() => {})', mode: 'insert' }, { text: '', mode: 'replace' }])
  await ui.unmount()
})

test('ascii escapes every character past ASCII, as JSON reads it back', () => {
  expect(ascii('¿Mágica? ñandú')).toBe('\\u00bfM\\u00e1gica? \\u00f1and\\u00fa')
  expect(JSON.parse(`"${ascii('¿Mágica? ñandú')}"`)).toBe('¿Mágica? ñandú')
})

test('the wand sends the prompt to Groq and puts back the text it cleaned up, accents whole', { timeoutMs: 30000 }, async ($, on) => {
  const fills: Array<{ text: string; mode?: string }> = []
  const polish = { reply: '{"text": "\\u00bfUna varita m\\u00e1gica? Tom\\u00e1s el texto."}', sent: [] as string[] }
  on('prompt.read', () => ({ value: { text: 'eh una varita mágica tomás el texto', cursor: 0 } }))
  on('prompt.fill', (_, e) => { fills.push({ text: e.text, mode: e.mode }); return { isFilled: true } })
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', { on: false }, polish)
  await ui.post({ isClicked: true }, { in: 'speedy:polish' })
  // What polish.py is sent is ASCII alone, and reads back as the draft.
  expect(/^[\x00-\x7f]*$/.test(polish.sent[0] ?? '')).toBe(true)
  const ask = JSON.parse(polish.sent[0] ?? '{}') as { model: string; text: string; system: string }
  expect(ask.model).toBe('openai/gpt-oss-120b')
  expect(ask.text).toBe('eh una varita mágica tomás el texto')
  expect(fills).toEqual([{ text: '¿Una varita mágica? Tomás el texto.', mode: 'replace' }])
  await ui.unmount()
})

test('typed into while Groq answers, the wand overwrites nothing', { timeoutMs: 30000 }, async ($, on) => {
  let reads = 0
  const fills: string[] = []
  // The draft reads one way when the wand starts and another once Groq has answered.
  on('prompt.read', () => ({ value: { text: reads++ === 0 ? 'eh necesito un refactor' : 'eh necesito un refactor y algo más', cursor: 0 } }))
  on('prompt.fill', (_, e) => { fills.push(e.text); return { isFilled: true } })
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', { on: false }, { reply: '{"text": "Necesito un refactor."}', sent: [] })
  await ui.post({ isClicked: true }, { in: 'speedy:polish' })
  expect(fills).toEqual([])
  await ui.unmount()
})

test('where its pane has no room, the voice menu shows above the prompt, and its button closes it', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.open', () => ({ value: { isPlaced: false, reason: 'the terminal is narrower than 110 columns' } }))
  on('ui.close', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:voice' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /Voz:/ }))?.text).toMatch(/^ Voz: Elena \(Español - (Argentina|AR)\) $/)
  expect((await band.find({ type: 'Text', in: 'speedy:gender:Female' }))?.text).toContain('2')
  // No hotkeys: a tab is its label alone, no "1: " drawn before it.
  expect((await band.find({ type: 'Text', in: 'speedy:chosen:lang:es' }))?.text?.trim()).toBe('Español ▶')
  // The close control has no background under the pointer: a Client, clicked as the terminal reports it.
  await band.pointer({ type: 'down', x: 1, y: 0, button: 'left', in: 'speedy:menu-close' })
  await band.unmount()
  const after = await $.ui.mount(BAND)
  expect(await after.find({ type: 'Text', text: /Voz:/ })).toBeUndefined()
  await after.unmount()
  await ui.unmount()
})

test('picked above the prompt, a voice closes the menu', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.open', () => ({ value: { isPlaced: false, reason: 'narrow' } }))
  on('ui.close', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:voice' })
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:gender:Male' })
  await band.press({ key: 'es-CO-GonzaloNeural' })
  await band.unmount()
  expect(w.kept.picks).toEqual({ es: 'es-CO-GonzaloNeural', active: 'es' })
  const after = await $.ui.mount(BAND)
  expect(await after.find({ type: 'Text', text: /Voz:/ })).toBeUndefined()
  await after.unmount()
  await ui.unmount()
})

test('the image button asks Windows to press Alt+V, only when the clipboard holds an image', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, 'image')
  await ui.post({ isClicked: true }, { in: 'speedy:image' })
  expect(w.pressed.length).toBe(1)
  expect(w.pressed[0]).toContain('ContainsImage()')
  expect(w.pressed[0]).toContain("SendWait('%v')")
  await ui.unmount()
})

/** A history as clipboard.py writes it: two texts and two images, newest first. */
const HISTORY = JSON.stringify({
  next: 9,
  texts: [
    { id: 8, text: 'git status\ngit log', at: '2026-12-04 10:31' },
    { id: 6, text: 'Hola, ¿qué tal?', at: '2026-12-04 09:05' }
  ],
  images: [
    { id: 7, file: 'images/7.png', at: '2026-12-04 10:20', width: 40, height: 20, hash: 'a', thumb: { width: 2, height: 2, pixels: ['ff0000', '0000ff', '00ff00', 'ffffff'] } },
    { id: 5, file: 'images/5.png', at: '2026-12-04 08:00', width: 10, height: 10, hash: 'b', thumb: { width: 2, height: 2, pixels: ['000000', '000000', '000000', '000000'] } }
  ]
})

test('the session starts clipboard.py watching the clipboard, in the folder every session shares', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  const watcher = w.ran.find(argv => argv.some(arg => arg.endsWith('clipboard.py')))
  expect(watcher?.slice(-2)).toEqual(['watch', 'C:\\Users\\test\\speedy-code\\clipboard'])
  await ui.unmount()
})

test('▾ beside 📥 lists the texts copied, newest first; a press pastes one at the caret, as 📥 does, and closes the menu', { timeoutMs: 30000 }, async ($, on) => {
  COPIES.history = HISTORY
  const filled: Array<{ text: string; mode: string }> = []
  try {
    on('prompt.fill', (_, e) => { filled.push({ text: e.text, mode: e.mode }); return { isFilled: true } })
    const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    // The arrow is beside 📥, in its group, as the microphone has its own.
    expect((await ui.find({ type: 'Text', in: 'speedy:texts' }))?.text).toBe('▾ ')
    await ui.post({ isClicked: true }, { in: 'speedy:texts' })
    const band = await $.ui.mount(BAND)
    expect(await band.find({ type: 'Text', text: / 📥 Historial de Textos / })).toBeDefined()
    // In a grid: the numbers in two digits, when and how many lines before the text, every text as wide (padded).
    expect(await band.find({ type: 'Text', text: '01' })).toBeDefined()
    expect(await band.find({ type: 'Text', text: '02' })).toBeDefined()
    const first = (await band.find({ type: 'Text', in: 'speedy:copied-text:8' }))?.text ?? ''
    const second = (await band.find({ type: 'Text', in: 'speedy:copied-text:6' }))?.text ?? ''
    expect(first.startsWith(' git status ⏎ git log ')).toBe(true)
    expect(second.startsWith(' Hola, ¿qué tal? ')).toBe(true)
    expect(cells(first)).toBe(cells(second))
    expect(await band.find({ type: 'Text', text: ' 10:31 · 2 líneas' })).toBeDefined()
    expect(await band.find({ type: 'Text', text: ` 09:05${' '.repeat(11)}` })).toBeDefined()
    await band.post({ isClicked: true }, { in: 'speedy:copied-text:8' })
    expect(filled).toEqual([{ text: 'git status\ngit log', mode: 'insert' }])
    await band.unmount()
    const after = await $.ui.mount(BAND)
    expect(await after.find({ type: 'Text', text: / 📥 Historial de Textos / })).toBeUndefined()
    await after.unmount()
    await ui.unmount()
  } finally {
    COPIES.history = ''
  }
})

test('the popup of images stands by from the session’s start: ▾ wakes it, at once, and another stands by for the next ▾; a second ▾ while it comes up does nothing', { timeoutMs: 30000 }, async ($, on) => {
  COPIES.history = HISTORY
  COPIES.said = []
  let letUp = () => {}
  try {
    const before = COPIES.started
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await w.clock.advance(100)
    // Started as the session starts, unseen: no popup is up yet.
    expect(COPIES.started).toBe(before + 1)
    expect(COPIES.popups).toEqual([])
    COPIES.slow = new Promise<void>(resolve => { letUp = resolve })
    await ui.post({ isClicked: true }, { in: 'speedy:copied' })
    await w.clock.advance(100)
    // Woken, not started anew; the next one already stands by.
    expect(COPIES.popups).toEqual(['copies.ps1 C:\\Users\\test\\speedy-code\\clipboard'])
    expect(COPIES.started).toBe(before + 2)
    expect(COPIES.said[0]).toMatch(/^checked \nplace .*\nbranch .*\n$/)
    // Pressed again before it is up: nothing closes it, nothing starts.
    await ui.post({ isClicked: true }, { in: 'speedy:copied' })
    await w.clock.advance(100)
    letUp()
    await w.clock.advance(100)
    expect(COPIES.popups.length).toBe(1)
    expect(COPIES.started).toBe(before + 2)
    await ui.unmount()
  } finally {
    letUp()
    COPIES.slow = undefined
    COPIES.history = ''
    COPIES.popups = []
    COPIES.checked = []
  }
})

test('wakeText: the ids already in the prompt and the signature, a line each', () => {
  expect(wakeText([7, 5], '~\\proyectos', 'main')).toBe('checked 7,5\nplace ~\\proyectos\nbranch main\n')
  expect(wakeText([], '', '')).toBe('checked \nplace \nbranch \n')
})

test('▾ beside 🖼️ shows the images copied in a popup, as Windows + V does; the one picked is pasted as 🖼️ pastes', { timeoutMs: 30000 }, async ($, on) => {
  COPIES.history = HISTORY
  COPIES.popupSays = 'pick 5\r\n'
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    expect((await ui.find({ type: 'Text', in: 'speedy:copied' }))?.text).toBe('▾ ')
    await ui.post({ isClicked: true }, { in: 'speedy:copied' })
    await w.clock.settle()
    expect(COPIES.popups).toEqual(['copies.ps1 C:\\Users\\test\\speedy-code\\clipboard'])
    expect(w.pressed).toEqual(['image C:\\Users\\test\\speedy-code\\clipboard\\images\\5.png'])
    // The popup takes the menu's place: none opens above the prompt.
    const band = await $.ui.mount(BAND)
    expect(await band.find({ type: 'Text', text: / 🖼️ Historial de Imágenes / })).toBeUndefined()
    await band.unmount()
    await ui.unmount()
  } finally {
    COPIES.history = ''
    COPIES.popupSays = ''
    COPIES.popups = []
  }
})

test('a box checked in the popup pastes its image with the popup still up, one more for each; unchecked, takes it out of the prompt; its 🗑️ forgets that one image', { timeoutMs: 30000 }, async ($, on) => {
  COPIES.history = HISTORY
  COPIES.popupSays = 'paste 7\r\npaste 5\r\nunpaste 7\r\ndelete 7\r\ninfo 5\r\ninfo 99\r\n'
  COPIES.checked = []
  DIALOG.asked = []
  TOASTS.length = 0
  // The draft as Claude Code keeps it: an `[Image #N]` for each image pasted, until the mod writes it anew.
  let pasted: string[] = []
  let written: string | undefined
  const fills: Array<{ text: string, mode?: string }> = []
  on('prompt.read', () => ({ value: { text: written ?? `Mirá ${pasted.map((_, index) => `[Image #${index + 1}]`).join(' ')} esto`, cursor: 0 } }))
  on('prompt.fill', (_, e) => { fills.push({ text: e.text, mode: e.mode }); written = e.text; return { isFilled: true } })
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    pasted = w.pressed
    await ui.post({ isClicked: true }, { in: 'speedy:copied' })
    await w.clock.settle()
    expect(w.pressed).toEqual([
      'image C:\\Users\\test\\speedy-code\\clipboard\\images\\7.png',
      'image C:\\Users\\test\\speedy-code\\clipboard\\images\\5.png'
    ])
    // 7 was [Image #1]: unchecked, it leaves the prompt, and the rest stays as it was.
    expect(fills).toEqual([{ text: 'Mirá [Image #2] esto', mode: 'replace' }])
    const forgot = w.ran.find(argv => argv.includes('forget'))
    expect(forgot?.slice(-4)).toEqual(['forget', 'C:\\Users\\test\\speedy-code\\clipboard', 'images', '7'])
    // A card's ⓘ: that image's name, date, kind, size and path in the dialog, the popup still up; one no longer
    // kept says so.
    expect(FILE_INFO.asked.at(-1)).toBe('C:\\Users\\test\\speedy-code\\clipboard\\images\\5.png')
    expect(FILE_INFO.briefs.at(-1)).toBe('1')
    expect(DIALOG.asked).toEqual(['info'])
    expect(TOASTS).toContain('speedy-code: esa imagen ya no está guardada.')
    // Opened again, the popup checks the box of 5, still in the prompt.
    COPIES.popupSays = ''
    await ui.post({ isClicked: true }, { in: 'speedy:copied' })
    await w.clock.settle()
    expect(COPIES.checked).toEqual(['', '5'])
    await ui.unmount()
  } finally {
    COPIES.history = ''
    COPIES.popupSays = ''
    COPIES.popups = []
    COPIES.checked = []
  }
})

test('withoutImage takes one [Image #N] out of the draft, and a space beside it', () => {
  expect(withoutImage('Mirá [Image #1] [Image #2] esto', 1)).toBe('Mirá [Image #2] esto')
  expect(withoutImage('Mirá [Image #2]', 2)).toBe('Mirá')
  expect(withoutImage('[Image #3]', 3)).toBe('')
  expect(withoutImage('sin imágenes', 4)).toBe('sin imágenes')
})

test('where the popup does not come up (a Mac with no pywebview) ▾ beside 🖼️ shows the previews above the prompt; a press pastes one', { timeoutMs: 30000 }, async ($, on) => {
  COPIES.history = HISTORY
  COPIES.isPopupMissing = true
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await ui.post({ isClicked: true }, { in: 'speedy:copied' })
    const band = await $.ui.mount(BAND)
    expect(await band.find({ type: 'Text', text: / 🖼️ Historial de Imágenes / })).toBeDefined()
    expect(await band.find({ type: 'Text', text: ' · 10:20' })).toBeDefined()
    expect(await band.find({ type: 'Text', text: ' · 08:00' })).toBeDefined()
    expect(await band.find({ type: 'Text', text: '01' })).toBeDefined()
    expect(await band.find({ type: 'Text', text: '02' })).toBeDefined()
    await band.post({ isClicked: true }, { in: 'speedy:copied-image:5' })
    expect(w.pressed).toEqual(['image C:\\Users\\test\\speedy-code\\clipboard\\images\\5.png'])
    await band.unmount()
    await ui.unmount()
  } finally {
    COPIES.history = ''
    COPIES.isPopupMissing = false
    COPIES.popups = []
  }
})

test('on a Mac a card of ▼ imágenes pasted again goes by clipboard.js put, so the history does not keep it twice', { timeoutMs: 30000 }, async ($, on) => {
  COPIES.history = HISTORY
  COPIES.isPopupMissing = true
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, 'image', { on: false }, undefined, 'mac')
    await ui.post({ isClicked: true }, { in: 'speedy:copied' })
    const band = await $.ui.mount(BAND)
    await band.post({ isClicked: true }, { in: 'speedy:copied-image:5' })
    const repasted = w.pressed.filter(one => one.startsWith('mac image'))
    expect(repasted.length).toBe(1)
    expect(repasted[0]).toMatch(/^mac image \/Users\/test\/Library\/Application Support\/speedy-code\/clipboard\/images\/5\.png by .*speedy-code\/hooks\/clipboard\.js$/)
    await band.unmount()
    await ui.unmount()
  } finally {
    COPIES.history = ''
    COPIES.isPopupMissing = false
    COPIES.popups = []
  }
})

test('the ▾ menus of copies say so when nothing was copied yet', { timeoutMs: 30000 }, async ($, on) => {
  // The popup of images never comes up, from the start: the menu above the prompt shows them.
  COPIES.isPopupMissing = true
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:texts' })
  const band = await $.ui.mount(BAND)
  expect(await band.find({ type: 'Text', text: /Todavía no copiaste ningún texto/ })).toBeDefined()
  await band.unmount()
  try {
    await ui.post({ isClicked: true }, { in: 'speedy:copied' })
    const images = await $.ui.mount(BAND)
    expect(await images.find({ type: 'Text', text: /Todavía no copiaste ninguna imagen/ })).toBeDefined()
    await images.unmount()
  } finally {
    COPIES.isPopupMissing = false
    COPIES.popups = []
  }
  await ui.unmount()
})

test('copiesOf reads clipboard.py\'s history, and textLine puts a text copied in one line', () => {
  const copies = copiesOf(HISTORY, 'C:/Users/test/speedy-code/clipboard')
  expect(copies.texts.map(one => one.id)).toEqual([8, 6])
  expect(copies.images.map(one => one.path)).toEqual(['C:/Users/test/speedy-code/clipboard/images/7.png', 'C:/Users/test/speedy-code/clipboard/images/5.png'])
  expect(copiesOf('not json', '/x')).toEqual({ texts: [], images: [] })
  expect(textLine('  uno\r\ndos\t\ttres  ', 40)).toBe('uno ⏎ dos tres')
  expect(textLine('una línea muy larga que no entra', 10)).toBe('una línea…')
  // A sign every terminal draws two cells wide is counted so, whatever it was written with: its row keeps its
  // columns. What takes no cell (joiners, zero-width spaces, skin tones) goes.
  expect(textLine('listo ✅ y 漢 ok', 40)).toBe('listo ✅️ y 漢️ ok')
  expect(textLine('a​b 👍🏽 c 🗑 d ✈︎ e', 40)).toBe('ab 👍️ c 🗑️ d ✈ e')
  expect(cells(textLine('✅✅✅✅✅✅', 7))).toBeLessThanOrEqual(7)
  expect([copiedNumber(0), copiedNumber(14)]).toEqual(['01', '15'])
  expect(copiedMeta('uno\ndos\ntres', '2026-12-04 16:24')).toBe('16:24 · 3 líneas')
  expect(copiedMeta('uno', '2026-12-04 16:24')).toBe('16:24')
})

test('🗑️ under each ▾ menu of copies forgets them all: clipboard.py clears the texts, or the images', { timeoutMs: 30000 }, async ($, on) => {
  COPIES.history = HISTORY
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await ui.post({ isClicked: true }, { in: 'speedy:texts' })
    const texts = await $.ui.mount(BAND)
    expect((await texts.find({ type: 'Text', in: 'speedy:copied-clear:texts' }))?.text).toBe(' 🗑️ Borrar Historial ')
    await texts.post({ isClicked: true }, { in: 'speedy:copied-clear:texts' })
    await texts.unmount()
    // The images' popup says `clear` for its "Borrar Historial".
    COPIES.popupSays = 'clear\r\n'
    await ui.post({ isClicked: true }, { in: 'speedy:copied' })
    await w.clock.settle()
    expect(w.ran.filter(argv => argv.includes('clear')).map(argv => [argv.at(-4)?.split('/').at(-1), ...argv.slice(-3)])).toEqual([
      ['clipboard.py', 'clear', 'C:\\Users\\test\\speedy-code\\clipboard', 'texts'],
      ['clipboard.py', 'clear', 'C:\\Users\\test\\speedy-code\\clipboard', 'images']
    ])
    await ui.unmount()
  } finally {
    COPIES.history = ''
    COPIES.popupSays = ''
    COPIES.popups = []
  }
})

test('on a Mac nothing watches the clipboard: 📥 keeps the text it pastes, by clipboard.js, and its menu says so', { timeoutMs: 30000 }, async ($, on) => {
  on('prompt.fill', () => ({ isFilled: true }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, 'hola', { on: false }, undefined, 'mac')
  expect(w.ran.some(argv => argv.some(arg => arg.endsWith('clipboard.py')))).toBe(false)
  await ui.post({ isClicked: true }, { in: 'speedy:paste' })
  const keeps = w.ran.filter(argv => argv.some(arg => arg.endsWith('clipboard.js')))
  expect(keeps.map(argv => [...argv.slice(0, 3), ...argv.slice(-2)])).toEqual([['osascript', '-l', 'JavaScript', 'keep', '/Users/test/Library/Application Support/speedy-code/clipboard']])
  await ui.post({ isClicked: true }, { in: 'speedy:texts' })
  const band = await $.ui.mount(BAND)
  expect(await band.find({ type: 'Text', text: /Todavía no hay textos copiados: copiá uno con este menú abierto/ })).toBeDefined()
  await band.unmount()
  await ui.unmount()
})

test('on a Mac 🖼️ keeps the image it pasted, ▾ opens copies.py at once (the popup keeps what the clipboard holds itself), and its Borrar Historial clears by clipboard.js', { timeoutMs: 30000 }, async ($, on) => {
  COPIES.history = HISTORY
  try {
    const folder = '/Users/test/Library/Application Support/speedy-code/clipboard'
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, 'image', { on: false }, undefined, 'mac')
    await ui.post({ isClicked: true }, { in: 'speedy:image' })
    COPIES.popupSays = 'clear\r\n'
    await ui.post({ isClicked: true }, { in: 'speedy:copied' })
    await w.clock.settle()
    expect(COPIES.popups).toEqual([`copies.py ${folder}`])
    const scripts = w.ran.filter(argv => argv.some(arg => arg.endsWith('clipboard.js')))
    expect(scripts.map(argv => argv.slice(4))).toEqual([['keep-gif', folder], ['keep', folder], ['clear', folder, 'images']])
    await ui.unmount()
  } finally {
    COPIES.history = ''
    COPIES.popupSays = ''
    COPIES.popups = []
  }
})

test('on a Mac, while ▼ textos is open, clipboard.js follows the clipboard: a copy made meanwhile comes in', { timeoutMs: 30000 }, async ($, on) => {
  COPIES.history = HISTORY
  try {
    const folder = '/Users/test/Library/Application Support/speedy-code/clipboard'
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, 'image', { on: false }, undefined, 'mac')
    await ui.post({ isClicked: true }, { in: 'speedy:texts' })
    const band = await $.ui.mount(BAND)
    const rows = async () => (await band.findAll({ type: 'Client' })).map(client => String(client.key ?? '')).filter(key => key.startsWith('speedy:copied-text:'))
    expect(await rows()).toEqual(['speedy:copied-text:8', 'speedy:copied-text:6'])
    // clipboard.js keeps the copy made meanwhile in history.json: the open menu shows it at the next look.
    const history = JSON.parse(HISTORY)
    history.texts.unshift({ id: 9, text: 'copiado recién', at: '2026-12-04 10:40' })
    COPIES.history = JSON.stringify(history)
    await w.clock.advance(3100)
    const follows = w.ran.filter(argv => argv.some(arg => arg.endsWith('clipboard.js')) && argv.includes('follow'))
    expect(follows.length).toBeGreaterThanOrEqual(2)
    expect(follows[0]?.slice(4)).toEqual(['follow', folder])
    expect(await rows()).toEqual(['speedy:copied-text:9', 'speedy:copied-text:8', 'speedy:copied-text:6'])
    expect((await band.find({ type: 'Text', in: 'speedy:copied-text:9' }))?.text.startsWith(' copiado recién ')).toBe(true)
    await ui.unmount()
  } finally {
    COPIES.history = ''
  }
})

test('+ beside ⏎ asks the name of the new conversation, then starts it by /clear and names it by /rename', { timeoutMs: 30000 }, async ($, on) => {
  const commands: Array<[string, string | undefined]> = []
  on('command.run', (_, e) => { commands.push([e.command, e.args]); return { text: '' } })
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  expect((await ui.find({ type: 'Text', in: 'speedy:new' }))?.text).toBe(' + ')
  await ui.post({ isClicked: true }, { in: 'speedy:new' })
  expect(commands).toEqual([])
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /Nuevo Chat/ }))?.text).toBe(' + Nuevo Chat ')
  const field = (await band.find({ type: 'Input' }))?.key ?? ''
  // Enter in the field starts it.
  await band.input({ key: field, text: ' ahorro ', kind: 'submit' })
  await band.unmount()
  expect(commands.map(([command, args]) => [command, args || ''])).toEqual([['clear', ''], ['rename', 'ahorro']])
  // No name, by the button: /clear alone.
  commands.length = 0
  await ui.post({ isClicked: true }, { in: 'speedy:new' })
  const again = await $.ui.mount(BAND)
  await again.press({ key: 'new:start' })
  expect(commands.map(([command]) => command)).toEqual(['clear'])
  await again.unmount()
  await ui.unmount()
})

test('the explorer is open from the start, and a new conversation or a move shows it again on the session’s folder', { timeoutMs: 30000 }, async ($, on) => {
  const HERE = 'C:\\Users\\test\\proyectos'
  const THERE = 'C:\\Users\\test\\facturas'
  const place = { root: HERE }
  on('session.root', () => ({ value: place.root }))
  on('session.cwd', () => ({ value: HERE }))
  on('command.run', (_, e) => { if (e.command === 'cd') place.root = e.args ?? place.root; return { text: '' } })
  const panes: string[] = []
  on('ui.open', (_, e) => { if (!panes.includes(e.id)) panes.push(e.id); return { value: { isPlaced: true } } })
  on('ui.close', (_, e) => { panes.splice(panes.indexOf(e.id), 1); return { value: undefined } })
  on('ui.panes', () => ({ value: panes.map(id => ({ id, title: id, isShown: true, isFocused: false, isPlaced: true })) }))
  const TREE: Record<string, Array<{ name: string, kind: 'file' | 'dir' }>> = {
    'c:/': [{ name: 'Users', kind: 'dir' }],
    'c:/users': [{ name: 'test', kind: 'dir' }],
    'c:/users/test': [{ name: 'facturas', kind: 'dir' }, { name: 'proyectos', kind: 'dir' }],
    'c:/users/test/proyectos': [],
    'c:/users/test/facturas': []
  }
  on('fs.stat', (_, e) => {
    if (!TREE[asWritten(e.path).toLowerCase()]) throw new Error('ENOENT')
    return { value: { kind: 'dir', size: 0, mtimeMs: 0, isLink: false } }
  })
  on('fs.list', (_, e) => {
    const entries = TREE[asWritten(e.path ?? '').toLowerCase()]
    if (!entries) throw new Error('EPERM')
    return { value: entries.map(entry => ({ size: 0, mtimeMs: 0, isLink: false, ...entry })) }
  })
  const shown = async () => {
    const pane = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 60, scroll: { offset: 0, bodyRows: 20 } }, surface: 'terminal' })
    const rows = (await explorerRows(pane)).map(row => row.text.trim())
    await pane.unmount()
    return rows.find(row => row.endsWith('●'))
  }
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(100)
  // Open as the session starts, on its folder.
  expect(panes).toEqual(['speedy-code-explorer'])
  expect(await shown()).toBe('▾ proyectos ●')
  // Closed by hand, a new conversation opens it again.
  await ui.post({ isClicked: true }, { in: 'speedy:place' })
  expect(panes).toEqual([])
  await $.command.run(typed('clear'))
  await w.clock.advance(100)
  expect(panes).toEqual(['speedy-code-explorer'])
  // The session moved: the explorer shows the folder it went to.
  await $.command.run(typed('cd', THERE))
  await w.clock.advance(100)
  expect(await shown()).toBe('▾ facturas ●')
  await ui.unmount()
})

test('📍 on a folder of the explorer opens the + menu for it: a new conversation there by /cd, /clear and /rename, this one moved there by /cd alone, or nothing', { timeoutMs: 30000 }, async ($, on) => {
  const commands: Array<[string, string]> = []
  const HERE = 'C:\\Users\\test\\proyectos'
  const place = { root: HERE, isBlocked: false }
  on('session.root', () => ({ value: place.root }))
  on('command.run', (_, e) => {
    commands.push([e.command, e.args ?? ''])
    if (e.command === 'cd' && !place.isBlocked) place.root = e.args ?? place.root
    return { text: '' }
  })
  // The explorer, open on the session's folder, with a folder beside it.
  const panes: string[] = []
  on('ui.open', (_, e) => { if (!panes.includes(e.id)) panes.push(e.id); return { value: { isPlaced: true } } })
  on('ui.panes', () => ({ value: panes.map(id => ({ id, title: id, isShown: true, isFocused: false, isPlaced: true })) }))
  on('session.cwd', () => ({ value: HERE }))
  const TREE: Record<string, Array<{ name: string, kind: 'file' | 'dir' }>> = {
    'c:/': [{ name: 'Users', kind: 'dir' }],
    'c:/users': [{ name: 'test', kind: 'dir' }],
    'c:/users/test': [{ name: 'facturas', kind: 'dir' }, { name: 'proyectos', kind: 'dir' }],
    'c:/users/test/proyectos': [],
    'c:/users/test/facturas': []
  }
  on('fs.stat', (_, e) => {
    if (!TREE[asWritten(e.path).toLowerCase()]) throw new Error('ENOENT')
    return { value: { kind: 'dir', size: 0, mtimeMs: 0, isLink: false } }
  })
  on('fs.list', (_, e) => {
    const entries = TREE[asWritten(e.path ?? '').toLowerCase()]
    if (!entries) throw new Error('EPERM')
    return { value: entries.map(entry => ({ size: 0, mtimeMs: 0, isLink: false, ...entry })) }
  })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  // The explorer is open from the start.
  await w.clock.advance(100)
  const pane = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 60, scroll: { offset: 0, bodyRows: 20 } }, surface: 'terminal' })
  const folder = 'C:/Users/test/facturas'
  const THERE = 'C:\\Users\\test\\facturas'
  const ask = async () => {
    commands.length = 0
    place.root = HERE
    await menuAct(pane, 'work', folder)
    return $.ui.mount(BAND)
  }
  // The menu says where, and names the conversation after the folder unless another name is typed.
  const fresh = await ask()
  expect((await fresh.find({ type: 'Text', text: /Trabajar en/ }))?.text).toContain(THERE)
  expect((await fresh.find({ type: 'Input' }))?.props?.value).toBe('facturas')
  await fresh.press({ key: 'new:start' })
  await fresh.unmount()
  expect(commands).toEqual([['cd', THERE], ['clear', ''], ['rename', 'facturas']])
  // Seguir esta: this conversation moves there, nothing cleared.
  const kept = await ask()
  await kept.press({ key: 'new:keep' })
  await kept.unmount()
  expect(commands).toEqual([['cd', THERE]])
  // Cancelar: nothing runs, and the menu is gone.
  const canceled = await ask()
  await canceled.press({ key: 'new:cancel' })
  await canceled.unmount()
  expect(commands).toEqual([])
  const after = await $.ui.mount(BAND)
  expect(await after.find({ type: 'Text', text: /Trabajar en/ })).toBeUndefined()
  await after.unmount()
  // A move that did not happen clears nothing: the conversation stays where it was.
  place.isBlocked = true
  const blocked = await ask()
  await blocked.press({ key: 'new:start' })
  await blocked.unmount()
  expect(commands).toEqual([['cd', THERE]])
  expect(TOASTS.at(-1)).toBe(`speedy-code: no pude pasar a ${THERE}; escribí /cd ${THERE}`)
  place.isBlocked = false
  // The folder the session already works in opens nothing.
  commands.length = 0
  place.root = THERE
  await menuAct(pane, 'work', folder)
  await w.clock.advance(100)
  expect(TOASTS.at(-1)).toBe('speedy-code: la sesión ya trabaja en facturas.')
  const same = await $.ui.mount(BAND)
  expect(await same.find({ type: 'Text', text: /Trabajar en/ })).toBeUndefined()
  await same.unmount()
  expect(commands).toEqual([])
  await pane.unmount()
  await ui.unmount()
})

test('the exit button runs /exit', { timeoutMs: 30000 }, async ($, on) => {
  const commands: string[] = []
  on('command.run', (_, e) => { commands.push(e.command); return { text: '' } })
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:exit' })
  expect(commands).toEqual(['exit'])
  await ui.unmount()
})

test('leaving, the command that resumes the session goes to the clipboard; a /clear copies nothing', { timeoutMs: 30000 }, async ($, on) => {
  const w = world(on, {})
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await $.session.end({ reason: 'clear', sessionId: 'a1b2-c3', resume: { id: 'a1b2-c3' } })
  expect(w.copied).toEqual([])
  await $.session.end({ reason: 'prompt_input_exit', sessionId: 'a1b2-c3', resume: { id: 'a1b2-c3' } })
  expect(w.copied).toEqual(['env claude --resume a1b2-c3'])
})

test('leaving starts leave.py with the command, to clear the terminal and write it there once Claude Code ended', { timeoutMs: 30000 }, async ($, on) => {
  const w = world(on, {})
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await $.session.end({ reason: 'clear', sessionId: 'a1b2-c3', resume: { id: 'a1b2-c3' } })
  expect(w.ran.filter(argv => argv.some(part => part.endsWith('/hooks/leave.py')))).toEqual([])
  await $.session.end({ reason: 'prompt_input_exit', sessionId: 'a1b2-c3', resume: { id: 'a1b2-c3' } })
  const started = w.ran.filter(argv => argv.some(part => part.endsWith('/hooks/leave.py')))
  expect(started.length).toBe(1)
  expect(started[0].at(-1)).toBe('claude --resume a1b2-c3')
})

test('the command back to a session goes to its folder first when it is not the terminal\'s', { timeoutMs: 30000 }, async () => {
  expect(leaveCommand('a1b2-c3', 'C:/A', 'c:\\a\\', 'windows')).toBe('claude --resume a1b2-c3')
  expect(leaveCommand('a1b2-c3', 'C:/B', 'C:/A', 'windows')).toBe('cd C:\\B; claude --resume a1b2-c3')
  expect(leaveCommand('a1b2-c3', "C:/Mis cosas/it's", 'C:/A', 'windows')).toBe("cd 'C:\\Mis cosas\\it''s'; claude --resume a1b2-c3")
  expect(leaveCommand('a1b2-c3', '/Users/me/b', '/Users/me/a', 'mac')).toBe('cd /Users/me/b; claude --resume a1b2-c3')
  expect(leaveCommand('a1b2-c3', "/tmp/my dir/it's", '/tmp', 'mac')).toBe("cd '/tmp/my dir/it'\\''s'; claude --resume a1b2-c3")
  // PowerShell reads a typographic quote as a quote: each is doubled inside the quotes, as the plain one.
  expect(leaveCommand('a1b2-c3', 'C:/x\u2019; calc; \u2019', 'C:/A', 'windows')).toBe("cd 'C:\\x\u2019\u2019; calc; \u2019\u2019'; claude --resume a1b2-c3")
  // A bare \\ is an escape to a POSIX shell: such a folder is quoted. A name with an escape sequence is never written.
  expect(leaveCommand('a1b2-c3', '/tmp/a\\b', '/tmp', 'mac')).toBe("cd '/tmp/a\\b'; claude --resume a1b2-c3")
  expect(leaveCommand('a1b2-c3', '/tmp/a\u001b[2Jb', '/tmp', 'mac')).toBe('claude --resume a1b2-c3')
  // Capitals part folders outside Windows; an id that is not one gives no command; no folder known, the command alone.
  expect(leaveCommand('a1b2-c3', '/Users/me/A', '/Users/me/a', 'mac')).toBe('cd /Users/me/A; claude --resume a1b2-c3')
  expect(leaveCommand("a'; calc", 'C:/B', 'C:/A', 'windows')).toBe('')
  expect(leaveCommand('a1b2-c3', '', 'C:/A', 'windows')).toBe('claude --resume a1b2-c3')
})

test('however wide the terminal, the menus show framed above the prompt, never in a pane', { timeoutMs: 30000 }, async ($, on) => {
  const opened: string[] = []
  on('ui.open', (_, e) => { opened.push(e.id); return { value: { isPlaced: true } } })
  on('ui.close', () => ({ value: undefined }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:voice' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /Voz:/ }))?.text).toContain('Elena')
  await band.unmount()
  await ui.post({ isClicked: true }, { in: 'speedy:mics' })
  const micBand = await $.ui.mount(BAND)
  expect((await micBand.find({ type: 'Text', text: /Micrófono / }))?.text).toBe(' Micrófono ')
  await micBand.unmount()
  // The explorer alone, open as the session starts.
  expect(opened.filter(id => id !== 'speedy-code-explorer')).toEqual([])
  await ui.unmount()
})

test('the switch lists one gender at a time: women first, men once picked', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:voice' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', in: 'speedy:gender:Female' }))?.text).toBe(' ♀ Mujeres  2 ')
  expect((await band.find({ type: 'Text', in: 'speedy:gender:Male' }))?.text).toBe(' ♂ Hombres  1 ')
  expect((await band.find({ type: 'Text', in: 'speedy:chosen:voice:es-AR-ElenaNeural' }))?.text).toContain('Elena')
  expect(await band.find({ type: 'Text', text: /^Gonzalo +$/ })).toBeUndefined()
  await band.post({ isClicked: true }, { in: 'speedy:gender:Male' })
  await band.unmount()
  const men = await $.ui.mount(BAND)
  expect(await men.find({ type: 'Text', text: /^Gonzalo +$/ })).toBeDefined()
  expect(await men.find({ key: 'speedy:chosen:voice:es-AR-ElenaNeural' })).toBeUndefined()
  await men.unmount()
  await ui.unmount()
})

test('voiceSample: each voice says who it is, in its language, as the narrator it will be', () => {
  expect(voiceSample({ lang: 'es', name: 'Jorge', gender: 'Male' })).toBe('Hola, soy la voz de Jorge y seré tu narrador.')
  expect(voiceSample({ lang: 'es', name: 'Elena', gender: 'Female' })).toBe('Hola, soy la voz de Elena y seré tu narradora.')
  expect(voiceSample({ lang: 'en', name: 'Guy', gender: 'Male' })).toBe("Hello, I'm the voice of Guy, and I'll be your narrator.")
  expect(voiceSample({ lang: 'it', name: 'Elsa', gender: 'Female' })).toBe('Ciao, sono la voce di Elsa e sarò la tua narratrice.')
  // A language it has no sentence for says the Spanish one.
  expect(voiceSample({ lang: 'xx', name: 'Ana', gender: 'Female' })).toBe('Hola, soy la voz de Ana y seré tu narradora.')
})

test('▶ beside a voice says its sample with that voice: no popup, nothing kept in the history, nothing picked, the menu stays; ⏸ ends it', { timeoutMs: 30000 }, async ($, on) => {
  const talks = { on: true }
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', { on: false }, { reply: '', sent: [] }, 'windows', talks)
  try {
    await w.clock.advance(200)
    await ui.post({ isClicked: true }, { in: 'speedy:voice' })
    const sign = async () => {
      const band = await $.ui.mount(BAND)
      const found = await band.find({ type: 'Text', in: 'speedy:sample:es-AR-ElenaNeural' })
      await band.unmount()
      return [found?.text, found?.props.color]
    }
    // Every voice has its green ▶, the one chosen too, left of its mark.
    expect(await sign()).toEqual([' ▶', '#51cf66'])
    const before = w.spoken.length
    const ran = w.ran.length
    const band = await $.ui.mount(BAND)
    await band.post({ isClicked: true }, { in: 'speedy:sample:es-AR-ElenaNeural' })
    await band.unmount()
    await w.clock.advance(200)
    expect(w.spoken.length).toBe(before + 1)
    const said = w.spoken.at(-1) ?? {}
    expect(said.NARRATOR_TEXT).toBe('Hola, soy la voz de Elena y seré tu narradora.')
    expect(said.NARRATOR_VOICE).toBe('es-AR-ElenaNeural')
    expect(said.NARRATOR_SAVE_AS ?? '').toBe('')
    expect(said.NARRATOR_ONLY_MAKE).toBeUndefined()
    // Kept for good once made, in a folder of its own that OpenCode's mod shares: the next ▶ says it at once.
    expect(said.NARRATOR_KEEP_IN).toMatch(/speedy-code\\voices$/)
    expect(w.ran.slice(ran).some(argv => argv.join(' ').includes('view_file'))).toBe(false)
    // While it is made and while it sounds, a yellow ⏸; pressed, it ends the sample, and ▶ is back.
    expect(await sign()).toEqual([' ⏸︎', '#ffd43b'])
    const again = await $.ui.mount(BAND)
    await again.post({ isClicked: true }, { in: 'speedy:sample:es-AR-ElenaNeural' })
    await again.unmount()
    await w.clock.advance(300)
    expect(await sign()).toEqual([' ▶', '#51cf66'])
    expect(w.spoken.length).toBe(before + 1)
    // The menu is still up, and the voice narrating is still Elena.
    const still = await $.ui.mount(BAND)
    expect((await still.find({ type: 'Text', text: /Voz:/ }))?.text).toContain('Elena')
    await still.unmount()
    await ui.unmount()
  } finally {
    talks.on = false
  }
})

test('the reload button runs /reload-plugins', { timeoutMs: 30000 }, async ($, on) => {
  const commands: string[] = []
  on('command.run', (_, e) => { commands.push(e.command); return { text: '' } })
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:reload' })
  expect(commands).toEqual(['reload-plugins'])
  // With nothing new on GitHub, nothing is merged.
  expect(GIT.merges).toBe(0)
  await ui.unmount()
})

test('a newer version on GitHub puts the update mark in the status line file; the reload button takes it, then reloads', { timeoutMs: 30000 }, async ($, on) => {
  GIT.behind = 2
  GIT.merges = 0
  try {
    const commands: string[] = []
    on('command.run', (_, e) => { commands.push(e.command); return { text: '' } })
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await w.clock.advance(100)
    expect(w.ran.some(argv => argv[0] === 'git' && argv.includes('fetch'))).toBe(true)
    expect(w.files.at(-1)?.includes('"update": true')).toBe(true)
    await ui.post({ isClicked: true }, { in: 'speedy:reload' })
    await w.clock.advance(100)
    expect(w.ran.some(argv => argv[0] === 'git' && argv.includes('merge') && argv.includes('--ff-only') && argv.includes('origin/main'))).toBe(true)
    expect(GIT.merges).toBe(1)
    expect(commands).toEqual(['reload-plugins'])
    // Up to date: the mark goes.
    expect(w.files.at(-1)?.includes('"update"')).toBe(false)
    await ui.unmount()
  } finally {
    GIT.behind = 0
    GIT.merges = 0
  }
})

test('an update that cannot be taken says why, keeps the mark, and reloads nothing', { timeoutMs: 30000 }, async ($, on) => {
  GIT.behind = 1
  GIT.merges = 0
  GIT.mergeFails = true
  try {
    const commands: string[] = []
    TOASTS.length = 0
    on('command.run', (_, e) => { commands.push(e.command); return { text: '' } })
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await w.clock.advance(100)
    await ui.post({ isClicked: true }, { in: 'speedy:reload' })
    await w.clock.advance(100)
    expect(GIT.merges).toBe(1)
    expect(commands).toEqual([])
    expect(TOASTS.some(text => text.includes('no pude actualizar') && text.includes('local changes'))).toBe(true)
    expect(w.files.at(-1)?.includes('"update": true')).toBe(true)
    await ui.unmount()
  } finally {
    GIT.behind = 0
    GIT.merges = 0
    GIT.mergeFails = false
  }
})

test('modelOf knows a model by its id, a dated or [1m] id, and its alias', () => {
  expect(modelOf('claude-opus-5-5')?.[1]).toBe('Opus 5.5')
  expect(modelOf('claude-opus-5-5[1m]')?.[1]).toBe('Opus 5.5')
  expect(modelOf('claude-opus-5-5-20260921')?.[1]).toBe('Opus 5.5')
  // A longer id that only starts the same is another model.
  expect(modelOf('claude-opus-5-5-fast')).toBeUndefined()
  expect(modelOf('sonnet')?.[1]).toBe('Sonnet 5.5')
  expect(modelOf('claude-fable-5-2')?.[1]).toBe('Fable 5.2')
  expect(modelOf('claude-opus-4-8')).toBeUndefined()
  // A model the menu lacks is still named as its line and version, dated or not; what is no Claude id stays as written.
  expect(modelLabel('claude-opus-4-8')).toBe('Opus 4.8')
  expect(modelLabel('claude-opus-4-5-20251101[1m]')).toBe('Opus 4.5')
  expect(modelLabel('claude-opus-5')).toBe('Opus 5')
  expect(modelLabel('gpt-9')).toBe('gpt-9')
  expect(modelLabel('')).toBe('modelo')
})

/** One model as `GET /v1/models` lists it. */
const listed = (id: string, name: string, at: string, line?: string) => ({ type: 'model', id, display_name: name, created_at: `${at}T00:00:00Z`, ...(line ? { line } : {}), max_tokens: 128000 })
/** Anthropic's list on 2026-12-23, the newest first: Opus 5.6 and Sonnet 5.6 are the ones the mod's own list lacks. */
const ANTHROPIC_LIST = {
  data: [
    listed('claude-sonnet-5-6', 'Claude Sonnet 5.6', '2026-12-21', 'sonnet'),
    listed('claude-opus-5-6', 'Claude Opus 5.6', '2026-12-21', 'opus'),
    listed('claude-fable-5-2', 'Claude Fable 5.2', '2026-11-09', 'fable'),
    listed('claude-haiku-5-5', 'Claude Haiku 5.5', '2026-10-07', 'haiku'),
    listed('claude-sonnet-5-5', 'Claude Sonnet 5.5', '2026-09-28', 'sonnet'),
    listed('claude-opus-5-5', 'Claude Opus 5.5', '2026-09-21', 'opus'),
    listed('claude-opus-4-5-20251101', 'Claude Opus 4.5', '2025-11-24', 'opus'),
  ],
  has_more: false,
}
const NEWEST = [
  { id: 'claude-fable-5-2', name: 'Fable 5.2', line: 'fable' },
  { id: 'claude-opus-5-6', name: 'Opus 5.6', line: 'opus' },
  { id: 'claude-sonnet-5-6', name: 'Sonnet 5.6', line: 'sonnet' },
  { id: 'claude-haiku-5-5', name: 'Haiku 5.5', line: 'haiku' },
]

test('offeredModels: the newest model of each line, the most capable line first, out of rows that are well made alone', () => {
  expect(offeredModels(ANTHROPIC_LIST)).toEqual(NEWEST)
  // An id as long as a page is no id: it is what `/model` is run with.
  expect(offeredModels({ data: [listed(`claude-opus-${'9'.repeat(90)}`, 'Claude Opus 9', '2027-01-01', 'opus')] })).toEqual([])
  // The order asked in does not matter, and a line the answer does not name is read off the id.
  expect(offeredModels({ data: [listed('claude-opus-5-5', 'Claude Opus 5.5', '2026-09-21'), listed('claude-opus-5-6', 'Claude Opus 5.6', '2026-12-21')] }))
    .toEqual([{ id: 'claude-opus-5-6', name: 'Opus 5.6', line: 'opus' }])
  // A line the mod does not know yet has its row, after the known ones.
  expect(offeredModels({ data: [listed('claude-saga-1', 'Claude Saga 1', '2027-03-01', 'saga'), ...ANTHROPIC_LIST.data] }))
    .toEqual([...NEWEST, { id: 'claude-saga-1', name: 'Saga 1', line: 'saga' }])
  // What is handed to /model and drawn in the menu is never taken as it comes: an id or a name that is not one is left out.
  expect(offeredModels({ data: [listed('claude-opus-9; calc', 'Claude Opus 9', '2027-01-01', 'opus'), listed('claude-opus-9', 'Opus\u001b[2J 9', '2027-01-01', 'opus'), listed('gpt-9', 'GPT 9', '2027-01-01', 'opus'), { id: 'claude-opus-9' }, null, 'x'] })).toEqual([])
  expect(offeredModels('nothing')).toEqual([])
  expect(offeredModels({ data: 'nothing' })).toEqual([])
  expect(offeredModels(undefined)).toEqual([])
})

test('newModelNames are the names not offered before, and newModelsNote tells them, three at most', () => {
  const known = ['Opus 5.5', 'Haiku 5.5']
  expect(newModelNames(known, [{ id: 'claude-opus-5-5', name: 'Opus 5.5', line: 'opus' }])).toEqual([])
  // One model listed under a dated id is the model it was: its name is known.
  expect(newModelNames(known, [{ id: 'claude-haiku-5-5-20261007', name: 'Haiku 5.5', line: 'haiku' }])).toEqual([])
  expect(newModelNames(known, NEWEST)).toEqual(['Fable 5.2', 'Opus 5.6', 'Sonnet 5.6'])
  expect(newModelsNote([])).toBe('')
  expect(newModelsNote(['Opus 5.6'])).toBe('speedy-code: hay un modelo nuevo: Opus 5.6. Está en el menú del modelo.')
  expect(newModelsNote(['Fable 5.2', 'Opus 5.6', 'Sonnet 5.6'])).toBe('speedy-code: hay modelos nuevos: Fable 5.2 · Opus 5.6 · Sonnet 5.6. Están en el menú del modelo.')
  expect(newModelsNote(['Fable 5.2', 'Opus 5.6', 'Sonnet 5.6', 'Haiku 6', 'Saga 1'])).toBe('speedy-code: hay modelos nuevos: Fable 5.2 · Opus 5.6 · Sonnet 5.6 (+2 más). Están en el menú del modelo.')
})

test('the model menu follows Anthropic’s list: asked with the session’s sign-in, a model not offered before is told once and the menu has it', { timeoutMs: 30000 }, async ($, on) => {
  TOASTS.length = 0
  PLACED.length = 0
  const asked: Array<{ url: string; auth?: string; version?: string }> = []
  on('session.model', () => ({ value: 'claude-opus-5-5' }))
  on('session.authorize', () => ({ value: { handle: 'held-1', kind: 'bearer' } }))
  on('http.fetch', (_, e) => {
    asked.push({ url: e.url, auth: e.init?.auth, version: e.init?.headers?.['anthropic-version'] })
    return { value: { status: 200, ok: true, headers: {}, text: JSON.stringify(ANTHROPIC_LIST) } }
  })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(200)
  // Anthropic alone is asked, with the handle the engine gave: the mod holds no credential.
  expect(asked).toEqual([{ url: 'https://api.anthropic.com/v1/models?limit=100', auth: 'held-1', version: '2023-06-01' }])
  const told = 'speedy-code: hay modelos nuevos: Opus 5.6 · Sonnet 5.6. Están en el menú del modelo.'
  expect(TOASTS.filter(text => text.includes('modelo'))).toEqual([told])
  // On the line by the prompt, for long enough to be read: it is told once.
  expect(PLACED.filter(one => one.text.includes('modelo'))).toEqual([{ text: 'speedy-code: hay modelos nuevos: Opus 5.6 · Sonnet 5.6. Están en el menú del modelo.', place: 'bar', key: 'models', timeoutMs: 20000 }])
  expect(w.kept.models).toEqual(NEWEST)
  expect(w.kept.modelsTold).toEqual(['Fable 5.2', 'Opus 5.5', 'Sonnet 5.5', 'Haiku 5.5', 'Opus 5.6', 'Sonnet 5.6'])
  // The model in use is an older one now: the footer still names it, and the menu offers the newest of each line.
  expect((await ui.find({ type: 'Text', in: 'speedy:model' }))?.text).toBe(' Opus 5.5 ▾ ')
  await ui.post({ isClicked: true }, { in: 'speedy:model' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /Modelo de Claude/ }))?.text).toBe(' Modelo de Claude (Opus 5.5) ')
  expect((await band.findAll({ type: 'Text', text: /^ [●○] \S+ [\d.]+ +$/ })).map(text => text.text.trim())).toEqual(['○ Fable 5.2', '○ Opus 5.6', '○ Sonnet 5.6', '○ Haiku 5.5'])
  await band.unmount()
  // The next start finds the list kept: asked again, and nothing is told again.
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await w.clock.advance(200)
  expect(asked.length).toBe(2)
  expect(TOASTS.filter(text => text.includes('modelo'))).toEqual([told])
  await ui.unmount()
})

test('the list kept from an earlier session is the menu’s at once, and with no answer nothing is told nor lost', { timeoutMs: 30000 }, async ($, on) => {
  TOASTS.length = 0
  let isAsked = false
  on('session.model', () => ({ value: 'claude-opus-5-6' }))
  on('session.authorize', () => ({ value: { handle: 'held-1', kind: 'bearer' } }))
  on('http.fetch', () => { isAsked = true; return { value: { status: 529, ok: false, headers: {}, text: 'overloaded' } } })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, models: NEWEST })
  await w.clock.advance(200)
  expect(isAsked).toBe(true)
  expect(TOASTS.filter(text => text.includes('modelo'))).toEqual([])
  expect(w.kept.models).toEqual(NEWEST)
  expect((await ui.find({ type: 'Text', in: 'speedy:model' }))?.text).toBe(' Opus 5.6 ▾ ')
  await ui.unmount()
})

test('a list that lacks a model for a while, or names it under a dated id, tells nothing when the model is back', { timeoutMs: 30000 }, async ($, on) => {
  TOASTS.length = 0
  const answers = [
    // The account sees no Opus now: the line leaves the menu.
    { data: ANTHROPIC_LIST.data.filter(one => one.line !== 'opus') },
    // Opus is back, and the newest Haiku comes under its dated id.
    { data: [...ANTHROPIC_LIST.data.filter(one => one.line !== 'haiku'), listed('claude-haiku-5-5-20261007', 'Claude Haiku 5.5', '2026-10-07', 'haiku')] },
  ]
  on('session.model', () => ({ value: 'claude-haiku-5-5' }))
  on('session.authorize', () => ({ value: { handle: 'held-1', kind: 'bearer' } }))
  on('http.fetch', () => ({ value: { status: 200, ok: true, headers: {}, text: JSON.stringify(answers.shift() ?? ANTHROPIC_LIST) } }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, models: NEWEST, modelsTold: ['Opus 5.6', 'Sonnet 5.6'] })
  await w.clock.advance(200)
  expect((w.kept.models as Array<{ line: string }>).map(one => one.line)).toEqual(['fable', 'sonnet', 'haiku'])
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await w.clock.advance(200)
  expect((w.kept.models as Array<{ id: string }>).map(one => one.id)).toEqual(['claude-fable-5-2', 'claude-opus-5-6', 'claude-sonnet-5-6', 'claude-haiku-5-5-20261007'])
  expect(TOASTS.filter(text => text.includes('modelo'))).toEqual([])
  // The session runs the plain id and the menu has the dated one: it is still the menu's model in use.
  await ui.post({ isClicked: true }, { in: 'speedy:model' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', in: 'speedy:chosen:model:claude-haiku-5-5-20261007' }))?.text?.trim()).toBe('● Haiku 5.5')
  await band.unmount()
  await ui.unmount()
})

test('a store with a list and no names told yet keeps them at once, so a model that leaves that list is not new when it is back', { timeoutMs: 30000 }, async ($, on) => {
  TOASTS.length = 0
  const answers = [{ data: ANTHROPIC_LIST.data.filter(one => one.line !== 'opus') }, ANTHROPIC_LIST]
  on('session.model', () => ({ value: 'claude-haiku-5-5' }))
  on('session.authorize', () => ({ value: { handle: 'held-1', kind: 'bearer' } }))
  on('http.fetch', () => ({ value: { status: 200, ok: true, headers: {}, text: JSON.stringify(answers.shift() ?? ANTHROPIC_LIST) } }))
  // The store of the version before: the list is kept, the names told are not.
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, models: NEWEST })
  await w.clock.advance(200)
  expect(w.kept.modelsTold).toEqual(['Fable 5.2', 'Opus 5.5', 'Sonnet 5.5', 'Haiku 5.5', 'Opus 5.6', 'Sonnet 5.6'])
  expect((w.kept.models as Array<{ line: string }>).map(one => one.line)).toEqual(['fable', 'sonnet', 'haiku'])
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await w.clock.advance(200)
  expect((w.kept.models as Array<{ name: string }>).map(one => one.name)).toEqual(['Fable 5.2', 'Opus 5.6', 'Sonnet 5.6', 'Haiku 5.5'])
  expect(TOASTS.filter(text => text.includes('modelo'))).toEqual([])
  await ui.unmount()
})

test('a model another window told while this one was asking is not told again here', { timeoutMs: 30000 }, async ($, on) => {
  TOASTS.length = 0
  on('session.model', () => ({ value: 'claude-opus-5-5' }))
  on('session.authorize', () => ({ value: { handle: 'held-1', kind: 'bearer' } }))
  // Anthropic's answer waits until the other window has had its own.
  let answer = () => {}
  const isAnswered = new Promise<void>(resolve => { answer = resolve })
  on('http.fetch', async () => {
    await isAnswered
    return { value: { status: 200, ok: true, headers: {}, text: JSON.stringify(ANTHROPIC_LIST) } }
  })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  expect(w.kept.models).toBeUndefined()
  // The other window got its answer first: it kept the names and told them.
  w.kept.modelsTold = ['Fable 5.2', 'Opus 5.5', 'Sonnet 5.5', 'Haiku 5.5', 'Opus 5.6', 'Sonnet 5.6']
  answer()
  await w.clock.advance(200)
  // The menu follows the list all the same.
  expect((w.kept.models as Array<{ name: string }>).map(one => one.name)).toEqual(['Fable 5.2', 'Opus 5.6', 'Sonnet 5.6', 'Haiku 5.5'])
  expect(TOASTS.filter(text => text.includes('modelo'))).toEqual([])
  await ui.unmount()
})

test('a request the engine refuses, as with nonessential traffic off, tells nothing; a start with no answer asks once more a minute later', { timeoutMs: 60000 }, async ($, on) => {
  TOASTS.length = 0
  let asked = 0
  let isRefused = true
  on('session.model', () => ({ value: 'claude-opus-5-5' }))
  on('session.authorize', () => ({ value: { handle: 'held-1', kind: 'bearer' } }))
  on('http.fetch', () => { asked += 1; return isRefused ? { deny: 'nonessential traffic is off' } : { value: { status: 200, ok: true, headers: {}, text: JSON.stringify(ANTHROPIC_LIST) } } })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(200)
  expect(asked).toBe(1)
  expect(TOASTS.filter(text => text.includes('modelo'))).toEqual([])
  expect(w.kept.models).toBeUndefined()
  expect((await ui.find({ type: 'Text', in: 'speedy:model' }))?.text).toBe(' Opus 5.5 ▾ ')
  // A minute later it is asked again, once, and this time it answers.
  isRefused = false
  await w.clock.advance(60000)
  expect(asked).toBe(2)
  expect(TOASTS.filter(text => text.includes('modelo'))).toEqual(['speedy-code: hay modelos nuevos: Opus 5.6 · Sonnet 5.6. Están en el menú del modelo.'])
  await ui.unmount()
})

test('with no sign-in of Anthropic’s to ask with, the list is not asked for and the menu is the one the mod has', { timeoutMs: 30000 }, async ($, on) => {
  let isAsked = false
  on('session.model', () => ({ value: 'opus' }))
  on('session.authorize', () => ({ value: null }))
  on('http.fetch', () => { isAsked = true; return { value: { status: 200, ok: true, headers: {}, text: JSON.stringify(ANTHROPIC_LIST) } } })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, models: [{ id: 'claude-opus-9; calc', name: 'Opus 9', line: 'opus' }] })
  await w.clock.advance(200)
  expect(isAsked).toBe(false)
  // What the store holds is read as carefully as an answer: a row that is not well made is not the menu's.
  expect((await ui.find({ type: 'Text', in: 'speedy:model' }))?.text).toBe(' Opus 5.5 ▾ ')
  await ui.unmount()
})

test('the model menu picks a model and an effort, and Aplicar runs /model then /effort', { timeoutMs: 30000 }, async ($, on) => {
  const commands: Array<[string, string]> = []
  on('session.model', () => ({ value: 'claude-opus-5-5' }))
  on('command.run', (_, e) => { commands.push([e.command, e.args]); return { text: '' } })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  expect((await ui.find({ type: 'Text', in: 'speedy:model' }))?.text).toBe(' Opus 5.5 ▾ ')
  await ui.post({ isClicked: true }, { in: 'speedy:model' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /Modelo de Claude/ }))?.text).toBe(' Modelo de Claude (Opus 5.5) ')
  const names = (await band.findAll({ type: 'Text', text: /^ [●○] \S+ [\d.]+ +$/ })).map(text => text.text.trim())
  expect(names).toEqual(['○ Fable 5.2', '○ Sonnet 5.5', '○ Haiku 5.5'])
  // The model in use keeps its fill under the pointer: a Client.
  expect((await band.find({ type: 'Text', in: 'speedy:chosen:model:claude-opus-5-5' }))?.text?.trim()).toBe('● Opus 5.5')
  // A click only picks: nothing runs until Aplicar.
  await band.press({ key: 'model:claude-sonnet-5-5' })
  await band.press({ key: 'effort:high' })
  expect(commands).toEqual([])
  await band.press({ key: 'models:apply' })
  expect(commands).toEqual([['model', 'claude-sonnet-5-5'], ['effort', 'high']])
  await band.unmount()
  // Applied, the menu closes.
  const after = await $.ui.mount(BAND)
  expect(await after.find({ type: 'Text', text: /Modelo de Claude/ })).toBeUndefined()
  await after.unmount()
  await ui.unmount()
})

test('a chosen option takes the cells of its label, no more: what follows stays in its column', { timeoutMs: 30000 }, async ($, on) => {
  on('session.model', () => ({ value: 'claude-opus-5-5' }))
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:model' })
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'effort:high' })
  await band.unmount()
  const menu = await $.ui.mount(BAND)
  for (const key of ['speedy:chosen:model:claude-opus-5-5', 'speedy:chosen:effort:high']) {
    const chosen = await menu.find({ key })
    const label = String((chosen?.props.props as { label?: string } | undefined)?.label ?? '')
    expect(label.length).toBeGreaterThan(0)
    expect(chosen?.props.width).toBe(cells(label))
  }
  await menu.unmount()
  await ui.unmount()
})

test('Aplicar with nothing picked runs no command', { timeoutMs: 30000 }, async ($, on) => {
  const commands: string[] = []
  on('session.model', () => ({ value: 'claude-opus-5-5' }))
  on('command.run', (_, e) => { commands.push(e.command); return { text: '' } })
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:model' })
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'models:apply' })
  expect(commands).toEqual([])
  await band.unmount()
  await ui.unmount()
})

test('Italian has a tab of its own', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:voice' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /Italiano/ }))?.text?.trim()).toBe('Italiano')
  await band.unmount()
  await ui.unmount()
})

test('the language tabs come in the order asked for', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:voice' })
  const band = await $.ui.mount(BAND)
  const codes = ['es', 'en', 'fr', 'it', 'pt', 'ru', 'zh', 'ar', 'hi', 'bn', 'ur']
  const drawn = (await band.findAll({ type: 'Box' }))
    .map(box => String(box.key ?? ''))
    .filter(key => key.startsWith('cell:'))
    .map(key => key.slice('cell:'.length))
  expect(drawn).toEqual(codes)
  await band.unmount()
  await ui.unmount()
})

test('the voices take as many columns as the width holds, up to four', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(200)
  await ui.post({ isClicked: true }, { in: 'speedy:voice' })
  const columnsAt = async (bodyColumns: number) => {
    const band = await $.ui.mount({ ...BAND, props: { ...BAND.props, bodyColumns } })
    const keys = (await band.findAll({ type: 'Box' })).map(box => String(box.key ?? '')).filter(key => key.startsWith('column:'))
    await band.unmount()
    return keys.length
  }
  expect(await columnsAt(200)).toBe(4)
  expect(await columnsAt(130)).toBe(4)
  expect(await columnsAt(100)).toBe(3)
  expect(await columnsAt(70)).toBe(2)
  await ui.unmount()
})

test('the send button presses Enter, and with an empty prompt presses nothing', { timeoutMs: 30000 }, async ($, on) => {
  let draft = ''
  on('prompt.read', () => ({ value: { text: draft, cursor: draft.length } }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:send' })
  expect(w.pressed).toEqual([])
  draft = 'Revisá el endpoint'
  await ui.post({ isClicked: true }, { in: 'speedy:send' })
  expect(w.pressed.length).toBe(1)
  expect(w.pressed[0]).toContain("SendWait('{ENTER}')")
  await ui.unmount()
})

test('historyName: the text start, safe in a file name, then when it was written', () => {
  const when = new Date(2026, 10, 4, 15, 30, 7) // 4 Nov 2026, 15:30:07, local time
  expect(historyName('Esta es una prueba del historial.', when)).toBe('Esta-es-una-prueba-del-historial.-26-11-04_15-30-07.mp3')
  // Characters a file name cannot take are dropped, whitespace runs become one dash.
  expect(historyName('¿Qué hora es?  Dime: "ya"/ahora', when)).toBe('¿Qué-hora-es-Dime-ya-ahora-26-11-04_15-30-07.mp3')
  // Long text is cut to 40 characters, never inside a character (an emoji counts as one).
  const long = `${'palabra '.repeat(10)}🎧 fin`
  const cut = historyName(long, when).replace(/-26-11-04_15-30-07\.mp3$/, '')
  expect(Array.from(cut.replace(/-/g, ' ')).length).toBeLessThanOrEqual(40)
  expect(historyName(long, when).endsWith('-26-11-04_15-30-07.mp3')).toBe(true)
  // Nothing left to name it by: the word audio.
  expect(historyName('  \n\t ', when)).toBe('audio-26-11-04_15-30-07.mp3')
  expect(historyName('<>|?*', when)).toBe('audio-26-11-04_15-30-07.mp3')
})

test('imageRuns: a blue bold run over each [Image #N], in UTF-16 offsets', () => {
  const draft = 'mirá 🎧 [Image #3] y [Image #12]'
  const runs = imageRuns(draft)
  expect(runs.map(run => draft.slice(run.start, run.end))).toEqual(['[Image #3]', '[Image #12]'])
  expect(runs.every(run => run.color === '#74c0fc' && run.bold)).toBe(true)
  expect(imageRuns('sin imágenes')).toEqual([])
})

test('keptImage reads a copy name back, and stampOf writes its stamp', () => {
  expect(keptImage('26-11-04_19-20-07_da0b211f-13.png')).toEqual({ stamp: '26-11-04_19-20-07', session: 'da0b211f', id: 13 })
  expect(keptImage('13.png')).toBeUndefined()
  expect(stampOf(new Date(2026, 10, 4, 9, 5, 7))).toBe('26-11-04_09-05-07')
})

/** The history with a GIF at its top, as clipboard.py keeps one: its file as it was copied. */
const HISTORY_GIF = JSON.stringify({ next: 10, texts: [], images: [
  { id: 9, file: 'images/9.gif', at: '2026-12-24 08:10', width: 8, height: 4, hash: 'g', thumb: { width: 2, height: 2, pixels: ['ff0000', 'ff0000', 'ff0000', 'ff0000'] } },
  { id: 5, file: 'images/5.png', at: '2026-12-04 08:00', width: 10, height: 10, hash: 'b', thumb: { width: 2, height: 2, pixels: ['000000', '000000', '000000', '000000'] } }
] })

test('🖼️ with a GIF file copied pastes it from the history, and its chip opens the GIF, not the still Claude Code keeps', { timeoutMs: 30000 }, async ($, on) => {
  COPIES.history = HISTORY_GIF
  COPIES.gif = 'kept 9'
  IMAGE_VIEW.envs = []
  // Claude Code numbers what is pasted, and keeps its own copy as a PNG.
  let pasted: string[] = []
  on('prompt.read', () => { const text = pasted.map((_, index) => `[Image #${index + 1}]`).join(' '); return { value: { text, cursor: text.length } } })
  on('session.id', () => ({ value: 'sesion-1' }))
  on('fs.list', (_, e) => {
    const path = asWritten(e.path)
    if (path === 'C:/Users/test/claude') return { value: [{ name: 'proyecto', kind: 'dir', size: 0, mtimeMs: 0, isLink: false }] }
    if (path === 'C:/Users/test/claude/proyecto/sesion-1/images') return { value: pasted.map((_, index) => ({ name: `${index + 1}.png`, kind: 'file' as const, size: 1, mtimeMs: 0, isLink: false })) }
    return { value: [] }
  })
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, 'image')
    pasted = w.pressed
    await ui.post({ isClicked: true }, { in: 'speedy:image' })
    await w.clock.settle()
    expect(w.ran.find(argv => argv.includes('keep-gif'))?.slice(-2)).toEqual(['keep-gif', 'C:\\Users\\test\\speedy-code\\clipboard'])
    // The history's GIF alone: the clipboard is not pasted besides.
    expect(w.pressed).toEqual(['image C:\\Users\\test\\speedy-code\\clipboard\\images\\9.gif'])
    await w.clock.advance(600)
    const band = await $.ui.mount(BAND)
    await band.post({ isClicked: true }, { in: 'speedy:draft-image:1' })
    await w.clock.settle()
    expect(IMAGE_VIEW.envs.map(env => env.SPEEDY_IMAGE)).toEqual(['C:\\Users\\test\\speedy-code\\clipboard\\images\\9.gif'])
    // With none copied, 🖼️ pastes the clipboard's image as ever, and its chip opens Claude Code's file.
    COPIES.gif = 'none'
    await ui.post({ isClicked: true }, { in: 'speedy:image' })
    await w.clock.settle()
    expect(w.pressed.length).toBe(2)
    expect(w.pressed[1]).toContain('ContainsImage()')
    await w.clock.advance(600)
    await band.post({ isClicked: true }, { in: 'speedy:draft-image:2' })
    await w.clock.settle()
    expect(IMAGE_VIEW.envs.at(-1)?.SPEEDY_IMAGE).toBe('C:\\Users\\test\\claude\\proyecto\\sesion-1\\images\\2.png')
    // The GIF gone from the history: the chip opens the still.
    COPIES.history = HISTORY
    await band.post({ isClicked: true }, { in: 'speedy:draft-image:1' })
    await w.clock.settle()
    expect(IMAGE_VIEW.envs.at(-1)?.SPEEDY_IMAGE).toBe('C:\\Users\\test\\claude\\proyecto\\sesion-1\\images\\1.png')
    await band.unmount()
    await ui.unmount()
  } finally {
    COPIES.history = ''
    COPIES.gif = 'none'
  }
})

test('on a Mac 🖼️ with a GIF file copied asks clipboard.js for it, and pastes it from the history', { timeoutMs: 30000 }, async ($, on) => {
  COPIES.history = HISTORY_GIF
  COPIES.gif = 'kept 9'
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, 'image', { on: false }, undefined, 'mac')
    await ui.post({ isClicked: true }, { in: 'speedy:image' })
    await w.clock.settle()
    const asked = w.ran.find(argv => argv.includes('keep-gif'))
    expect(asked?.slice(0, 3)).toEqual(['osascript', '-l', 'JavaScript'])
    expect(asked?.slice(-2)).toEqual(['keep-gif', '/Users/test/Library/Application Support/speedy-code/clipboard'])
    expect(w.pressed.map(one => one.replace(/ by .*/, ''))).toEqual(['mac image /Users/test/Library/Application Support/speedy-code/clipboard/images/9.gif'])
    await ui.unmount()
  } finally {
    COPIES.history = ''
    COPIES.gif = 'none'
  }
})

test('a draft naming [Image #3] is painted, and its chip above the prompt shows', { timeoutMs: 30000 }, async ($, on) => {
  const painted: Array<{ text?: string, decorations: Array<{ start: number, end: number }> }> = []
  const draft = 'mirá esto [Image #3]'
  on('prompt.read', () => ({ value: { text: draft, cursor: draft.length } }))
  on('prompt.paint', (_, e) => { painted.push({ text: e.text, decorations: e.decorations }); return { value: { isPainted: true, text: e.text ?? '', cursor: 0 } } })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(600)
  expect(painted[0]?.text).toBe(draft)
  expect(painted[0]?.decorations.map(run => draft.slice(run.start, run.end))).toEqual(['[Image #3]'])
  const band = await $.ui.mount(BAND)
  expect(await band.find({ type: 'Text', in: 'speedy:draft-image:3' })).toBeDefined()
  await band.unmount()
  // The same draft looked at again is not painted again.
  await w.clock.advance(600)
  expect(painted.length).toBe(1)
  await ui.unmount()
})

test('a chip pressed opens its image in a popup with Info, and Info shows that image\'s name, date, kind, size and path', { timeoutMs: 30000 }, async ($, on) => {
  const draft = 'mirá esto [Image #3]'
  on('prompt.read', () => ({ value: { text: draft, cursor: draft.length } }))
  on('session.id', () => ({ value: 'sesion-1' }))
  // Claude Code keeps the session's pasted images in TEMP/claude/<folder>/<session>/images.
  // As written: on macOS the engine resolves a Windows path against the folder it runs in.
  on('fs.list', (_, e) => {
    const path = asWritten(e.path)
    if (path === 'C:/Users/test/claude') return { value: [{ name: 'proyecto', kind: 'dir', size: 0, mtimeMs: 0, isLink: false }] }
    if (path === 'C:/Users/test/claude/proyecto/sesion-1/images') return { value: [{ name: '3.png', kind: 'file', size: 1, mtimeMs: 0, isLink: false }] }
    return { value: [] }
  })
  IMAGE_VIEW.envs = []
  IMAGE_VIEW.says = `info ${btoa('C:\\Users\\test\\claude\\proyecto\\sesion-1\\images\\3.png')}\r\n`
  const said = FILE_INFO.says
  FILE_INFO.says = JSON.stringify({ rows: [['Nombre', '3.png'], ['Fecha de modificación', '08/12/2026 10:15'], ['Tipo', 'Imagen PNG'], ['Tamaño', '684 bytes'], ['Path', 'C:\\Users\\test\\claude\\proyecto\\sesion-1\\images\\3.png']] })
  DIALOG.asked = []
  DIALOG.answer = 'copy'
  const fills: string[] = []
  on('prompt.fill', (_, e) => { fills.push(e.text); return { isFilled: true } })
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await w.clock.advance(600)
    const band = await $.ui.mount(BAND)
    await band.post({ isClicked: true }, { in: 'speedy:draft-image:3' })
    await w.clock.settle()
    expect(IMAGE_VIEW.envs.length).toBe(1)
    expect(IMAGE_VIEW.envs[0]?.SPEEDY_IMAGE).toBe('C:\\Users\\test\\claude\\proyecto\\sesion-1\\images\\3.png')
    expect(IMAGE_VIEW.envs[0]?.SPEEDY_HAS_INFO).toBe('1')
    expect(FILE_INFO.asked.at(-1)).toBe('C:\\Users\\test\\claude\\proyecto\\sesion-1\\images\\3.png')
    expect(FILE_INFO.briefs.at(-1)).toBe('1')
    expect(DIALOG.asked).toEqual(['info'])
    expect(DIALOG.infos.at(-1)).toBe('Nombre\t3.png\nFecha de modificación\t08/12/2026 10:15\nTipo\tImagen PNG\nTamaño\t684 bytes\nPath\tC:\\Users\\test\\claude\\proyecto\\sesion-1\\images\\3.png')
    expect(fills.at(-1)).toBe('\nNombre: 3.png\nFecha de modificación: 08/12/2026 10:15\nTipo: Imagen PNG\nTamaño: 684 bytes\nPath: C:\\Users\\test\\claude\\proyecto\\sesion-1\\images\\3.png\n')
    await band.unmount()
    await ui.unmount()
  } finally {
    IMAGE_VIEW.says = ''
    FILE_INFO.says = said
    DIALOG.answer = 'cancel'
  }
})

test('🗜️ is always in the footer, whatever the context used', { timeoutMs: 30000 }, async ($, on) => {
  on('session.usage', () => ({ value: { startedAt: Date.now(), context: { tokens: 10000, window: 1000000, percent: 1 }, rateLimits: [], cost: { usd: 0 } } }))
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  expect(await ui.find({ type: 'Text', in: 'speedy:compact' })).toBeDefined()
  await ui.unmount()
})

test('draftImages keeps the order the draft names them in, not the numbers\' order', () => {
  expect([...draftImages('[Image #27] [Image #20] y otra vez [Image #27]')]).toEqual([27, 20])
})

test('draftImages: the images the draft still names', () => {
  expect([...draftImages('mirá [Image #3] y [Image #12], otra vez [Image #3]')].sort((a, b) => a - b)).toEqual([3, 12])
  expect(draftImages('sin imágenes, ni [Image #] ni [image #4]').size).toBe(0)
})

test('historySplit: the description and the stamp, apart, so the menu lines the stamps up', () => {
  expect(historySplit('Hola-que-tal-26-11-04_15-30-07.mp3')).toEqual({ description: 'Hola-que-tal', stamp: '26-11-04_15-30-07' })
  expect(historySplit('Hola-que-tal-26-11-04_15-30-07-2.mp3')).toEqual({ description: 'Hola-que-tal', stamp: '26-11-04_15-30-07' })
  expect(historySplit('sin-fecha.mp3')).toEqual({ description: 'sin-fecha.mp3', stamp: '' })
})

test('socialLink builds the profile link of each network, and refuses a name no network takes', () => {
  expect(socialLink('github', 'octocat')).toBe('https://github.com/octocat')
  expect(socialLink('youtube', '@octocat')).toBe('https://www.youtube.com/@octocat')
  expect(socialLink('linkedin', ' ada-lovelace ')).toBe('https://www.linkedin.com/in/ada-lovelace')
  expect(socialLink('x', "a'; rm -rf")).toBe('')
  expect(socialLink('x', '')).toBe('')
  expect(socialLink('myspace', 'octo')).toBe('')
  expect(socialLink('threads', 'octocat')).toBe('https://www.threads.com/@octocat')
  expect(socialLink('reddit', 'octocat')).toBe('https://www.reddit.com/user/octocat')
  expect(socialLink('gmail', 'ada.lovelace')).toBe('https://mail.google.com/mail/u/?authuser=ada.lovelace@gmail.com')
  expect(socialLink('gmail', 'ada.lovelace@gmail.com')).toBe('https://mail.google.com/mail/u/?authuser=ada.lovelace@gmail.com')
  expect(socialLink('discord', '123456789012345678')).toBe('https://discord.com/users/123456789012345678')
})

test('the networks get one footer control, whose menu lists the accounts with a user name; a click opens the profile', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, socials: { github: 'octocat', x: '' } })
  expect((await ui.find({ type: 'Text', in: 'speedy:socials' }))?.text).toBe(' Redes ▾ ')
  await ui.post({ isClicked: true }, { in: 'speedy:socials' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /Redes Sociales/ }))?.text).toBe(' Redes Sociales ')
  expect((await band.find({ type: 'Text', text: /octocat/ }))?.text).toBe(' GH  GitHub     octocat')
  expect(await band.find({ key: 'social-open:x' })).toBeUndefined()
  await band.press({ key: 'social-open:github' })
  expect(w.opened).toEqual(["Start-Process 'https://github.com/octocat'"])
  await band.unmount()
  await ui.unmount()
})

test('with no network named, the footer has no control for them', { timeoutMs: 30000 }, async ($, on) => {
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, socials: { github: '', x: '' } })
  expect(await ui.find({ key: 'speedy:socials' })).toBeUndefined()
  await ui.unmount()
})

test('the gear opens the settings, where a user name typed is kept', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /Configuración/ }))?.text).toBe(' Configuración ')
  expect((await band.find({ type: 'Text', in: 'speedy:chosen:settings:socials' }))?.text).toBe(' ▸ Redes Sociales ')
  // A click on the user name makes it a field, keyed by the opening: this is the first.
  await band.press({ key: 'edit:github' })
  await band.unmount()
  const editing = await $.ui.mount(BAND)
  await editing.input({ key: 'social:github:1', text: 'octocat' })
  const band2 = editing
  // Nothing saved before: the author's defaults, with the name typed over GitHub's.
  expect(w.kept.socials).toEqual({ ...DEFAULT_SOCIALS, github: 'octocat' })
  await band2.unmount()
  await ui.unmount()
})

test('the settings show a table of four columns, each field holding the user name saved', { timeoutMs: 30000 }, async ($, on) => {
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, socials: { github: 'octo', youtube: '@octocat' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  const band = await $.ui.mount(BAND)
  // The column titles: one band, Red · Usuario · Link.
  expect((await band.find({ type: 'Text', text: /^ Red +Usuario +Link/ }))?.text.trim().split(/ +/)).toEqual(['Red', 'Usuario', 'Link'])
  // At rest, each user name is text, whole; a network with none says so.
  expect((await band.find({ type: 'Text', text: /^octo$/ }))?.text).toBe('octo')
  expect((await band.find({ type: 'Text', text: /^@octocat$/ }))?.text).toBe('@octocat')
  expect((await band.findAll({ type: 'Text', text: /^usuario ✎$/ })).length).toBe(10)
  expect(await band.find({ key: 'social:github:1' })).toBeUndefined()
  expect((await band.find({ type: 'Text', text: /github\.com/ }))?.text).toBe('https://github.com/octo')
  await band.unmount()
  await ui.unmount()
})

test('accountsOf lists the first account, then each one added, in order', () => {
  expect(accountsOf({ github: 'a', 'github#3': 'c', 'github#2': 'b', x: 'z' }, 'github')).toEqual(['github', 'github#2', 'github#3'])
  expect(accountsOf({}, 'x')).toEqual(['x'])
})

test('every account with a user name has its own row in the networks menu, numbered past the first', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, socials: { github: 'octo', 'github#2': 'trabajo' } })
  await ui.post({ isClicked: true }, { in: 'speedy:socials' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /octo$/ }))?.text).toBe(' GH  GitHub     octo')
  expect((await band.find({ type: 'Text', text: /trabajo/ }))?.text).toBe(' GH2 GitHub     trabajo')
  await band.press({ key: 'social-open:github#2' })
  expect(w.opened).toEqual(["Start-Process 'https://github.com/trabajo'"])
  await band.unmount()
  await ui.unmount()
})

test('+ adds an empty account with its field open; left empty, it goes', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, socials: { github: 'octo' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'add:github' })
  await band.unmount()
  expect(w.kept.socials).toEqual({ github: 'octo', 'github#2': '' })
  const open = await $.ui.mount(BAND)
  expect(await open.find({ key: 'social:github#2:1' })).toBeDefined()
  expect((await open.find({ type: 'Text', text: /cuenta 2/ }))?.text).toBe('  cuenta 2')
  await open.input({ key: 'social:github#2:1', text: '', kind: 'submit' })
  await open.unmount()
  expect(w.kept.socials).toEqual({ github: 'octo' })
  await ui.unmount()
})

test('+ on a network with an empty account opens it, closing drops empty accounts, and − removes an added one', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, socials: { github: 'octo', 'github#2': 'trabajo' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'add:github' })
  await band.press({ key: 'add:github' })
  await band.press({ key: 'add:github' })
  await band.unmount()
  // Three presses, one empty account: the next press opens it again.
  expect(w.kept.socials).toEqual({ github: 'octo', 'github#2': 'trabajo', 'github#3': '' })
  // Closed with nothing typed: the empty account goes.
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  expect(w.kept.socials).toEqual({ github: 'octo', 'github#2': 'trabajo' })
  // − removes an added account; the first has none.
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  const again = await $.ui.mount(BAND)
  expect(await again.find({ key: 'remove:github' })).toBeUndefined()
  expect(await again.find({ key: 'remove:github#2' })).toBeDefined()
  await again.press({ key: 'remove:github#2' })
  await again.unmount()
  expect(w.kept.socials).toEqual({ github: 'octo' })
  await ui.unmount()
})

test('the accounts go in pages when they do not fit the band, and the page with the field being edited shows', { timeoutMs: 30000 }, async ($, on) => {
  const socials = Object.fromEntries([['github', 'octo'], ...Array.from({ length: 10 }, (_, index) => [`github#${index + 2}`, `cuenta${index + 2}`])])
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, socials })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  const shown = async () => {
    const band = await $.ui.mount({ ...BAND, props: { ...BAND.props, bodyColumns: 110, maxRows: 12 } })
    const keys = (await band.findAll({ type: 'Box' })).map(box => String(box.key ?? '')).filter(key => key.startsWith('social-row:'))
    const page = (await band.findAll({ type: 'Text', text: /^ \d+\/\d+ $/ }))[0]?.text
    return { band, keys, page }
  }
  const first = await shown()
  // 22 accounts, 7 rows a page: four pages.
  expect(first.keys.length).toBe(7)
  expect(first.page).toBe(' 1/4 ')
  await first.band.press({ key: 'social-page:next' })
  await first.band.unmount()
  const second = await shown()
  expect(second.page).toBe(' 2/4 ')
  expect(second.keys[0]).toBe('social-row:github#8')
  await second.band.press({ key: 'social-page:previous' })
  await second.band.unmount()
  // + on page 1 adds github#12, row 12: its field is on page 2, and page 2 shows.
  const third = await shown()
  expect(third.page).toBe(' 1/4 ')
  await third.band.press({ key: 'add:github' })
  await third.band.unmount()
  const fourth = await shown()
  expect(fourth.page).toBe(' 2/4 ')
  expect(fourth.keys).toContain('social-row:github#12')
  await fourth.band.unmount()
  await ui.unmount()
})

test('the icon that opens a menu closes it when clicked again, for the voices, the microphones and the settings', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(200)
  for (const [icon, title] of [['speedy:voice', /Voz:/], ['speedy:mics', /^ Micrófono $/], ['speedy:settings', /Configuración/]] as const) {
    await ui.post({ isClicked: true }, { in: icon })
    const open = await $.ui.mount(BAND)
    expect(await open.find({ type: 'Text', text: title })).toBeDefined()
    await open.unmount()
    await ui.post({ isClicked: true }, { in: icon })
    const closed = await $.ui.mount(BAND)
    expect(await closed.find({ type: 'Text', text: title })).toBeUndefined()
    await closed.unmount()
  }
  await ui.unmount()
})

test('the networks take two tables side by side where the width holds them, one where not', { timeoutMs: 30000 }, async ($, on) => {
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  const tablesAt = async (bodyColumns: number) => {
    const band = await $.ui.mount({ ...BAND, props: { ...BAND.props, bodyColumns } })
    const keys = (await band.findAll({ type: 'Box' })).map(box => String(box.key ?? '')).filter(key => key.startsWith('social-table:'))
    const rows = (await band.findAll({ type: 'Box' })).filter(box => String(box.key ?? '').startsWith('social-row:')).length
    await band.unmount()
    return { tables: keys.length, rows }
  }
  expect(await tablesAt(180)).toEqual({ tables: 2, rows: 12 })
  expect(await tablesAt(110)).toEqual({ tables: 1, rows: 12 })
  await ui.unmount()
})

test('the setup tab checks what is in place, and its button runs install.ps1 showing each step', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'settings:setup' })
  await band.unmount()
  const setup = await $.ui.mount(BAND)
  expect((await setup.find({ type: 'Text', text: /^Entorno de Python 3.12$/ }))?.text).toBe('Entorno de Python 3.12')
  await setup.press({ key: 'setup:run' })
  await w.clock.advance(200)
  await setup.unmount()
  const after = await $.ui.mount(BAND)
  // Done, it checks again: the environment is in place.
  expect((await after.find({ type: 'Text', text: /^listo$/ }))?.text).toBe('listo')
  expect((await after.find({ type: 'Text', text: /Using Python 3\.12/ }))?.text).toBe('   Using Python 3.12')
  await after.unmount()
  await ui.unmount()
})

test('the setup installs without the dictation when asked so, and removes what it installed only when asked twice', { timeoutMs: 30000 }, async ($, on) => {
  SETUP.ran = []
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'settings:setup' })
  await band.unmount()
  const setup = await $.ui.mount(BAND)
  await setup.press({ key: 'setup:lean' })
  await w.clock.advance(200)
  expect(SETUP.ran).toEqual(['install lean'])
  // A first press of Desinstalar removes nothing: it asks, and says what goes and what stays.
  await setup.press({ key: 'setup:remove' })
  await w.clock.advance(200)
  expect(SETUP.ran).toEqual(['install lean'])
  await setup.unmount()
  const asked = await $.ui.mount(BAND)
  expect((await asked.find({ type: 'Text', text: /Seguro/ }))?.text).toBe('   ¿Seguro? Se borran el entorno de Python, el modelo de dictado y el ffmpeg propio (vuelven con Instalar).')
  // The second press is what removes.
  await asked.press({ key: 'setup:remove' })
  await w.clock.advance(200)
  expect(SETUP.ran).toEqual(['install lean', 'uninstall'])
  await asked.unmount()
  const after = await $.ui.mount(BAND)
  expect((await after.find({ type: 'Text', text: /borrado/ }))?.text).toBe('   venv: borrado')
  await after.unmount()
  await ui.unmount()
})

test('a first start with nothing installed says so and opens the settings on the setup tab', { timeoutMs: 30000 }, async ($, on) => {
  const toasts: string[] = []
  const w = world(on, {}, '', { on: false }, '', { on: false }, { reply: '', sent: [] }, false)
  on('ui.toast', (_, e) => { toasts.push(e.text); return { value: undefined } })
  on('ui.render', ($, e) => { const { Text } = $.ui.resolve(e); return <Text>modes</Text> })
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  expect(toasts).toEqual(['speedy-code: falta instalar las voces y el dictado. Abrí ⚙️ → Instalación.'])
  const ui = await $.ui.mount(FOOTER)
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /Instalar \/ reparar todo/ }))).toBeDefined()
  await band.unmount()
  await ui.unmount()
})

test('a session start copies the status line again only when it is switched on', async ($, on) => {
  const w = world(on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', { on: false }, '', { on: false }, { reply: '', sent: [] }, true, { on: true })
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await w.clock.advance(200)
  expect(w.switched).toEqual(['status', 'on'])
})

test('a session start leaves a status line that is switched off alone', async ($, on) => {
  const w = world(on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await w.clock.advance(200)
  expect(w.switched).toEqual(['status'])
})

test('the setup tab switches the colored status line on, keeping the one before', { timeoutMs: 30000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'settings:bar' })
  await band.unmount()
  const setup = await $.ui.mount(BAND)
  expect((await setup.find({ type: 'Text', text: /Usar barra speedy-code/ }))?.text).toBe(' Usar barra speedy-code ')
  await setup.press({ key: 'bar:statusline' })
  await setup.unmount()
  expect(w.switched).toContain('on')
  const after = await $.ui.mount(BAND)
  expect((await after.find({ type: 'Text', text: /Restaurar mi barra/ }))).toBeDefined()
  await after.unmount()
  await ui.unmount()
})

test('the footer shows the model in use, and follows it when /model changes it in the terminal', { timeoutMs: 30000 }, async ($, on) => {
  let model = 'claude-opus-5-5'
  on('session.model', () => ({ value: model }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(100)
  expect((await ui.find({ type: 'Text', in: 'speedy:model' }))?.text).toContain(' Opus 5.5 ')
  // /model haiku typed in the terminal: the footer asks again, and redraws with the new model.
  model = 'claude-haiku-5-5'
  await w.clock.advance(1600)
  await ui.unmount()
  const redrawn = await $.ui.mount(FOOTER)
  expect((await redrawn.find({ type: 'Text', in: 'speedy:model' }))?.text).toContain(' Haiku 5.5 ')
  await redrawn.unmount()
})

test('the footer shows the effort in force beside the model, follows /effort, and opens the menu', { timeoutMs: 30000 }, async ($, on) => {
  on('turn.step', async function* () { return { turnId: 't1', index: 0, answer: '', toolUses: [], stopReason: 'end_turn' as const, usage: null } })
  on('session.model', () => ({ value: 'claude-opus-5-5' }))
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  expect((await ui.find({ type: 'Text', in: 'speedy:model' }))?.text).toBe(' Opus 5.5 ▾ ')
  await ui.unmount()
  // /effort max typed in the terminal: the next model request carries it.
  for await (const _ of $.turn.step({ turnId: 't1', index: 0, model: 'claude-opus-5-5', effort: 'max', messageCount: 1 })) { /* drained */ }
  const redrawn = await $.ui.mount(FOOTER)
  expect((await redrawn.find({ type: 'Text', in: 'speedy:model' }))?.text).toBe(' Opus 5.5 ')
  expect((await redrawn.find({ type: 'Text', in: 'speedy:effort' }))?.text).toBe('· max ▾ ')
  expect(effortColor('max')).toBe('#ff6b6b')
  expect(effortColor('low')).toBe('#69db7c')
  await redrawn.post({ isClicked: true }, { in: 'speedy:effort' })
  const band = await $.ui.mount(BAND)
  expect(await band.find({ type: 'Text', text: /Modelo de Claude/ })).toBeDefined()
  await band.unmount()
  await redrawn.unmount()
})

test('the effort in force ignores subagents, clears on a request without one, and on a new model', { timeoutMs: 30000 }, async ($, on) => {
  const commands: string[] = []
  on('turn.step', async function* () { return { turnId: 't1', index: 0, answer: '', toolUses: [], stopReason: 'end_turn' as const, usage: null } })
  on('session.model', () => ({ value: 'claude-opus-5-5' }))
  on('command.run', (_, e) => { commands.push(e.command); return { text: '' } })
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.unmount()
  const step = async (extra: { effort?: 'low' | 'max', agentId?: string }) => {
    for await (const _ of $.turn.step({ turnId: 't1', index: 0, model: 'claude-opus-5-5', messageCount: 1, ...extra })) { /* drained */ }
  }
  const shown = async () => {
    const footer = await $.ui.mount(FOOTER)
    const model = (await footer.find({ type: 'Text', in: 'speedy:model' }))?.text
    // find throws when the effort control is not drawn
    const level = await footer.find({ type: 'Text', in: 'speedy:effort' }).then(found => found?.text, () => '')
    await footer.unmount()
    return `${model}|${level}`
  }
  await step({ effort: 'max' })
  // A subagent on low does not change what the session runs at.
  await step({ effort: 'low', agentId: 'a1' })
  expect(await shown()).toBe(' Opus 5.5 |· max ▾ ')
  // A request with no effort (a model without one) clears it: the model alone, with its ▾.
  await step({})
  expect(await shown()).toBe(' Opus 5.5 ▾ |')
  // A new model from the menu starts from its own effort, unknown until its first request.
  await step({ effort: 'max' })
  const footer = await $.ui.mount(FOOTER)
  await footer.post({ isClicked: true }, { in: 'speedy:model' })
  await footer.unmount()
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'model:claude-sonnet-5-5' })
  await band.press({ key: 'models:apply' })
  await band.unmount()
  expect(commands).toEqual(['model'])
  expect(await shown()).toBe(' Opus 5.5 ▾ |')
})

test('cells counts an emoji as two and a variation selector as none', () => {
  expect(cells('◆ Opus 5.5 ▾ ')).toBe(13)
  expect(cells('🗣  Elena · ES ▾')).toBe(16)
  expect(cells(' ⚙️ ')).toBe(4)
})

test('footerFit: all when they fit; short of room the model and the voice go short, then the voice and some tools give way, and the rest go by rank', () => {
  const groups = [
    { name: 'socials', width: 30 }, { name: 'copy', width: 4 }, { name: 'paste', width: 4 }, { name: 'image', width: 4 }, { name: 'polish', width: 4 },
    { name: 'send', width: 3 }, { name: 'clear', width: 4 }, { name: 'model', width: 24, compactWidth: 10 }, { name: 'voice', width: 18, compactWidth: 9 },
    { name: 'narrator', width: 11 }, { name: 'mic', width: 6 }, { name: 'reload', width: 4 }, { name: 'settings', width: 4 }, { name: 'exit', width: 3 }
  ]
  const always = ['clear', 'copy', 'exit', 'image', 'model', 'paste', 'polish', 'send', 'voice']
  const at = (room: number) => { const fit = footerFit(groups, room); return { shown: [...fit.shown].sort(), compact: [...fit.compact].sort() } }
  expect(at(200).shown.length).toBe(14)
  // Whole, the always-drawn groups and the ⋯ take 72: settings (4) fits in 78, reload (4) does not.
  expect(at(78)).toEqual({ shown: [...always, 'settings'].sort(), compact: [] })
  // In 64 the model goes short (58), and settings still fits.
  expect(at(64)).toEqual({ shown: [...always, 'settings'].sort(), compact: ['model'] })
  // In 50 the voice goes short too (49).
  expect(at(50)).toEqual({ shown: always, compact: ['model', 'voice'] })
  // In 44 the voice gives way (40); in 36 the bin too (36): ⋯ and ✕ always stay.
  expect(at(44)).toEqual({ shown: always.filter(name => name !== 'voice'), compact: ['model'] })
  expect(at(36)).toEqual({ shown: always.filter(name => name !== 'voice' && name !== 'clear'), compact: ['model'] })
})

test('a narrow footer keeps the tools, the model, the voice and ✕, and ⋯ opens the rest with the figures', { timeoutMs: 30000 }, async ($, on) => {
  on('session.usage', () => ({ value: { startedAt: Date.now() - 3600000, context: { tokens: 172400, window: 1000000, percent: 17 }, rateLimits: [{ kind: 'five_hour', percentUsed: 7 }, { kind: 'seven_day', percentUsed: 86 }], cost: { usd: 85.88 } } }))
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, socials: { github: 'octo' } })
  const has = async (view: { find: typeof ui.find }, key: string) => view.find({ type: 'Text', in: key }).then(found => found !== undefined, () => false)
  // Wide: everything, and no ⋯.
  expect(await has(ui, 'speedy:socials')).toBe(true)
  expect(await has(ui, 'speedy:more')).toBe(false)
  await ui.unmount()
  const narrow = await $.ui.mount({ ...FOOTER, viewport: { columns: 74, rows: 30 } })
  for (const key of ['speedy:copy', 'speedy:send', 'speedy:model', 'speedy:voice', 'speedy:shot', 'speedy:clear', 'speedy:exit', 'speedy:more']) expect(await has(narrow, key)).toBe(true)
  for (const key of ['speedy:socials', 'speedy:reload', 'speedy:mic']) expect(await has(narrow, key)).toBe(false)
  await narrow.post({ isClicked: true }, { in: 'speedy:more' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: / Más / }))?.text).toBe(' Más ')
  // The hidden controls, the same Clients; and the figures, whole.
  for (const key of ['speedy:socials', 'speedy:reload', 'speedy:mic']) expect(await has(band, key)).toBe(true)
  expect((await band.find({ type: 'Text', text: /172\.4k/ }))?.text).toBe('▰▱▱▱  17%   172.4k / 1M ')
  expect((await band.find({ type: 'Text', text: /^1h 0m$/ }))?.text).toBe('1h 0m')
  expect((await band.find({ type: 'Text', text: /^\$85\.88$/ }))?.text).toBe('$85.88')
  expect((await band.find({ type: 'Text', text: /86%/ }))?.text).toBe('▰▰▰▱  86%')
  // /compact beside the context.
  expect((await band.find({ type: 'Text', in: 'speedy:compact' }))?.text).toBe(' 🗜️ ')
  // The hidden controls carry their names in the panel, in columns by what they are for.
  expect((await band.find({ type: 'Text', in: 'speedy:reload' }))?.text).toBe(' 🔄 Recargar Plugins ')
  for (const heading of ['VOZ', 'DICTADO', 'SESIÓN']) expect((await band.find({ type: 'Text', text: new RegExp(`^${heading}$`) }))?.text).toBe(heading)
  await band.unmount()
  await narrow.post({ isClicked: true }, { in: 'speedy:more' })
  await narrow.unmount()
  // Very narrow: the voice and the bin give way to the panel; ⋯ and ✕ stay.
  const tiny = await $.ui.mount({ ...FOOTER, viewport: { columns: 44, rows: 30 } })
  for (const key of ['speedy:paste', 'speedy:send', 'speedy:model', 'speedy:more', 'speedy:exit']) expect(await has(tiny, key)).toBe(true)
  // 📸 gives way with 🗑️: they are one group.
  for (const key of ['speedy:voice', 'speedy:shot', 'speedy:clear']) expect(await has(tiny, key)).toBe(false)
  await tiny.post({ isClicked: true }, { in: 'speedy:more' })
  const panel = await $.ui.mount(BAND)
  expect((await panel.find({ type: 'Text', in: 'speedy:clear' }))?.text).toBe(' 🗑️ Borrar ')
  expect(await has(panel, 'speedy:voice')).toBe(true)
  // 🧹 gives way as the mode does, and waits in the panel with its name.
  expect(await has(tiny, 'speedy:closeall')).toBe(false)
  expect((await panel.find({ type: 'Text', in: 'speedy:closeall' }))?.text).toBe(' 🧹 Cerrar Ventanas ')
  await panel.unmount()
  await tiny.post({ isClicked: true }, { in: 'speedy:more' })
  await tiny.unmount()
  const again = await $.ui.mount({ ...FOOTER, viewport: { columns: 70, rows: 30 } })
  await again.post({ isClicked: true }, { in: 'speedy:more' })
  const reopened = await $.ui.mount(BAND)
  expect(await reopened.find({ type: 'Text', text: / Más / })).toBeDefined()
  await reopened.unmount()
  // ⋯ again closes it.
  await again.post({ isClicked: true }, { in: 'speedy:more' })
  const closed = await $.ui.mount(BAND)
  expect(await closed.find({ type: 'Text', text: / Más / })).toBeUndefined()
  await closed.unmount()
  await again.unmount()
})

test('🗜️ in the ⋯ panel runs /compact and closes the panel', { timeoutMs: 30000 }, async ($, on) => {
  const commands: string[] = []
  on('command.run', (_, e) => { commands.push(e.command); return { text: '' } })
  on('session.usage', () => ({ value: { startedAt: Date.now(), context: { tokens: 900000, window: 1000000, percent: 90 }, rateLimits: [], cost: { usd: 1 } } }))
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.unmount()
  const narrow = await $.ui.mount({ ...FOOTER, viewport: { columns: 60, rows: 30 } })
  await narrow.post({ isClicked: true }, { in: 'speedy:more' })
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:compact' })
  await band.unmount()
  expect(commands).toEqual(['compact'])
  const after = await $.ui.mount(BAND)
  expect(await after.find({ type: 'Text', text: / Más / })).toBeUndefined()
  await after.unmount()
  await narrow.unmount()
})

test('🔧 beside ⚙️ opens Claude Code\'s own /config, as agy\'s 🔧 opens agy\'s', { timeoutMs: 30000 }, async ($, on) => {
  const commands: string[] = []
  on('command.run', (_, e) => { commands.push(e.command); return { text: '' } })
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  const drawn = (await ui.findAll({})).flatMap(element => element.type === 'Client' ? [String(element.key ?? '')] : [])
  expect(drawn[drawn.indexOf('speedy:settings') + 1]).toBe('speedy:claudeconfig')
  expect((await ui.find({ type: 'Text', in: 'speedy:claudeconfig' }))?.text).toBe(' 🔧 ')
  await ui.post({ isClicked: true }, { in: 'speedy:claudeconfig' })
  expect(commands).toEqual(['config'])
  await ui.unmount()
})

test('narrow, the column titles of the networks fit inside the frame', { timeoutMs: 30000 }, async ($, on) => {
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, socials: { github: 'octo' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  // The networks tab is the one open.
  const again = await $.ui.mount({ ...BAND, props: { ...BAND.props, bodyColumns: 50 } })
  // Inside a 50-column frame there are 46 cells: the band of titles takes them, not one more.
  expect((await again.find({ type: 'Text', text: /^ Red +Usuario/ }))?.text.length).toBe(46)
  await again.unmount()
  await ui.unmount()
})

test('distinctVoices keeps one voice per name: the one in use, else the multilingual twin', () => {
  const twins = [
    { value: 'en-US-AndrewNeural', lang: 'en', name: 'Andrew', tag: '', country: 'EE. UU.', gender: 'Male' },
    { value: 'en-US-AndrewMultilingualNeural', lang: 'en', name: 'Andrew', tag: '✦ multi', country: 'EE. UU.', gender: 'Male' },
    { value: 'en-GB-RyanNeural', lang: 'en', name: 'Ryan', tag: '', country: 'Reino Unido', gender: 'Male' },
  ] as const
  expect(distinctVoices(twins, '').map(v => v.value)).toEqual(['en-US-AndrewMultilingualNeural', 'en-GB-RyanNeural'])
  expect(distinctVoices(twins, 'en-US-AndrewNeural').map(v => v.value)).toEqual(['en-US-AndrewNeural', 'en-GB-RyanNeural'])
})

test('a click on the effort chosen, which keeps its fill under the pointer, takes the pick back', { timeoutMs: 30000 }, async ($, on) => {
  const commands: Array<[string, string]> = []
  on('session.model', () => ({ value: 'claude-opus-5-5' }))
  on('command.run', (_, e) => { commands.push([e.command, e.args]); return { text: '' } })
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:model' })
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'effort:high' })
  await band.unmount()
  const picked = await $.ui.mount(BAND)
  expect((await picked.find({ type: 'Text', in: 'speedy:chosen:effort:high' }))?.text).toBe('○ high ')
  await picked.post({ isClicked: true }, { in: 'speedy:chosen:effort:high' })
  await picked.press({ key: 'models:apply' })
  expect(commands).toEqual([])
  await picked.unmount()
  await ui.unmount()
})

test('barOrderOf keeps the parts it knows in their order, once each, and adds the ones it lacks', () => {
  const all = ['core', 'app', 'five_hour', 'seven_day', 'scoped', 'context', 'time', 'tokens']
  expect(barOrderOf(undefined)).toEqual(all)
  expect(barOrderOf(['context', 'nope', 'context', 'core'])).toEqual(['context', 'core', 'app', 'five_hour', 'seven_day', 'scoped', 'time', 'tokens'])
  // An order saved when the session's cost was a part: the model's own limit takes its place.
  expect(barOrderOf(['cost', 'core'])).toEqual(['scoped', 'core', 'app', 'five_hour', 'seven_day', 'context', 'time', 'tokens'])
})

test('the status line priority: the arrows move a part, and the order is kept and written for the status line', { timeoutMs: 60000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'settings:bar' })
  await band.unmount()
  const bar = await $.ui.mount(BAND)
  // The first cannot go up, nor the last down.
  expect(await bar.find({ key: 'order-up:core' })).toBeUndefined()
  expect(await bar.find({ key: 'order-down:tokens' })).toBeUndefined()
  await bar.press({ key: 'order-up:context' })
  const moved = ['core', 'app', 'five_hour', 'seven_day', 'context', 'scoped', 'time', 'tokens']
  expect(w.kept.barOrder).toEqual(moved)
  expect(w.files.some(text => text.includes('"priority"') && text.includes('"context",\n    "scoped"'))).toBe(true)
  await bar.unmount()
  // Restoring the defaults puts the order back too.
  const again = await $.ui.mount(BAND)
  await again.press({ key: 'bar:reset' })
  expect(w.kept.barOrder).toEqual(['core', 'app', 'five_hour', 'seven_day', 'scoped', 'context', 'time', 'tokens'])
  await again.unmount()
  await ui.unmount()
})

test('the status line levels: the steppers move them by 5, keep yellow under red, and are kept and written for the status line', { timeoutMs: 60000 }, async ($, on) => {
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'settings:bar' })
  await band.unmount()
  const bar = await $.ui.mount(BAND)
  // The steppers read − and +.
  expect((await bar.findAll({ type: 'Text', text: ' − ' })).length).toBeGreaterThanOrEqual(4)
  // Not the old ‹ ›: the only ones in the tab are the Commits setting's own two.
  expect((await bar.findAll({ type: 'Text', text: /^ [‹›] $/ })).length).toBe(2)
  await bar.press({ key: 'lvl-up:contextRed' })
  expect(w.kept.barLevels).toEqual({ contextYellow: 60, contextRed: 85, limitYellow: 75, limitRed: 90 })
  expect(w.files.some(text => text.includes('"contextRed": 85'))).toBe(true)
  // Yellow never reaches its red: with red at 85, yellow stops at 80, and at 5 at the bottom.
  for (let i = 0; i < 3; i++) await bar.press({ key: 'lvl-up:contextYellow' })
  expect((w.kept.barLevels as { contextYellow: number }).contextYellow).toBe(75)
  for (let i = 0; i < 5; i++) await bar.press({ key: 'lvl-up:contextYellow' })
  expect((w.kept.barLevels as { contextYellow: number }).contextYellow).toBe(80)
  for (let i = 0; i < 20; i++) await bar.press({ key: 'lvl-down:contextYellow' })
  expect((w.kept.barLevels as { contextYellow: number }).contextYellow).toBe(5)
  await bar.press({ key: 'bar:reset' })
  expect(w.kept.barLevels).toEqual({ contextYellow: 60, contextRed: 80, limitYellow: 75, limitRed: 90 })
  await bar.unmount()
  await ui.unmount()
})

test('osOf: Windows by its USERPROFILE, else macOS; pythonOf: the mod’s environment as each lays it out', () => {
  expect(osOf('C:\\Users\\test')).toBe('windows')
  expect(osOf(undefined)).toBe('mac')
  expect(osOf('')).toBe('mac')
  expect(pythonOf('windows')).toBe('.claude/speedy-code/venv/Scripts/python.exe')
  expect(pythonOf('mac')).toBe('.claude/speedy-code/venv/bin/python')
})

test('on macOS the prompt buttons use its own tools: pbpaste, Ctrl+V and Return by System Events', { timeoutMs: 30000 }, async ($, on) => {
  const fills: string[] = []
  on('prompt.read', () => ({ value: { text: 'Revisá el endpoint', cursor: 0 } }))
  on('prompt.fill', (_, e) => { fills.push(e.text); return { isFilled: true } })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, 'image', { on: false }, { reply: '', sent: [] }, 'mac')
  await ui.post({ isClicked: true }, { in: 'speedy:paste' })
  await ui.post({ isClicked: true }, { in: 'speedy:image' })
  await ui.post({ isClicked: true }, { in: 'speedy:send' })
  expect(fills).toEqual(['image'])
  expect(w.ran).toContainEqual(MAC.clipboardRead)
  expect(w.ran).toContainEqual(MAC.pasteImage)
  expect(w.ran).toContainEqual(MAC.sendEnter)
  expect(MAC.pasteImage.join(' ')).toContain('keystroke "v" using control down')
  // Nothing of Windows' runs on macOS.
  expect(w.ran.filter(argv => argv[0] === 'powershell')).toEqual([])
  expect(w.pressed).toEqual([])
  await ui.unmount()
})

test('on macOS a narration is spoken by speak.py in the mod’s Python, its paths kept with slashes', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: { text: 'Hola, este es el texto que seleccioné en la Mac.' } }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', { on: false }, { reply: '', sent: [] }, 'mac')
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-read' })
  await w.clock.advance(200)
  await band.unmount()
  const speaker = w.ran.find(argv => argv.some(arg => arg.endsWith('speak.py')))
  expect(speaker?.[0]).toBe('/Users/test/.claude/speedy-code/venv/bin/python')
  expect(w.spoken.at(-1)?.NARRATOR_TEXT).toBe('Hola, este es el texto que seleccioné en la Mac.')
  expect(w.spoken.at(-1)?.NARRATOR_SAVE_AS).toMatch(/^\/Users\/test\/Library\/Application Support\/speedy-code\/audio\/[^/]+\/Hola,-este-es-el-texto-.*\.mp3$/)
  expect(w.ran.filter(argv => argv[0] === 'powershell')).toEqual([])
  await ui.unmount()
})

test('scrollThumb: the explorer’s scroll bar has a thumb only when the tree is taller than its room, from top to bottom', () => {
  expect(scrollThumb(10, 0, 10)).toEqual({ start: 0, size: 0 })
  expect(scrollThumb(4, 0, 10)).toEqual({ start: 0, size: 0 })
  expect(scrollThumb(40, 0, 10)).toEqual({ start: 0, size: 3 })
  expect(scrollThumb(40, 15, 10)).toEqual({ start: 4, size: 3 })
  expect(scrollThumb(40, 30, 10)).toEqual({ start: 7, size: 3 })
  // A long tree keeps a thumb of one row, and it reaches the last row with the tree's end.
  expect(scrollThumb(5000, 4990, 10)).toEqual({ start: 9, size: 1 })
})

test('on macOS a file opens in the popup SPEEDY_POPUP names, and in Quick Look where pywebview is missing', () => {
  expect(MAC.popup.slice(0, 2)).toEqual(['/bin/sh', '-c'])
  const script = MAC.popup[2] ?? ''
  expect(script).toContain('"$SPEEDY_PYTHON" "$SPEEDY_POPUP" & viewer=$!')
  expect(script).toContain('wait $viewer && exit 0')
  expect(script).toContain('qlmanage -p "$SPEEDY_IMAGE"')
  expect(script.indexOf('SPEEDY_POPUP')).toBeLessThan(script.indexOf('qlmanage'))
})

test('on macOS, leaving puts the resume command on the clipboard by osascript', { timeoutMs: 30000 }, async ($, on) => {
  const w = world(on, {}, '', { on: false }, '', { on: false }, { reply: '', sent: [] }, true, { on: false }, 'mac')
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await $.session.end({ reason: 'prompt_input_exit', sessionId: 'a1b2-c3', resume: { id: 'a1b2-c3' } })
  expect(w.ran).toContainEqual(MAC.clipboardWrite('claude --resume a1b2-c3'))
  expect(w.copied).toEqual([])
})

test('a fresh install shows the author’s networks; names saved before are kept as they are', { timeoutMs: 30000 }, async ($, on) => {
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  expect((await ui.find({ type: 'Text', in: 'speedy:socials' }))?.text).toBe(' Redes ▾ ')
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /github\.com/ }))?.text).toBe('https://github.com/corbaz')
  expect((await band.findAll({ type: 'Text', text: /^usuario ✎$/ })).length).toBe(0)
  await band.unmount()
  await ui.unmount()
})

test('DESKTOP_FONT_LINES: ⚙ says the Nerd Font Claude Desktop\'s terminal needs and where Desktop sets it', () => {
  expect(DESKTOP_FONT).toBe('JetBrainsMono NF')
  expect(DESKTOP_FONT_LINES.join('\n')).toContain('Configuración → Apariencia → Code font family: JetBrainsMono NF')
  expect(DESKTOP_FONT_LINES.join('\n')).toContain('Code font size')
  // The name stands alone after where it goes, so a click on it (or on Copiar) copies the name and nothing else.
  expect(DESKTOP_FONT_LINES[1]).toBe(DESKTOP_FONT_WHERE + DESKTOP_FONT)
  expect(DESKTOP_FONT_COPIED).toContain('«JetBrainsMono NF» copiado')
})

test('focusOf: the focus view is on while ~/.claude.json has briefTranscript true; off by default', () => {
  expect(focusOf('{"briefTranscript": true, "numStartups": 3}')).toBe('on')
  expect(focusOf('{"numStartups": 3}')).toBe('off')
  expect(focusOf('{"briefTranscript": false}')).toBe('off')
  expect(focusOf('')).toBe('off')
  expect(focusOf('{ roto')).toBe('off')
  // Off first: the default, as the menu lists it; each with what it shows.
  expect(FOCUS_STATES.map(([id, name]) => [id, name])).toEqual([['off', 'Foco desactivado'], ['on', 'Foco activado']])
  expect(FOCUS_STATES.every(([, , what]) => what.length > 20)).toBe(true)
})

test('Foco ▾ beside the mode opens its menu; a choice runs /focus on or off, and the footer follows ~/.claude.json', { timeoutMs: 30000 }, async ($, on) => {
  const commands: Array<[string, string | undefined]> = []
  on('command.run', (_, e) => { commands.push([e.command, e.args]); return { text: '' } })
  FOCUS.json = '{}'
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await w.clock.advance(100)
    // Foco in light blue, off in red: on and off, never sí or no.
    const parts = async () => (await ui.findAll({ type: 'Text', in: 'speedy:focus' })).filter(one => one.text !== '').map(one => [one.text, one.props.color])
    expect(await parts()).toContainEqual([' Foco: ', '#74c0fc'])
    expect(await parts()).toContainEqual(['off', '#ff6b6b'])
    await ui.post({ isClicked: true }, { in: 'speedy:focus' })
    const band = await $.ui.mount(BAND)
    expect(await band.find({ type: 'Text', text: / Modo Foco / })).toBeDefined()
    // Each title with its on or off, in its color: on green, off red.
    expect((await band.find({ type: 'Text', text: /^Foco desactivado \(off\)$/ }))?.props.color).toBe('#ff6b6b')
    expect((await band.find({ type: 'Text', text: /^Foco activado \(on\)$/ }))?.props.color).toBe('#51cf66')
    expect(await band.find({ type: 'Text', text: /\(en uso\)/ })).toBeDefined()
    await band.press({ key: 'focus-set:on' })
    await band.unmount()
    expect(commands).toContainEqual(['focus', 'on'])
    // Claude Code wrote it: the footer says so.
    FOCUS.json = '{"briefTranscript": true}'
    await w.clock.advance(2500)
    expect(await parts()).toContainEqual(['on', '#51cf66'])
    // Typed by hand, /focus off shows too.
    FOCUS.json = '{}'
    await w.clock.advance(2500)
    expect(await parts()).toContainEqual(['off', '#ff6b6b'])
    await ui.unmount()
  } finally {
    FOCUS.json = '{}'
  }
})

test('newestCommit: the newest of both clones\' commits, so Claude Code, OpenCode and agy show one version', () => {
  expect(newestCommit(['1765900000\n', '1765990000\n'])).toBe(1765990000)
  expect(newestCommit(['1765990000', ''])).toBe(1765990000)
  expect(newestCommit(['', 'nada'])).toBe(0)
})

test('versionLabel: the last commit’s moment in Buenos Aires, as vyy.mmdd(hhmm); nothing of a moment not given', () => {
  // 2026-11-17 00:05 UTC is 2026-11-16 21:05 in Buenos Aires (UTC-3, no summer time).
  expect(versionLabel(Date.UTC(2026, 10, 17, 0, 5) / 1000)).toBe('v26.1116(2105)')
  expect(versionLabel(Date.UTC(2027, 0, 1, 2, 59) / 1000)).toBe('v26.1231(2359)')
  expect(versionLabel(Date.UTC(2027, 0, 1, 3, 0) / 1000)).toBe('v27.0101(0000)')
  expect(versionLabel(Number.NaN)).toBe('')
  expect(versionLabel(0)).toBe('')
})

test('footerBlank: as many cells after the footer as are left before it; none without a width or without room', () => {
  expect(footerBlank(160, 100)).toBe(30)
  expect(footerBlank(161, 100)).toBe(30)
  expect(footerBlank(100, 100)).toBe(0)
  expect(footerBlank(80, 100)).toBe(0)
  expect(footerBlank(undefined, 100)).toBe(0)
})

test('repoPage: the repository’s page by its remote, of any site, by https or by ssh, with no user nor key and nothing a shell reads', () => {
  const pages: Array<[string, string]> = [
    ['https://github.com/ana/fotos.git', 'https://github.com/ana/fotos'],
    ['https://ana:clave@github.com/ana/fotos.git', 'https://github.com/ana/fotos'],
    ['git@github.com:ana/fotos.git', 'https://github.com/ana/fotos'],
    ['ssh://git@ssh.github.com:443/ana/fotos.git', 'https://github.com/ana/fotos'],
    ['ssh://git@git.casa.com:2222/ana/fotos.git', 'https://git.casa.com/ana/fotos'],
    ['git@gitlab.com:grupo/equipo/fotos.git', 'https://gitlab.com/grupo/equipo/fotos'],
    ['http://git.casa.com:8080/ana/fotos/', 'http://git.casa.com:8080/ana/fotos'],
    ['git@ssh.dev.azure.com:v3/casa/Mi%20Proyecto/fotos', 'https://dev.azure.com/casa/Mi%20Proyecto/_git/fotos'],
    ['https://casa@dev.azure.com/casa/web/_git/fotos', 'https://dev.azure.com/casa/web/_git/fotos'],
    ['https://github.com/ana/x\'; calc \'.git', 'https://github.com/ana/x%27%3B%20calc%20%27'],
    ['https://github.com/ana/a’bñ.git', 'https://github.com/ana/a%E2%80%99b%C3%B1'],
  ]
  expect(pages.map(([remote]) => repoPage(remote))).toEqual(pages.map(([, page]) => page))
  // A folder, or a name of ssh's own settings, has none.
  for (const remote of ['', 'C:\\repos\\fotos.git', 'C:/repos/fotos', '\\\\casa\\repos\\fotos', '/srv/fotos.git', '../fotos', 'file:///srv/fotos.git', 'casa:ana/fotos.git']) expect(repoPage(remote)).toBe('')
})

test('repoPageOf: the remote the branch follows first, then origin, then any other that has a page', () => {
  const listed = 'copia\t/srv/fotos.git (fetch)\r\ncopia\t/srv/fotos.git (push)\r\norigin\tgit@github.com:ana/fotos.git (fetch)\r\neva\thttps://gitlab.com/eva/fotos.git (fetch) [blob:none]'
  expect(['eva', '', 'copia', '.'].map(followed => repoPageOf(listed, followed))).toEqual(['https://gitlab.com/eva/fotos', 'https://github.com/ana/fotos', 'https://github.com/ana/fotos', 'https://github.com/ana/fotos'])
  expect(repoPageOf('eva\thttps://gitlab.com/eva/fotos.git (fetch)', '')).toBe('https://gitlab.com/eva/fotos')
  expect(repoPageOf('', 'https://gitlab.com/eva/fotos.git')).toBe('https://gitlab.com/eva/fotos')
  expect(repoPageOf('', '')).toBe('')
})

test('a click on the branch opens the repository’s page in the browser, green a second, once for a double click; with no page it says so', { timeoutMs: 30000 }, async ($, on) => {
  let cwd = 'C:/Users/test/proyectos/facturas'
  on('session.cwd', () => ({ value: cwd }))
  Object.assign(GIT, { branch: 'arreglo', remotes: 'origin\tgit@github.com:ana/fotos.git (fetch)\n', follows: 'origin\n' })
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await w.clock.advance(100)
    await ui.unmount()
    TOASTS.length = 0
    const footer = await $.ui.mount({ ...FOOTER, viewport: { columns: 200, rows: 30 } })
    const click = () => footer.post({ isClicked: true }, { in: 'speedy:branch' })
    const label = async () => { const found = await footer.find({ type: 'Text', in: 'speedy:branch' }); return [found?.text, found?.props.color] }
    expect(await label()).toEqual([' ⎇ arreglo ', '#d787ff'])
    await click()
    await w.clock.advance(150)
    await click()
    await w.clock.advance(100)
    expect(w.opened).toEqual(["Start-Process 'https://github.com/ana/fotos'"])
    expect(await label()).toEqual([' ⎇ arreglo ', '#51cf66'])
    await w.clock.advance(3000)
    expect(await label()).toEqual([' ⎇ arreglo ', '#d787ff'])
    expect(TOASTS).toEqual([])
    GIT.remotes = ''
    await click()
    await w.clock.advance(100)
    expect([w.opened.length, TOASTS]).toEqual([1, ['speedy-code: este repo no tiene una página web.']])
    // Nothing opened: the next click asks again at once. Git failing is not a repository with no page.
    GIT.remoteFails = true
    await click()
    await w.clock.advance(100)
    expect([w.opened.length, TOASTS.at(-1)]).toEqual([1, 'speedy-code: no pude leer los remotos de este repo.'])
    Object.assign(GIT, { remoteFails: false, remotes: 'origin\tgit@github.com:ana/fotos.git (fetch)\n' })
    await click()
    await w.clock.advance(100)
    expect(w.opened.length).toBe(2)
    // Another folder's page is another one: the pause is not its own.
    cwd = 'C:/Users/test/proyectos/otra'
    await click()
    await w.clock.advance(100)
    expect(w.opened.length).toBe(3)
    // One that fails late leaves the pause of the folder clicked after it alone.
    let answer = () => {}
    GIT.late = new Promise(done => { answer = done })
    cwd = 'C:/Users/test/proyectos/tarde'
    const late = click()
    await w.clock.advance(100)
    cwd = 'C:/Users/test/proyectos/nueva'
    await click()
    await w.clock.advance(100)
    expect(w.opened.length).toBe(4)
    answer()
    await late
    await w.clock.advance(100)
    expect(TOASTS.at(-1)).toBe('speedy-code: no pude leer los remotos de este repo.')
    await click()
    await w.clock.advance(100)
    expect(w.opened.length).toBe(4)
    await w.clock.advance(1100)
    await footer.unmount()
  } finally {
    Object.assign(GIT, { branch: '', remotes: '', follows: '', remoteFails: false, late: undefined })
  }
})

test('the folder and the branch have their names above them too, by what a click would do; with labels off, none', { timeoutMs: 30000 }, async ($, on) => {
  GIT.branch = 'main'
  const panes: string[] = []
  on('session.cwd', () => ({ value: 'C:/Users/test/proyectos/facturas' }))
  on('ui.open', (_, e) => { if (!panes.includes(e.id)) panes.push(e.id); return { value: { isPlaced: true } } })
  on('ui.close', (_, e) => { panes.splice(panes.indexOf(e.id), 1); return { value: undefined } })
  on('ui.panes', () => ({ value: panes.map(id => ({ id, title: id, isShown: true, isFocused: false, isPlaced: true })) }))
  try {
    const store: Record<string, unknown> = { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }
    const { w, ui } = await footerSession($, on, store)
    await w.clock.advance(100)
    await ui.unmount()
    const footer = await $.ui.mount({ ...FOOTER, viewport: { columns: 200, rows: 30 } })
    const name = async (key: string) => {
      const drawn = await footer.findAll({})
      const at = drawn.findIndex(element => element.type === 'Box' && element.key === `tip:${key}`)
      const client = (await footer.find({ key }))?.props?.props as { hover?: { scope?: string } } | undefined
      return at < 0 ? undefined : [drawn[at + 1]?.text, client?.hover?.scope, (drawn[at]?.props as { left?: number }).left]
    }
    // Centered over ` ⎇ main `, 8 cells, as every control's.
    expect(await name('speedy:branch')).toEqual([' Abrir Repo ', 'tip:speedy:branch', -2])
    // The explorer is open from the start: drawn beside the chat, a click closes it.
    const pane = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 48 }, surface: 'terminal' })
    expect((await name('speedy:place'))?.slice(0, 2)).toEqual([' Cerrar Explorador ', 'tip:speedy:place'])
    await pane.unmount()
    await footer.post({ isClicked: true }, { in: 'speedy:place' })
    await w.clock.advance(100)
    expect(panes).toEqual([])
    expect((await name('speedy:place'))?.[0]).toBe(' Abrir Explorador ')
    // Under a prompt, not beside it, it takes no columns of the footer's and is open all the same.
    await footer.post({ isClicked: true }, { in: 'speedy:place' })
    await w.clock.advance(100)
    const under = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 48, placement: 'inline' }, surface: 'terminal' })
    expect((await name('speedy:place'))?.[0]).toBe(' Cerrar Explorador ')
    await under.unmount()
    await footer.unmount()
  } finally {
    GIT.branch = ''
  }
})

test('the footer ends with the folder, home as ~, and the git branch after ✕; it keeps its room before the lowest controls, and only a narrow one drops it', { timeoutMs: 30000 }, async ($, on) => {
  GIT.branch = 'main'
  try {
    on('session.cwd', () => ({ value: 'C:/Users/test/proyectos/facturas' }))
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await w.clock.advance(100)
    await ui.unmount()
    const wide = await $.ui.mount({ ...FOOTER, viewport: { columns: 200, rows: 30 } })
    expect((await wide.find({ type: 'Text', in: 'speedy:place' }))?.text).toBe(' ~\\proyectos\\facturas')
    expect((await wide.find({ type: 'Text', in: 'speedy:branch' }))?.text).toBe(' ⎇ main ')
    // A dim bar between ✕ and the folder, as between the footer's other parts.
    const order = (await wide.findAll({})).flatMap(element => element.type === 'Client' ? [String(element.key ?? '')] : element.type === 'Text' && element.text === '│' ? ['│'] : [])
    expect(order.slice(order.indexOf('speedy:exit'), order.indexOf('speedy:exit') + 3)).toEqual(['speedy:exit', '│', 'speedy:place'])
    expect(order.at(order.indexOf('speedy:place') + 1)).toBe('speedy:branch')
    expect(await wide.find({ type: 'Text', text: /v:/ }).then(found => found !== undefined, () => false)).toBe(false)
    const blank = (await wide.findAll({ type: 'Box' })).find(box => String(box.key ?? '') === 'speedy:blank')
    expect(blank === undefined).toBe(false)
    await wide.unmount()
    // Not so wide: the folder stays, and the controls ranked lowest go to ⋯.
    const middle = await $.ui.mount({ ...FOOTER, viewport: { columns: 115, rows: 30 } })
    expect(await middle.find({ type: 'Text', in: 'speedy:place' }).then(found => found !== undefined, () => false)).toBe(true)
    expect(await middle.find({ type: 'Text', in: 'speedy:more' }).then(found => found !== undefined, () => false)).toBe(true)
    await middle.unmount()
    // Narrow: the controls always drawn keep their room, and the folder goes before any of them.
    const narrow = await $.ui.mount({ ...FOOTER, viewport: { columns: 70, rows: 30 } })
    expect(await narrow.find({ type: 'Text', in: 'speedy:place' }).then(found => found !== undefined, () => false)).toBe(false)
    expect(await narrow.find({ type: 'Text', in: 'speedy:exit' }).then(found => found !== undefined, () => false)).toBe(true)
    await narrow.unmount()
  } finally {
    GIT.branch = ''
  }
})

test('the status line file carries the version, asked of git again when a run is cut off as a plugin reload cuts them', { timeoutMs: 30000 }, async ($, on) => {
  GIT.stamp = String(Date.UTC(2026, 10, 17, 0, 5) / 1000)
  GIT.aborts = 1
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await w.clock.advance(100)
    await ui.unmount()
    expect(GIT.aborts).toBe(0)
    expect(w.files.some(text => text.includes('"version": "v26.1116(2105)"'))).toBe(true)
  } finally {
    GIT.stamp = ''
    GIT.aborts = 0
  }
})

test('the version is asked of git again every minute: a pull shows on the status line with no reload', { timeoutMs: 30000 }, async ($, on) => {
  GIT.stamp = String(Date.UTC(2026, 10, 17, 0, 5) / 1000)
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await w.clock.advance(100)
    expect(w.files.some(text => text.includes('"version": "v26.1116(2105)"'))).toBe(true)
    // A pull: the clone's last commit is a later one.
    GIT.stamp = String(Date.UTC(2026, 10, 17, 3, 30) / 1000)
    await w.clock.advance(61000)
    expect(w.files.at(-1)?.includes('"version": "v26.1117(0030)"')).toBe(true)
    await ui.unmount()
  } finally {
    GIT.stamp = ''
  }
})

test('nerdText: an emoji gives way to its Nerd Fonts glyph and the label keeps its width; other text is left alone', () => {
  for (const glyph of Object.values(NERD_ICONS)) {
    expect(glyph.length).toBe(1)
    const code = glyph.codePointAt(0) ?? 0
    expect(code >= 0xe000 && code <= 0xf8ff).toBe(true)
  }
  expect(nerdText(' 📋 ')).toBe(' \uf0c5\u00a0 ')
  // The commits row's sign has its glyph too: with glyphs its name starts where the rows of ▶ and ✦ start theirs.
  expect(nerdText(' ≡ ')).toBe(' \uf03a\u00a0 ')
  for (const sign of [' ▶ ', ' ✦ ']) expect(cells(nerdText(' ≡ '))).toBe(cells(nerdText(sign)))
  expect(nerdText(' 🖼️ imagen ')).toBe(' \uf03e\u00a0 imagen ')
  expect(nerdText(' × ')).toBe(' \uea76\u00a0')
  expect(nerdText(' ⏸︎ ')).toBe(' \uf04c\u00a0 ')
  expect(nerdText('✔ listo · ⚠  compactar')).toBe('\uf00c\u00a0 listo · \uf071\u00a0  compactar')
  expect(nerdText(' Fable 5.2 ▾ ')).toBe(' Fable 5.2 ▾ ')
  // On macOS the cell after a glyph is a plain blank: Ghostty draws the glyph whole only before one.
  expect(nerdText(' 📋 ', ' ')).toBe(' \uf0c5  ')
  expect(nerdText(' × ', ' ')).toBe(' \uea76 ')
  for (const label of [' 📋 ', ' 🖼️ imagen ', ' ⚙️ ', ' 🗣  Elena · ES ▾', ' 👁️ ']) expect(cells(nerdText(label))).toBe(cells(label))
  // A one-cell sign's glyph brings the cell it spills over.
  for (const label of [' ⏸︎ ', ' ✔ ', ' ⏳ ']) expect(cells(nerdText(label))).toBe(cells(label) + 1)
})

test('⚙ → Barra de Estado → a size and a family set the font of the terminal by terminal_font.py, and the row says both', { timeoutMs: 30000 }, async ($, on) => {
  const store: Record<string, unknown> = { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }
  const { w, ui } = await footerSession($, on, store)
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'settings:bar' })
  await band.unmount()
  const before = await $.ui.mount(BAND)
  expect((await before.find({ type: 'Text', text: /la de tu terminal/ }))?.text).toContain('○ la de tu terminal')
  await before.press({ key: 'bar:font:14' })
  await before.unmount()
  const after = await $.ui.mount(BAND)
  expect((await after.find({ type: 'Text', text: /JetBrains Mono · / }))?.text).toContain('● JetBrains Mono · 14 pt')
  // The other font, at the size in use.
  await after.press({ key: 'bar:family:meslo' })
  await after.unmount()
  const other = await $.ui.mount(BAND)
  expect((await other.find({ type: 'Text', text: /Meslo · / }))?.text).toContain('● Meslo · 14 pt')
  await other.unmount()
  await ui.unmount()
})

test('⚙ → Barra de Estado → Usar Nerd Fonts draws the footer with glyphs, keeps the choice, and switches back', { timeoutMs: 30000 }, async ($, on) => {
  const store: Record<string, unknown> = { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }
  const { w, ui } = await footerSession($, on, store)
  const label = async (view: { find: typeof ui.find }, key: string) => (await view.find({ type: 'Text', in: key }))?.text
  expect(await label(ui, 'speedy:copy')).toBe(' 📋 ')
  expect(await label(ui, 'speedy:exit')).toBe(' × ')
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'settings:bar' })
  await band.unmount()
  const setup = await $.ui.mount(BAND)
  expect((await setup.find({ type: 'Text', text: /Usar Nerd Fonts/ }))?.text).toBe(' Usar Nerd Fonts ')
  await setup.press({ key: 'bar:icons' })
  await setup.unmount()
  await ui.unmount()
  const nerd = await $.ui.mount(FOOTER)
  expect(await label(nerd, 'speedy:copy')).toBe(' \uf0c5\u00a0 ')
  expect(await label(nerd, 'speedy:exit')).toBe(' \uea76\u00a0')
  await nerd.unmount()
  const again = await $.ui.mount(BAND)
  expect((await again.find({ type: 'Text', text: /Volver a los emojis/ }))?.text).toBe(' Volver a los emojis ')
  // The menus too: each element turns its own texts into glyphs.
  expect((await again.find({ type: 'Text', text: /Iconos/ }))?.text.startsWith(' \uefcc\u00a0  Iconos ')).toBe(true)
  await again.press({ key: 'bar:icons' })
  await again.unmount()
  const back = await $.ui.mount(FOOTER)
  expect(await label(back, 'speedy:copy')).toBe(' 📋 ')
  await back.unmount()
})

test('⚙ → Barra de Estado → Ver labels: each control’s name shows above it while the pointer is on it; the switch hides them, and the choice is kept', { timeoutMs: 30000 }, async ($, on) => {
  const store: Record<string, unknown> = { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }
  const { w, ui } = await footerSession($, on, store)
  // The name waits hidden above the control, and the pointer on the control reveals it: one hover group.
  const tip = async (view: { find: typeof ui.find; findAll: typeof ui.findAll }, key: string) => {
    // The drawing in order: the card's Box, then its Text.
    const drawn = await view.findAll({})
    const at = drawn.findIndex(element => element.type === 'Box' && element.key === `tip:${key}`)
    if (at < 0) return undefined
    const client = (await view.find({ key }))?.props?.props as { hover?: { scope?: string } } | undefined
    return { card: drawn[at]?.props, scope: client?.hover?.scope, text: drawn[at + 1]?.text }
  }
  expect(await tip(ui, 'speedy:copy')).toEqual({
    // The kit leaves a Box's `hover` out of what it reports: the Client's own carries the group.
    // Centered over the control: ` Copiar Selección ` is 18 cells, ` 📋 ` 4, so it starts 7 to the left.
    card: expect.objectContaining({ position: 'absolute', top: -1, left: -7, display: 'none' }),
    scope: 'tip:speedy:copy',
    text: ' Copiar Selección '
  })
  expect((await tip(ui, 'speedy:paste'))?.text).toBe(' Pegar del Portapapeles ')
  expect((await tip(ui, 'speedy:image'))?.text).toBe(' Pegar Imagen ')
  expect((await tip(ui, 'speedy:settings'))?.text).toBe(' Configuración ')
  expect((await tip(ui, 'speedy:exit'))?.text).toBe(' Salir ')
  await ui.post({ isClicked: true }, { in: 'speedy:settings' })
  await w.clock.advance(200)
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'settings:bar' })
  await band.unmount()
  const setup = await $.ui.mount(BAND)
  expect((await setup.find({ type: 'Text', text: /Ver labels/ }))?.text).toContain('Ver labels')
  expect((await setup.find({ type: 'Text', text: /Ocultar labels/ }))?.text).toBe(' Ocultar labels ')
  await setup.press({ key: 'bar:labels' })
  await setup.unmount()
  await ui.unmount()
  // Off: no name waits above any control, and the choice is kept for the next sessions.
  const plain = await $.ui.mount(FOOTER)
  expect(await tip(plain, 'speedy:copy')).toBeUndefined()
  expect(await tip(plain, 'speedy:exit')).toBeUndefined()
  expect(await tip(plain, 'speedy:place')).toBeUndefined()
  await plain.unmount()
  expect(w.kept.labels).toBe(false)
  const again = await $.ui.mount(BAND)
  expect((await again.find({ type: 'Text', text: /Mostrar labels/ }))?.text).toBe(' Mostrar labels ')
  await again.press({ key: 'bar:labels' })
  await again.unmount()
  const back = await $.ui.mount(FOOTER)
  expect((await tip(back, 'speedy:copy'))?.text).toBe(' Copiar Selección ')
  await back.unmount()
  expect(w.kept.labels).toBe(true)
})

test('nextMode: where shift+tab goes from each mode, by what the line then offers and what the session has', () => {
  expect(nextMode('default', true, false)).toBe('acceptEdits')
  expect(nextMode('acceptEdits', true, false)).toBe('plan')
  expect(nextMode('plan', false, false)).toBe('default')
  expect(nextMode('plan', true, false)).toBe('auto')
  expect(nextMode('plan', true, true)).toBe('bypassPermissions')
  expect(nextMode('bypassPermissions', true, true)).toBe('auto')
  expect(nextMode('bypassPermissions', false, true)).toBe('default')
  expect(nextMode('auto', false, true)).toBe('default')
})

test('modeAfterHint: the line names the mode it leaves, and the next line tells where it went', () => {
  let known: ModeKnown = { now: '', start: 'bypassPermissions', hasBypass: false }
  // A session's first line names no mode: the one the settings start in, as the cycle is offered.
  known = modeAfterHint(known, '(shift+tab to cycle)')
  expect(known.now).toBe('bypassPermissions')
  for (const [left, then, now] of [
    ['bypass permissions on (shift+tab to cycle)', '(shift+tab to cycle)', 'auto'],
    ['auto mode on (shift+tab to cycle)', '', 'default'],
    ['manual mode on', '(shift+tab to cycle)', 'acceptEdits'],
    ['accept edits on (shift+tab to cycle)', '(shift+tab to cycle)', 'plan'],
    ['plan mode on (shift+tab to cycle)', '(shift+tab to cycle)', 'bypassPermissions']
  ] as const) {
    known = modeAfterHint(known, left)
    known = modeAfterHint(known, then)
    expect(known.now).toBe(now)
  }
  // A line that names none and follows none changes nothing; nothing said at all is the mode that asks.
  expect(modeAfterHint(known, '(shift+tab to cycle) · esc to interrupt').now).toBe('bypassPermissions')
  expect(modeAfterHint(known, '').now).toBe('default')
  expect(modeAfterHint(known, '? for shortcuts').now).toBe('default')
  // With settings that start in manual, a cycle offered tells only that the mode is another.
  expect(modeAfterHint({ now: '', start: 'default', hasBypass: false }, '(shift+tab to cycle)').now).toBe('')
  expect(modeAfterHint({ now: 'default', start: 'default', hasBypass: false }, '(shift+tab to cycle)').now).toBe('')
})

const hintOf = (hint: string) => ({ plugin: 'speedy-code', component: 'PromptHint', requestId: 'hint', props: { isDraft: false, isWorking: false, hint }, surface: 'terminal' }) as const
const realWait = (ms: number) => new Promise(resolve => setTimeout(resolve, ms))

test('the footer names the permission mode in force; its menu explains each one, and a click presses shift+tab until the mode is the one asked', { timeoutMs: 30000 }, async ($, on) => {
  on('settings.read', () => ({ value: { permissions: { defaultMode: 'bypassPermissions' } } }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  let hint = await $.ui.mount(hintOf('(shift+tab to cycle)'))
  // The line is left as Claude Code draws it.
  expect((await hint.find({ type: 'Text' }))?.text).toBe('modes')
  await w.clock.advance(300)
  expect((await ui.find({ type: 'Text', in: 'speedy:mode' }))?.text).toBe(' YOLO ▾ ')
  await ui.post({ isClicked: true }, { in: 'speedy:mode' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /Modo de Permisos/ }))?.text).toBe(' Modo de Permisos ')
  // The mode with no questions is named YOLO alone, in the menu and in its note.
  expect(await band.find({ type: 'Text', text: /Sin permisos/ })).toBeUndefined()
  expect(await band.find({ type: 'Text', text: /Auto y YOLO solo están/ })).toBeDefined()
  for (const [id, , , , what] of MODES) {
    expect(await band.find({ key: `mode-set:${id}` })).toBeDefined()
    expect((await band.find({ type: 'Text', text: what }))?.text).toBe(`    ${what}`)
  }
  // The mode in use: a click on it presses nothing.
  await band.press({ key: 'mode-set:bypassPermissions' })
  await realWait(200)
  expect(w.pressed).toEqual([])
  // Another one: shift+tab, once for each mode the session passes through. The line names the mode left.
  const shows = async (text: string) => { await hint.unmount(); hint = await $.ui.mount(hintOf(text)) }
  await ui.post({ isClicked: true }, { in: 'speedy:mode' })
  await band.press({ key: 'mode-set:default' })
  await realWait(300)
  expect(w.pressed).toEqual(['shift+tab'])
  await shows('bypass permissions on (shift+tab to cycle)')
  await shows('(shift+tab to cycle)')
  await realWait(400)
  expect(w.pressed).toEqual(['shift+tab', 'shift+tab'])
  await shows('auto mode on (shift+tab to cycle)')
  await shows('')
  await realWait(400)
  expect(w.pressed).toEqual(['shift+tab', 'shift+tab'])
  await w.clock.advance(300)
  expect((await ui.find({ type: 'Text', in: 'speedy:mode' }))?.text).toBe(' Manual ▾ ')
  await hint.unmount()
  await band.unmount()
  await ui.unmount()
})

test('a prompt sent says the mode outright; on macOS the cycle is pressed by System Events', { timeoutMs: 30000 }, async ($, on) => {
  on('classic.UserPromptSubmit', () => ({}))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', { on: false }, { reply: '', sent: [] }, 'mac')
  await $.classic.UserPromptSubmit({ session_id: 's', transcript_path: '', cwd: '/p', prompt: 'hola', permission_mode: 'plan' })
  await w.clock.advance(300)
  expect((await ui.find({ type: 'Text', in: 'speedy:mode' }))?.text).toBe(' Plan ▾ ')
  let hint = await $.ui.mount(hintOf('(shift+tab to cycle)'))
  await ui.post({ isClicked: true }, { in: 'speedy:mode' })
  const band = await $.ui.mount(BAND)
  await band.press({ key: 'mode-set:default' })
  await realWait(300)
  await hint.unmount()
  hint = await $.ui.mount(hintOf('plan mode on (shift+tab to cycle)'))
  await hint.unmount()
  hint = await $.ui.mount(hintOf(''))
  await realWait(300)
  expect(w.ran.filter(argv => argv[0] === 'osascript')).toEqual([MAC.cycleMode])
  expect(w.ran.filter(argv => argv[0] === 'powershell')).toEqual([])
  await hint.unmount()
  await band.unmount()
  await ui.unmount()
})

test('the conversations menu opens at once, says it is reading them, and lists them as sessions.py answers', { timeoutMs: 30000 }, async ($, on) => {
  let answer = () => {}
  SESSIONS.gate = new Promise<void>(resolve => { answer = resolve })
  SESSIONS.rows = `${JSON.stringify({ id: 'a1', title: 'Facturas', updated: 1763560000 })}\n`
  on('session.cwd', () => ({ value: 'C:/proyectos/facturas' }))
  const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await ui.post({ isClicked: true }, { in: 'speedy:sessions' })
  const band = await $.ui.mount(BAND)
  expect((await band.find({ type: 'Text', text: /Leyendo/ }))?.text).toBe('  Leyendo las conversaciones…')
  answer()
  await realWait(200)
  expect(await band.find({ key: 'session-open:a1' })).toBeDefined()
  expect(await band.find({ type: 'Text', text: /Leyendo/ })).toBeUndefined()
  SESSIONS.gate = Promise.resolve()
  SESSIONS.rows = ''
  await band.unmount()
  await ui.unmount()
})

test('the 📎 menu lists the narrations kept from their folder, newest first by the moment in their names, with no program run', { timeoutMs: 30000 }, async ($, on) => {
  on('fs.list', (_, e) => ({ value: /speedy-code\/audio\/[^/]+$/.test(e.path.replace(/\\/g, '/')) ? [
    { name: 'Viejo-26-11-01_09-00-00.mp3', kind: 'file', size: 1, mtimeMs: 0, isLink: false },
    { name: 'Nuevo-26-11-19_20-30-00.mp3', kind: 'file', size: 1, mtimeMs: 0, isLink: false },
    { name: 'Nuevo-26-11-19_20-30-00.txt', kind: 'file', size: 1, mtimeMs: 0, isLink: false },
    { name: 'Medio-26-11-10_12-00-00.mp3', kind: 'file', size: 1, mtimeMs: 0, isLink: false }
  ] : [] }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, isEnabled: true })
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  const band = await $.ui.mount(BAND)
  const rows = []
  // Each row's text, a control as its ▶ is.
  for (const at of [0, 1, 2]) rows.push((await band.find({ type: 'Text', in: `speedy:clip-name:${at}` }))?.text?.trim().split(' ')[0])
  expect(rows).toEqual(['Nuevo', 'Medio', 'Viejo'])
  expect(w.ran.filter(argv => argv.join(' ').includes('*.mp3'))).toEqual([])
  await band.unmount()
  await ui.unmount()
})

test('an answer’s narration is made, then played in the viewer’s popup as soon as it is whole', { timeoutMs: 30000 }, async ($, on) => {
  on('fs.stat', (_, e) => {
    if (!e.path.endsWith('.mp3')) throw new Error('ENOENT')
    return { value: { kind: 'file', size: 1, mtimeMs: 0, isLink: false } }
  })
  const w = world(on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', { on: false }, 'un texto copiado para leer en voz alta')
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  SPEAKER.makes = true
  try {
    await answer($, 'Listo, ya quedó el cambio hecho.')
    await w.clock.settle()
    const made = w.spoken.find(env => env.NARRATOR_TEXT !== undefined)
    expect(made).toMatchObject({ NARRATOR_TEXT: 'Listo, ya quedó el cambio hecho.', NARRATOR_ONLY_MAKE: '1' })
    expect(made?.NARRATOR_SAVE_AS ?? '').toMatch(/\.mp3$/)
    // The popup plays the file it was kept in, driven by a control file as any narration is.
    const shown = w.spoken.find(env => env.SPEEDY_FILE !== undefined)
    expect(shown?.SPEEDY_FILE).toBe(made?.NARRATOR_SAVE_AS)
    expect(shown?.SPEEDY_CONTROL ?? '').not.toBe('')
    expect(w.ran.filter(argv => argv.some(arg => arg.endsWith('view_file.ps1'))).length).toBe(1)
  } finally {
    SPEAKER.makes = false
  }
})

test('a selection read is made, then played in the viewer’s popup, which has the narrator’s voice for its Resumen’s Escuchar', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.selection', () => ({ value: { text: 'Hola, este es el texto que seleccioné en la terminal.' } }))
  on('fs.stat', (_, e) => {
    if (!e.path.endsWith('.mp3')) throw new Error('ENOENT')
    return { value: { kind: 'file', size: 1, mtimeMs: 0, isLink: false } }
  })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  SPEAKER.makes = true
  try {
    await ui.post({ isClicked: true }, { in: 'speedy:clip' })
    await w.clock.advance(200)
    const band = await $.ui.mount(BAND)
    await band.post({ isClicked: true }, { in: 'speedy:clip-read' })
    await w.clock.advance(300)
    const made = w.spoken.find(env => env.NARRATOR_TEXT !== undefined)
    expect(made).toMatchObject({ NARRATOR_TEXT: 'Hola, este es el texto que seleccioné en la terminal.', NARRATOR_ONLY_MAKE: '1' })
    const shown = w.spoken.find(env => env.SPEEDY_FILE !== undefined)
    expect(shown?.SPEEDY_FILE).toBe(made?.NARRATOR_SAVE_AS)
    expect(shown).toMatchObject({ SPEEDY_VOICE: 'es-AR-ElenaNeural', SPEEDY_SPEED: '1.3' })
    expect(w.ran.filter(argv => argv.some(arg => arg.endsWith('view_file.ps1'))).length).toBe(1)
    await band.unmount()
  } finally {
    SPEAKER.makes = false
  }
  await ui.unmount()
})

test('a session starts with Nerd Fonts glyphs whenever a Nerd Font is installed, whatever was chosen before', { timeoutMs: 30000 }, async ($, on) => {
  expect(startIcons('emoji', true)).toBe('nerd')
  expect(startIcons(undefined, true)).toBe('nerd')
  expect(startIcons(undefined, false)).toBe('emoji')
  expect(startIcons('emoji', false)).toBe('emoji')
  // A terminal whose own font is a Nerd Font, with none installed apart: as chosen.
  expect(startIcons('nerd', false)).toBe('nerd')
  on('fs.list', (_, e) => ({ value: e.path.replace(/\\/g, '/').endsWith('Microsoft/Windows/Fonts') ? [{ name: 'SymbolsNerdFontMono-Regular.ttf', kind: 'file', size: 1, mtimeMs: 0, isLink: false }] : [] }))
  const w = world(on, { icons: 'emoji' })
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await w.clock.settle()
  expect(JSON.parse(w.files.at(-1) ?? '{}').icons).toBe('nerd')
})

test('📸 stands first, at the left of 📋: the capture goes to the clipboard and the prompt, and shows in a popup that saves it when asked', { timeoutMs: 30000 }, async ($, on) => {
  SHOT.taken.length = 0
  SHOT.previews.length = 0
  SHOT.says = 'shot 800x600 attached'
  SHOT.popupSays = 'saved QzpcVXNlcnNcdGVzdFxQaWN0dXJlc1xzcGVlZHktY29kZVxjYXB0dXJhLnBuZw==\r\n'
  SHOT.infos.length = 0
  TOASTS.length = 0
  DIALOG.asked = []
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    const controls = (await ui.findAll({ type: 'Client' })).map(client => String(client.key ?? ''))
    expect(controls.indexOf('speedy:shot')).toBeGreaterThan(-1)
    expect(controls.indexOf('speedy:copy')).toBe(controls.indexOf('speedy:shot') + 1)
    expect((await ui.find({ type: 'Text', in: 'speedy:shot' }))?.text).toBe(' 📸 ')
    await ui.post({ isClicked: true }, { in: 'speedy:shot' })
    await w.clock.advance(200)
    // Kept under the mod's own folder, and pasted in the prompt by the tool itself, the terminal in front.
    // Each capture in a file of its own, named as it would be saved: its preview holds it while it is up.
    expect(SHOT.taken.length).toBe(1)
    expect(SHOT.taken[0]).toMatch(/^windows C:\\Users\\test\\speedy-code\\shots\\captura_\d\d-\d\d-\d\d_\d\d-\d\d-\d\d\.png attach$/)
    expect(TOASTS).toContain('speedy-code: captura (800x600) copiada al portapapeles y adjunta al prompt.')
    // Its preview: the image popup, with the name it would be saved under.
    expect(SHOT.previews.length).toBe(1)
    // The popup is told whose it is, and the session's folder and branch: its bottom line says them.
    expect(SHOT.app).toBe('Claude Code | string | string')
    expect(SHOT.previews[0]).toMatch(/^view\.ps1 C:\\Users\\test\\speedy-code\\shots\\(captura_\d\d-\d\d-\d\d_\d\d-\d\d-\d\d\.png) as \1$/)
    // Guardar pressed there: the popup says where it wrote it.
    expect(TOASTS).toContain('speedy-code: guardé la captura en C:\\Users\\test\\Pictures\\speedy-code\\captura.png')
    // It has Info at the left of its bottom line: pressed, it shows the capture's name, date, kind, size and path.
    expect(SHOT.infos).toEqual(['1'])
    const shot = /^view\.ps1 (\S+) as /.exec(SHOT.previews[0] ?? '')?.[1] ?? ''
    SHOT.popupSays = `info ${btoa(shot)}\r\n`
    await ui.post({ isClicked: true }, { in: 'speedy:shot' })
    await w.clock.settle()
    expect(SHOT.previews.length).toBe(2)
    const second = /^view\.ps1 (\S+) as /.exec(SHOT.previews[1] ?? '')?.[1] ?? ''
    expect(FILE_INFO.asked.at(-1)).toBe(second)
    expect(FILE_INFO.briefs.at(-1)).toBe('1')
    expect(DIALOG.asked).toEqual(['info'])
    await ui.unmount()
  } finally {
    SHOT.popupSays = ''
  }
})

test('📸 with the popup of images copied up shows no preview: the capture comes into the popup instead', { timeoutMs: 30000 }, async ($, on) => {
  SHOT.taken.length = 0
  SHOT.previews.length = 0
  SHOT.says = 'shot 800x600 attached'
  COPIES.history = HISTORY
  let letGo = () => {}
  COPIES.hold = new Promise<void>(resolve => { letGo = resolve })
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await ui.post({ isClicked: true }, { in: 'speedy:copied' })
    await w.clock.advance(200)
    await ui.post({ isClicked: true }, { in: 'speedy:shot' })
    await w.clock.advance(200)
    expect(SHOT.taken.length).toBe(1)
    expect(SHOT.previews).toEqual([])
    // The popup closed, the next capture has its preview again.
    letGo()
    await w.clock.settle()
    await ui.post({ isClicked: true }, { in: 'speedy:shot' })
    await w.clock.advance(200)
    expect(SHOT.previews.length).toBe(1)
    await ui.unmount()
  } finally {
    letGo()
    COPIES.hold = undefined
    COPIES.history = ''
    COPIES.popups = []
    COPIES.checked = []
  }
})

test('📸: a capture the tool could not paste says to paste it; a Guardar that fails says so', { timeoutMs: 30000 }, async ($, on) => {
  SHOT.says = 'shot 800x600'
  SHOT.popupSays = 'save-failed\r\n'
  TOASTS.length = 0
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await ui.post({ isClicked: true }, { in: 'speedy:shot' })
    await w.clock.advance(200)
    expect(TOASTS).toContain('speedy-code: captura (800x600) copiada al portapapeles; pegala en el prompt con 🖼️.')
    expect(TOASTS).toContain('speedy-code: no pude guardar la captura.')
    await ui.unmount()
  } finally {
    SHOT.says = 'shot 800x600 attached'
    SHOT.popupSays = ''
  }
})

test('📸 again leaves the preview of the capture before open: each one stands until it is closed by hand, a step aside from the last', { timeoutMs: 30000 }, async ($, on) => {
  SHOT.taken.length = 0
  SHOT.previews.length = 0
  SHOT.shifts.length = 0
  SHOT.says = 'shot 800x600 attached'
  SHOT.stays = true
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await ui.post({ isClicked: true }, { in: 'speedy:shot' })
    await w.clock.advance(1500)
    await ui.post({ isClicked: true }, { in: 'speedy:shot' })
    await w.clock.advance(1500)
    expect(SHOT.previews.length).toBe(2)
    expect(SHOT.open).toBe(2)
    // The second is told one stands already: it opens a step aside, so both are seen.
    expect(SHOT.shifts).toEqual(['0', '1'])
    await ui.unmount()
  } finally {
    SHOT.stays = false
  }
})

test('🧹, left of ×, closes every popup and panel the mod has open but the explorer', { timeoutMs: 30000 }, async ($, on) => {
  SHOT.previews.length = 0
  SHOT.says = 'shot 800x600 attached'
  SHOT.stays = true
  const panes: string[] = []
  on('ui.open', (_, e) => { if (!panes.includes(e.id)) panes.push(e.id); return { value: { isPlaced: true } } })
  on('ui.close', (_, e) => { panes.splice(panes.indexOf(e.id), 1); return { value: undefined } })
  on('ui.panes', () => ({ value: panes.map(id => ({ id, title: id, isShown: true, isFocused: false, isPlaced: true })) }))
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await w.clock.advance(100)
    // Right before ×, as its own control.
    const controls = (await ui.findAll({ type: 'Client' })).map(client => String(client.key ?? ''))
    expect(controls[controls.indexOf('speedy:exit') - 1]).toBe('speedy:closeall')
    expect((await ui.find({ type: 'Text', in: 'speedy:closeall' }))?.text).toBe(' 🧹 ')
    // A capture's preview up, another pane beside the explorer and the menu of texts open.
    panes.push('otro-panel')
    const before = SHOT.open
    await ui.post({ isClicked: true }, { in: 'speedy:shot' })
    await w.clock.advance(1500)
    expect(SHOT.open).toBe(before + 1)
    await ui.post({ isClicked: true }, { in: 'speedy:texts' })
    const band = await $.ui.mount(BAND)
    expect(await band.find({ type: 'Text', text: / 📥 Historial de Textos / })).toBeDefined()
    await band.unmount()
    await ui.post({ isClicked: true }, { in: 'speedy:closeall' })
    await w.clock.advance(300)
    expect(SHOT.open).toBe(before)
    expect(panes).toEqual(['speedy-code-explorer'])
    const after = await $.ui.mount(BAND)
    expect(await after.find({ type: 'Text', text: / 📥 Historial de Textos / })).toBeUndefined()
    await after.unmount()
    await ui.unmount()
  } finally {
    SHOT.stays = false
  }
})

test('shotSaid: what the capture’s tool says, read: taken with its size, pasted or not; none; an error with its reason, or with none', () => {
  expect(shotSaid('shot 800x600 attached\r\n')).toEqual({ kind: 'shot', size: '800x600', isAttached: true })
  expect(shotSaid('shot 800x600')).toEqual({ kind: 'shot', size: '800x600', isAttached: false })
  // macOS with no size told.
  expect(shotSaid('shot  attached')).toEqual({ kind: 'shot', size: '', isAttached: true })
  expect(shotSaid('none\n')).toEqual({ kind: 'none' })
  expect(shotSaid('error no pude abrir el recorte de Windows: x')).toEqual({ kind: 'error', why: 'no pude abrir el recorte de Windows: x' })
  // Nothing said (the run cut off), or a line it does not know: an error with no reason.
  expect(shotSaid('')).toEqual({ kind: 'error', why: '' })
  expect(shotSaid('screencapture: cannot run')).toEqual({ kind: 'error', why: '' })
})

test('📸 with nothing taken (Escape) says so and shows no preview; on macOS the capture is screencapture’s', { timeoutMs: 30000 }, async ($, on) => {
  SHOT.taken.length = 0
  SHOT.says = 'none'
  TOASTS.length = 0
  SHOT.previews.length = 0
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } }, '', { on: false }, { reply: '', sent: [] }, 'mac')
  await ui.post({ isClicked: true }, { in: 'speedy:shot' })
  await w.clock.advance(200)
  expect(SHOT.taken.length).toBe(1)
  expect(SHOT.taken[0]).toMatch(/^mac \/Users\/test\/Library\/Application Support\/speedy-code\/shots\/captura_\d\d-\d\d-\d\d_\d\d-\d\d-\d\d\.png$/)
  expect(TOASTS).toContain('speedy-code: no se tomó ninguna captura.')
  expect(SHOT.previews).toEqual([])
  SHOT.says = 'shot 800x600 attached'
  SHOT.previews.length = 0
  await ui.post({ isClicked: true }, { in: 'speedy:shot' })
  await w.clock.advance(200)
  expect(TOASTS).toContain('speedy-code: captura (800x600) copiada al portapapeles y adjunta al prompt.')
  // view.py draws on macOS the popup view.ps1 draws on Windows.
  expect(SHOT.previews[0]).toMatch(/^view\.py \/Users\/test\/Library\/Application Support\/speedy-code\/shots\/(captura_\d\d-\d\d-\d\d_\d\d-\d\d-\d\d\.png) as \1$/)
  await ui.unmount()
})

test('another conversation keeps what was chosen: the narrator on, the Nerd Fonts glyphs, the voice', { timeoutMs: 30000 }, async ($, on) => {
  on('fs.list', (_, e) => ({ value: e.path.replace(/\\/g, '/').endsWith('Microsoft/Windows/Fonts') ? [{ name: 'SymbolsNerdFontMono-Regular.ttf', kind: 'file', size: 1, mtimeMs: 0, isLink: false }] : [] }))
  const w = world(on, { picks: { es: 'es-CO-GonzaloNeural', active: 'es' } })
  // The session's state as the engine holds it: a /clear or a resume goes on under another session id,
  // whose state starts empty, and no session.start fires for it.
  const held: Record<string, { value: unknown, version: number }> = {}
  const session = { id: 'first' }
  const another = (id: string) => { for (const key of Object.keys(held)) delete held[key]; session.id = id }
  on('state.get', (_, e) => ({ value: held[e.key] ?? { value: undefined, version: 0 } }))
  on('state.set', (_, e) => { held[e.key] = { value: e.value, version: 2 }; return { value: { isSet: true, version: 2 } } })
  on('session.id', () => ({ value: session.id }))
  on('command.run', (_, e) => { if (e.command === 'clear') another('second'); return { text: '' } })
  const chosen = () => [held.isEnabled?.value, held.icons?.value, (held.picks?.value as { value?: { es?: string } } | undefined)?.value?.es]
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await w.clock.advance(100)
  expect(chosen()).toEqual([true, 'nerd', 'es-CO-GonzaloNeural'])
  // A new conversation, by /clear or the footer's +.
  await $.command.run(typed('clear'))
  await w.clock.advance(100)
  expect(chosen()).toEqual([true, 'nerd', 'es-CO-GonzaloNeural'])
  // One taken up again with no command the mod sees end (/resume's own list): noticed by its id.
  another('third')
  await w.clock.advance(1000)
  expect(chosen()).toEqual([true, 'nerd', 'es-CO-GonzaloNeural'])
})

test('a reload while a capture was waited for does not leave ⏳: the session starts with no capture under way', { timeoutMs: 30000 }, async ($, on) => {
  const held = holdState(on, { isShooting: { value: true, version: 1 } })
  const w = world(on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await $.session.start({ cwd: '/p', surface: 'terminal', isInteractive: true })
  await w.clock.settle()
  expect(held.isShooting?.value).toBe(false)
})

test('while a capture is waited for 📸 shows ⏳ and another press only says so; one that could not be taken says why', { timeoutMs: 30000 }, async ($, on) => {
  SHOT.taken.length = 0
  SHOT.says = 'error no pude abrir el recorte de Windows'
  TOASTS.length = 0
  let open = () => {}
  SHOT.gate = new Promise<void>(resolve => { open = resolve })
  try {
    const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    // Its name over it, while the pointer is on it; none while the capture is marked: it would be in it.
    const shotTip = async () => (await ui.findAll({})).some(element => element.type === 'Box' && element.key === 'tip:speedy:shot')
    expect(await shotTip()).toBe(true)
    await ui.post({ isClicked: true }, { in: 'speedy:shot' })
    await w.clock.advance(100)
    expect((await ui.find({ type: 'Text', in: 'speedy:shot' }))?.text).toBe(' ⏳ ')
    expect(await shotTip()).toBe(false)
    await ui.post({ isClicked: true }, { in: 'speedy:shot' })
    await w.clock.advance(100)
    expect(SHOT.taken.length).toBe(1)
    expect(TOASTS).toContain('speedy-code: ya espero una captura: marcala en la pantalla, o Escape para dejarla.')
    open()
    await w.clock.advance(100)
    expect(TOASTS).toContain('speedy-code: no pude tomar la captura: no pude abrir el recorte de Windows')
    expect((await ui.find({ type: 'Text', in: 'speedy:shot' }))?.text).toBe(' 📸 ')
    expect(await shotTip()).toBe(true)
    await ui.unmount()
  } finally {
    open()
    SHOT.gate = undefined
    SHOT.says = 'shot 800x600 attached'
  }
})

test('on Windows a narration kept plays in the viewer’s popup, where it can be sought: a row of the 📎 menu, and the play button once the answer was read', { timeoutMs: 30000 }, async ($, on) => {
  on('fs.list', (_, e) => ({ value: /speedy-code\/audio\/[^/]+$/.test(e.path.replace(/\\/g, '/')) ? [{ name: 'Nuevo-26-11-19_20-30-00.mp3', kind: 'file', size: 1, mtimeMs: 0, isLink: false }] : [] }))
  // The narrations kept are there, as files.
  on('fs.stat', (_, e) => {
    if (!e.path.endsWith('.mp3')) throw new Error('ENOENT')
    return { value: { kind: 'file', size: 1, mtimeMs: 0, isLink: false } }
  })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, isEnabled: true })
  const viewed = () => w.ran.filter(argv => argv.some(arg => arg.endsWith('view_file.ps1'))).length
  const played = () => w.ran.filter(argv => argv.some(arg => arg.endsWith('play.ps1'))).length
  await ui.post({ isClicked: true }, { in: 'speedy:clip' })
  const band = await $.ui.mount(BAND)
  await band.post({ isClicked: true }, { in: 'speedy:clip-play:0' })
  await w.clock.advance(100)
  expect([viewed(), played()]).toEqual([1, 0])
  expect(w.spoken.at(-1)?.SPEEDY_FILE?.replace(/\\/g, '/')).toMatch(/speedy-code\/audio\/[^/]+\/Nuevo-26-11-19_20-30-00\.mp3$/)
  // While the popup plays it, the row shows ⏸, as the footer's play does; pressed, it pauses the popup by
  // its control file and shows ⏵; a play pressed in the popup itself brings ⏸ back; closed, ▶ again.
  const mark = async () => (await band.find({ type: 'Text', in: 'speedy:clip-play:0' }))?.text
  await w.clock.advance(300)
  expect(await mark()).toBe(' ▶ ')
  VIEWER.stays = true
  await band.post({ isClicked: true }, { in: 'speedy:clip-play:0' })
  await w.clock.advance(100)
  expect(await mark()).toBe(' ⏸︎ ')
  expect(w.spoken.at(-1)?.SPEEDY_CONTROL ?? '').not.toBe('')
  await band.post({ isClicked: true }, { in: 'speedy:clip-play:0' })
  expect(w.written.at(-1)?.text).toBe('pause')
  expect(await mark()).toBe(' ⏵ ')
  VIEWER.next.push('media playing')
  await w.clock.advance(200)
  expect(await mark()).toBe(' ⏸︎ ')
  // A file shown from the explorer meanwhile opens in a popup of its own: the narration goes on sounding in its.
  const tree = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 48 }, surface: 'terminal' })
  const shownSoFar = viewed()
  await openRow(tree, 'C:/datos/config.json')
  await w.clock.advance(200)
  expect(viewed()).toBe(shownSoFar + 1)
  expect(w.spoken.at(-1)?.SPEEDY_FILE).toBe('C:\\datos\\config.json')
  expect(await mark()).toBe(' ⏸︎ ')
  await tree.unmount()
  // The popup that sounds and the one that shows are two kinds: one of each at a time. A narration, a sound and a
  // video sound; anything else shows.
  expect([popupKind('C:/a/tema.MP3'), popupKind('C:/a/clip.mkv'), popupKind('C:/a/notas.json'), popupKind('C:/a/foto.png'), popupKind('C:/a/sin_extension')]).toEqual(['sound', 'sound', 'page', 'page', 'page'])
  expect(popupKind('C:/a/resumen.txt', 'C:/control.txt')).toBe('sound')
  // A TypeScript declaration is code, though `.mts` is a video's.
  expect([popupKind('C:/a/index.d.mts'), popupKind('C:/a/boda.MTS')]).toEqual(['page', 'sound'])
  VIEWER.next.push('media paused')
  await w.clock.advance(200)
  expect(await mark()).toBe(' ⏵ ')
  VIEWER.stays = false
  await w.clock.advance(300)
  expect(await mark()).toBe(' ▶ ')
  await band.unmount()
  // An answer read to its end is kept: the play button opens that file in the popup, and says nothing again.
  await answer($, 'Listo, ya funciona la voz de Elena en el pie de la pantalla.')
  await w.clock.settle()
  const kept = w.spoken.find(env => env.NARRATOR_SAVE_AS)?.NARRATOR_SAVE_AS
  expect(kept?.endsWith('.mp3')).toBe(true)
  const said = w.spoken.filter(env => env.NARRATOR_TEXT).length
  await ui.post({ isClicked: true }, { in: 'speedy:play' })
  await w.clock.advance(100)
  expect(viewed()).toBe(4)
  expect(w.spoken.at(-1)?.SPEEDY_FILE).toBe(kept)
  expect(w.spoken.filter(env => env.NARRATOR_TEXT).length).toBe(said)
  await ui.unmount()
})

test('driveOf, chainOf and driveLabel: the disk a folder is on, each folder from the disk down to it, and the disk’s name', () => {
  expect(driveOf('C:/Users/test/proyectos', ['C:/', 'D:/'], true)).toBe('C:/')
  expect(driveOf('d:/datos', ['C:/', 'D:/'], true)).toBe('D:/')
  expect(driveOf('/Volumes/USB/fotos', ['/', '/Volumes/USB'], false)).toBe('/Volumes/USB')
  expect(driveOf('/Users/test', ['/', '/Volumes/USB'], false)).toBe('/')
  expect(driveOf('E:/x', ['C:/'], true)).toBe('C:/')
  expect(driveOf('', [], true)).toBe('')
  expect(chainOf('C:/Users/test', 'C:/')).toEqual(['C:/', 'C:/Users', 'C:/Users/test'])
  expect(chainOf('C:/', 'C:/')).toEqual(['C:/'])
  expect(chainOf('/Volumes/USB/fotos', '/Volumes/USB')).toEqual(['/Volumes/USB', '/Volumes/USB/fotos'])
  expect(chainOf('E:/x', 'C:/')).toEqual(['C:/'])
  expect([driveLabel('C:/'), driveLabel('/'), driveLabel('/Volumes/USB')]).toEqual(['C:', '/', 'USB'])
  // A Mac's folder that is another machine's disk is left out; its own disks stay, and so does all when nothing is named.
  expect(withoutMounted(['/', '/Volumes/USB', '/Volumes/pc-d'], ['/Volumes/pc-d'])).toEqual(['/', '/Volumes/USB'])
  expect(withoutMounted(['/', '/Volumes/pc-d'], undefined)).toEqual(['/', '/Volumes/pc-d'])
  // Another machine's disk, reached by ssh: the machine, then its own path.
  expect(driveLabel('mac:/')).toBe('mac')
  expect(remoteOf('mac:/Users/ana')).toEqual({ host: 'mac', path: '/Users/ana' })
  // A machine with Windows has its disks under its root; a path of it is copied as Windows writes it.
  expect(remoteOf('windows:/C:/Users/ana')).toEqual({ host: 'windows', path: '/C:/Users/ana' })
  expect([thereOf('/Users/ana'), thereOf('/C:/Users/ana'), thereOf('/C:')]).toEqual(['/Users/ana', 'C:\\Users\\ana', 'C:\\'])
  expect(remoteOf('mac:\\Users\\ana')).toEqual({ host: 'mac', path: '/Users/ana' })
  expect([remoteOf('C:/Users'), remoteOf('/Users/ana'), remoteOf('notas.txt')]).toEqual([undefined, undefined, undefined])
  expect(chainOf('mac:/Users/ana', 'mac:/')).toEqual(['mac:/', 'mac:/Users', 'mac:/Users/ana'])
})

test('listingOf: folders and links first, then files, each by name whatever its case; past the most, how many are left', () => {
  const listing = listingOf([
    { name: 'zeta.txt', kind: 'file', size: 1, mtimeMs: 0, isLink: false },
    { name: 'beta', kind: 'dir', size: 0, mtimeMs: 0, isLink: false },
    { name: 'Alfa.txt', kind: 'file', size: 1, mtimeMs: 0, isLink: false },
    { name: 'Atajo', kind: 'other', size: 0, mtimeMs: 0, isLink: true },
    { name: 'Gamma', kind: 'dir', size: 0, mtimeMs: 0, isLink: false }
  ])
  expect(listing).toEqual({ entries: [{ name: 'Atajo', kind: 'link' }, { name: 'beta', kind: 'dir' }, { name: 'Gamma', kind: 'dir' }, { name: 'Alfa.txt', kind: 'file' }, { name: 'zeta.txt', kind: 'file' }], left: 0 })
  const many = Array.from({ length: 7 }, (_, i) => ({ name: `f${i}`, kind: 'file' as const, size: 1, mtimeMs: 0, isLink: false }))
  expect(listingOf(many, 5)).toEqual({ entries: many.slice(0, 5).map(f => ({ name: f.name, kind: 'file' })), left: 2 })
})

test('treeRows: the disk, then what each open folder holds under it; a folder not read yet, one that could not be read, an empty one and the entries left say so', () => {
  const rows = treeRows({
    drives: ['C:/'],
    drive: 'C:/',
    open: ['c:/', 'c:/users', 'c:/vacia', 'c:/cerrada'],
    listed: {
      'c:/': { entries: [{ name: 'Cerrada', kind: 'dir' }, { name: 'Users', kind: 'dir' }, { name: 'Vacia', kind: 'dir' }, { name: 'Leer', kind: 'dir' }, { name: 'a.txt', kind: 'file' }], left: 3 },
      'c:/users': { entries: [], left: 0 },
      'c:/cerrada': 'denied'
    },
    here: 'C:/Users',
    caseless: true,
    top: 0
  })
  expect(rows.map(row => [row.depth, row.kind, row.name, row.isOpen, row.isHere])).toEqual([
    [0, 'dir', 'C:\\', true, false],
    [1, 'dir', 'Cerrada', true, false],
    [2, 'note', '(sin acceso)', false, false],
    [1, 'dir', 'Users', true, true],
    [2, 'note', '(vacía)', false, false],
    [1, 'dir', 'Vacia', true, false],
    [2, 'note', 'leyendo…', false, false],
    [1, 'dir', 'Leer', false, false],
    [1, 'file', 'a.txt', false, false],
    [1, 'note', '… y 3 más', false, false]
  ])
  expect(rows[3]?.path).toBe('C:/Users')
})

/** The explorer's tree: one Client, which draws the rows shown and posts what a press on one asks for. */
const TREE_KEY = 'speedy:explorer-tree'
type TreeRowDrawn = { path: string, text: string, kind: string, color?: string, bold?: boolean, backgroundColor?: string, fill?: string, at?: number, menu?: string, marks?: number[][] }
type TreeMenuItem = { kind: string, icon: string, text: string, color: string, isIdle?: boolean }
type TreeDrawn = { width: number, room: number, rows: TreeRowDrawn[], menus: Record<string, { width: number, items: TreeMenuItem[] }>, more: string, isHeld?: true, pick?: { path: string, turn: number } }
type Finds = { find: (query: { key?: string }) => Promise<{ props?: Record<string, any> } | undefined> }
type Posts = { post: (message: Record<string, string | boolean>, target: { in: string }) => Promise<unknown> }

/** The path's row: one Client, which draws each folder down to the row selected and posts the one pressed. */
const CRUMBS_KEY = 'speedy:explorer-crumbs'
type CrumbDrawn = { text: string, width: number, at: number, path?: string }

/** The explorer's one field, as it is drawn now: its key changes each time it is emptied. */
async function fieldOf (ui: { find: (query: { type?: string }) => Promise<{ key?: string, props?: Record<string, any> } | undefined> }) {
  return ui.find({ type: 'Input' })
}

/** Text typed in the explorer's field, and Enter. */
async function typeField (ui: { find: (query: { type?: string }) => Promise<{ key?: string } | undefined>, input: (target: { key: string, text: string, kind: 'submit' }) => Promise<unknown> }, text: string) {
  await ui.input({ key: String((await fieldOf(ui))?.key), text, kind: 'submit' })
}

/** The name of a header control, hidden until the pointer is on it (⚙ → Ver labels). */
const HEADER_TIP = /^ (Colapsar|Abrir con Explorer|Abrir con Finder|Buscar|Y \(&&\)|O \(\|\|\)|Pausar|Seguir|Limpiar Filtro) $/

/** What the tree's Client is given to draw: its rows, its menus. */
async function treeProps (ui: Finds) {
  return (await ui.find({ key: TREE_KEY }))?.props?.props as TreeDrawn | undefined
}

/** A row of the tree as it is given to draw, by its path. */
async function rowLook (ui: Finds, path: string) {
  return (await treeProps(ui))?.rows.find(row => row.path === path)
}

/** A press on a folder's ▸ or ▾, as the tree posts it: the folder opens or closes. */
async function toggle (ui: Posts, path: string) {
  await ui.post({ toggle: path }, { in: TREE_KEY })
}

/** A double click on a row's name, its two clicks at once: a file opens in the viewer, a folder opens or closes. */
async function openRow (ui: Posts, path: string, isFolder = false) {
  await ui.post({ pick: path, isFolder }, { in: TREE_KEY })
  await ui.post({ pick: path, isFolder }, { in: TREE_KEY })
}

/** A path gone to by the explorer's field, which clears the filter: one typed next searches there. */
async function goTo (ui: Parameters<typeof typeField>[0], path: string) {
  await typeField(ui, path)
}

/** A tool pressed in a row's menu, as the tree posts it. */
async function menuAct (ui: Posts, kind: string, path: string) {
  await ui.post({ act: kind, path }, { in: TREE_KEY })
}

/**
 * The explorer's rows as a pane draws them, in order: its Texts, and the tree's rows, which its Client is
 * given (each one's text and its look).
 */
async function explorerRows (ui: { findAll: (query: { type?: string }) => Promise<Array<{ type?: string; key?: string; text?: string; props?: Record<string, any> }>> }) {
  return (await ui.findAll({})).flatMap(element => {
    // The scroll bar at the tree's right is no row: it is read apart, by explorerBar.
    if (element.type === 'Text' && /^[│█]$/.test(element.text ?? '')) return []
    // Nor is the field's mark, nor a header control's name, hidden until the pointer is on it.
    if (element.type === 'Text' && (/^ ?🔎 ?$/.test(element.text ?? '') || HEADER_TIP.test(element.text ?? ''))) return []
    // The path's row, as its Client is given it: each folder down to the row selected.
    if (element.type === 'Client' && element.key === CRUMBS_KEY) return [{ text: ((element.props?.props?.parts ?? []) as CrumbDrawn[]).map(part => part.text).join(''), look: {} as Record<string, any> }]
    if (element.type === 'Text') return (element.text ?? '').trim() ? [{ text: element.text ?? '', look: element.props ?? {} }] : []
    if (element.type === 'Client' && element.key === TREE_KEY) return ((element.props?.props as TreeDrawn | undefined)?.rows ?? []).map(row => ({ text: row.text, look: row as Record<string, any> }))
    return []
  })
}

/** The explorer's scroll bar, top to bottom, as scrollbar.tsx draws it from its props: `█` its thumb, `│` its track; empty when the tree fits. */
async function explorerBar (ui: { find: (query: { key?: string }) => Promise<{ props?: Record<string, any> } | undefined> }) {
  const bar = (await ui.find({ key: 'speedy:explorer-bar' }))?.props?.props as { total: number, top: number, room: number } | undefined
  if (!bar) return ''
  const thumb = scrollThumb(bar.total, bar.top, bar.room)
  return Array.from({ length: bar.room }, (_, index) => index >= thumb.start && index < thumb.start + thumb.size ? '█' : '│').join('')
}

test('the footer’s folder opens the explorer beside the chat: the disks above, the tree open down to the session’s folder; a folder opens and closes, a disk shows its own, and the folder clicked again closes it', { timeoutMs: 30000 }, async ($, on) => {
  const panes: string[] = []
  const closed: string[] = []
  // The panes opened asking for the keys.
  const keysWanted: string[] = []
  on('ui.open', (_, e) => { if (!panes.includes(e.id)) panes.push(e.id); if (e.focus) keysWanted.push(e.id); return { value: { isPlaced: true } } })
  on('ui.close', (_, e) => { closed.push(e.id); panes.splice(panes.indexOf(e.id), 1); return { value: undefined } })
  on('ui.panes', () => ({ value: panes.map(id => ({ id, title: id, isShown: true, isFocused: false, isPlaced: true })) }))
  const copies: string[] = []
  on('ui.copy', (_, e) => { copies.push(e.text); return { value: { isCopied: true } } })
  // The prompt, as the person left it: what is inserted lands at its end.
  const prompt = { text: 'mirá este', fills: [] as string[] }
  on('prompt.read', () => ({ value: { text: prompt.text, cursor: prompt.text.length } }))
  on('prompt.fill', (_, e) => { prompt.fills.push(e.text); prompt.text += e.text; return { isFilled: true } })
  on('session.cwd', () => ({ value: 'C:\\Users\\test\\proyectos' }))
  // Paths as Windows takes them: whatever their case.
  const known = (path: string) => {
    const key = asWritten(path).toLowerCase()
    if (/^[cd]:\/$/.test(key) || Object.keys(TREE).some(folder => folder.toLowerCase() === key)) return 'dir'
    const at = key.lastIndexOf('/')
    // A disk's own entry is under `C:/`, with its slash.
    const parent = /^[a-z]:$/.test(key.slice(0, at)) ? key.slice(0, at + 1) : key.slice(0, at)
    const folder = Object.entries(TREE).find(([name]) => name.toLowerCase() === parent)?.[1]
    const entry = folder?.find(one => one.name.toLowerCase() === key.slice(at + 1))
    return entry ? (entry.kind === 'dir' ? 'dir' : 'file') : undefined
  }
  on('fs.stat', (_, e) => {
    const kind = known(e.path)
    if (!kind) throw new Error('ENOENT')
    return { value: { kind, size: 0, mtimeMs: 0, isLink: false } }
  })
  const TREE: Record<string, Array<{ name: string, kind: 'file' | 'dir' | 'other', isLink?: boolean }>> = {
    'C:/': [{ name: 'Windows', kind: 'dir' }, { name: 'setup.exe', kind: 'file' }, { name: 'Users', kind: 'dir' }, { name: 'Documents and Settings', kind: 'other', isLink: true }],
    'C:/Users': [{ name: 'test', kind: 'dir' }, { name: 'Public', kind: 'dir' }],
    'C:/Users/test': [{ name: 'proyectos', kind: 'dir' }],
    'C:/Users/test/proyectos': [{ name: 'facturas', kind: 'dir' }, { name: 'notas.txt', kind: 'file' }],
    'C:/Windows': [{ name: 'System32', kind: 'dir' }],
    'D:/': [{ name: 'fotos', kind: 'dir' }],
    'D:/fotos': [{ name: 'viaje.jpg', kind: 'file' }]
  }
  on('fs.list', (_, e) => {
    const wanted = asWritten(e.path ?? '').toLowerCase()
    const entries = Object.entries(TREE).find(([name]) => name.toLowerCase() === wanted)?.[1]
    if (!entries) throw new Error('EPERM')
    return { value: entries.map(entry => ({ size: 0, mtimeMs: 0, isLink: false, ...entry })) }
  })
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
  await w.clock.advance(100)
  await ui.unmount()
  const footer = await $.ui.mount({ ...FOOTER, viewport: { columns: 200, rows: 30 } })
  // Open from the start: the folder closes it, and pressed again opens it.
  expect(panes).toEqual(['speedy-code-explorer'])
  await footer.post({ isClicked: true }, { in: 'speedy:place' })
  expect(panes).toEqual([])
  await footer.post({ isClicked: true }, { in: 'speedy:place' })
  await w.clock.advance(100)
  expect(panes).toEqual(['speedy-code-explorer'])
  // A short body shows the rows around the session's folder, under the disks and the field for a path, which stay.
  const short = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 48, scroll: { offset: 0, bodyRows: 8 } }, surface: 'terminal' })
  // A row's tools are its menu, which the tree's Client draws when asked: a folder's seven, each with what it
  // does and its color; 📥 is grey, and says why, until 📋 took something.
  const menus = (await treeProps(short))?.menus
  expect(menus?.dir?.items.map(item => item.text.trimEnd())).toEqual(['Crear carpeta', 'Copiar carpeta', 'Pegar: primero copiá algo', 'Copiar path', 'Renombrar carpeta', 'Borrar carpeta', 'Cambiar espacio de trabajo', 'Info de la carpeta'])
  expect(menus?.dir?.items.map(item => item.color)).toEqual(['#ffd43b', '#74c0fc', '#ffa94d', '#63e6be', '#b197fc', '#ff8787', '#51cf66', '#a5d8ff'])
  expect(menus?.dir?.items.filter(item => item.isIdle).map(item => item.kind)).toEqual(['paste'])
  // Every text of a menu is filled to the longest, so its lines are one width; each icon is on two cells.
  expect(new Set(menus?.dir?.items.map(item => cells(item.text))).size).toBe(1)
  expect(menus?.dir?.width).toBe(cells('Cambiar espacio de trabajo'))
  expect(menus?.dir?.items.map(item => cells(item.icon))).toEqual([2, 2, 2, 2, 2, 2, 2, 2])
  // A file's row has the six that are a file's: 📂 opens it, as a double click does; no 📁, no 📥, no 📍. ℹ,
  // the last of every menu, is its Info.
  expect(menus?.file?.items.map(item => item.text.trimEnd())).toEqual(['Abrir archivo', 'Copiar archivo', 'Copiar path', 'Renombrar archivo', 'Borrar archivo', 'Info del archivo'])
  // A disk's root has a folder's, to paste into it and to copy its path: 📋, ✏ and 🗑 are grey there, and say why.
  expect(menus?.disk?.items.filter(item => item.isIdle).map(item => item.text.trimEnd())).toEqual(['Copiar: no se hace con un disco', 'Pegar: primero copiá algo', 'Renombrar: no se hace con un disco', 'Borrar: no se hace con un disco'])
  expect(menus?.disk?.items.at(-1)?.text.trimEnd()).toBe('Info del disco')
  expect(menus?.fardir?.items.map(item => item.kind).at(-1)).toBe('info')
  expect([toolTip('copy', false), toolTip('rename', false), toolTip('trash', false)]).toEqual(['Copiar archivo', 'Renombrar archivo', 'Borrar archivo'])
  expect([toolTip('paste', true), toolTip('paste', true, false, 'dir'), toolTip('paste', true, false, 'file')]).toEqual(['Pegar', 'Pegar carpeta', 'Pegar archivo'])
  // The first name free for what is pasted where its own is taken.
  expect([freeName('notas.txt', false, new Set(['notas.txt', 'notas (2).txt'])), freeName('.gitignore', false, new Set()), freeName('v1.2', true, new Set())]).toEqual(['notas (3).txt', '.gitignore (2)', 'v1.2 (2)'])
  expect(toolTip('trash', true, true)).toBe('no se hace con un disco')
  expect(toolTip('mkdir', true, true)).toBe('Crear carpeta')
  expect((await explorerRows(short)).map(row => row.text.replace(/ {2,}$/, ''))).toEqual([' C: › Users › test › proyectos', ' C: ', ' D: ', '─'.repeat(48), '    ▸ Public', '    ▾ test', '      ▾ proyectos ●', '        ▸ facturas'])
  expect((await fieldOf(short))?.key).toBe('explorer-field:0')
  expect((await fieldOf(short))?.props).toMatchObject({ placeholder: 'filtrar *.pdf o pegar una ruta' })
  // The tree is taller than its four rows: a scroll bar at its right, its thumb where the window is in the tree.
  expect(await explorerBar(short)).toBe('│██│')
  // An empty cell parts the bar from the tree's tools: it is two cells wide.
  expect((await short.find({ key: 'speedy:explorer-bar' }))?.props?.width).toBe(2)
  // Held by its thumb and moved, the bar takes the tree with it: down to its last rows, and past the bar's
  // top back to its first; let go, a move does nothing.
  const shortRows = async () => (await explorerRows(short)).map(row => row.text.replace(/ +$/, '')).slice(4)
  await short.pointer({ type: 'down', x: 0, y: 1, button: 'left', in: 'speedy:explorer-bar' })
  await short.pointer({ type: 'move', x: 0, y: 3, button: 'left', in: 'speedy:explorer-bar' })
  expect(await explorerBar(short)).toBe('││██')
  expect(await shortRows()).toEqual(['        ▸ facturas', '          notas.txt', '  ▸ Windows', '    setup.exe'])
  // The tree moves so many times a second: rows asked for within the pace wait for it, and only the last is set.
  await short.pointer({ type: 'move', x: 0, y: 2, button: 'left', in: 'speedy:explorer-bar' })
  await short.pointer({ type: 'move', x: 0, y: -5, button: 'left', in: 'speedy:explorer-bar' })
  expect(await explorerBar(short)).toBe('││██')
  await w.clock.advance(50)
  expect(await explorerBar(short)).toBe('██││')
  expect((await shortRows())[0]).toBe('▾ C:\\')
  await short.pointer({ type: 'up', x: 0, y: -5, button: 'left', in: 'speedy:explorer-bar' })
  await w.clock.advance(50)
  await short.pointer({ type: 'move', x: 0, y: 3, in: 'speedy:explorer-bar' })
  expect(await explorerBar(short)).toBe('██││')
  // A press on the track brings the thumb's middle there.
  await short.pointer({ type: 'down', x: 0, y: 3, button: 'left', in: 'speedy:explorer-bar' })
  expect(await explorerBar(short)).toBe('││██')
  await short.pointer({ type: 'up', x: 0, y: 3, button: 'left', in: 'speedy:explorer-bar' })
  // What the bar's Client draws, top to bottom: its thumb where the pointer holds it, else where the tree is.
  const barDrawn = async () => (await short.findAll({ type: 'Text', in: 'speedy:explorer-bar' })).map(one => one.props?.color === '#74c0fc' ? '█' : '│').join('')
  expect(await barDrawn()).toBe('││██')
  // A release that never comes, the button let go outside the window: the thumb stays where it was held while
  // the tree goes elsewhere, until the next move with no button, which lets go of it.
  await short.pointer({ type: 'down', x: 0, y: 2, button: 'left', in: 'speedy:explorer-bar' })
  await short.pointer({ type: 'move', x: 0, y: 0, button: 'left', in: 'speedy:explorer-bar' })
  await w.clock.advance(50)
  expect(await explorerBar(short)).toBe('██││')
  await short.post({ scrollTo: 6 }, { in: 'speedy:explorer-bar' })
  await w.clock.advance(50)
  expect(await explorerBar(short)).toBe('││██')
  expect(await barDrawn()).toBe('██││')
  await short.pointer({ type: 'move', x: 0, y: 1, in: 'speedy:explorer-bar' })
  expect(await barDrawn()).toBe('││██')
  // The room made shorter while the thumb is held, as the terminal resized does: the thumb keeps within the bar.
  await short.pointer({ type: 'down', x: 0, y: 3, button: 'left', in: 'speedy:explorer-bar' })
  await short.redraw({ ...PANE.props, title: 'Explorador', bodyColumns: 48, scroll: { offset: 0, bodyRows: 6 } })
  expect(await barDrawn()).toBe('│█')
  await short.pointer({ type: 'up', x: 0, y: 1, button: 'left', in: 'speedy:explorer-bar' })
  await short.unmount()
  const pane = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 48 }, surface: 'terminal' })
  // The rows' texts, without each file's 📋 🔗 🗑.
  // A file's name is filled with spaces up to its tools: the rows are read without that fill.
  const texts = async () => (await explorerRows(pane)).map(row => row.text.replace(/ {2,}$/, ''))
  expect(await texts()).toEqual([
    ' C: › Users › test › proyectos', ' C: ', ' D: ', '─'.repeat(48),
    '▾ C:\\',
    '  ↪ Documents and Settings',
    '  ▾ Users',
    '    ▸ Public',
    '    ▾ test',
    '      ▾ proyectos ●',
    '        ▸ facturas',
    '          notas.txt',
    '  ▸ Windows',
    '    setup.exe'
  ])
  // The tree fits its room: the bar's column stays, its track alone, so the rows are as wide as when it does not.
  expect(await explorerBar(pane)).toBe('│'.repeat(26))
  expect((await treeProps(pane))?.width).toBe(46)
  // Under the disks, the path: each folder from the disk down to the session's, the last one in bold.
  const crumbs = async () => (await pane.find({ key: CRUMBS_KEY }))?.props?.props as { width: number, parts: CrumbDrawn[] } | undefined
  expect((await crumbs())?.parts.filter(part => part.path).map(part => [part.text, part.path, part.at])).toEqual([['C:', 'C:/', 1], ['Users', 'C:/Users', 6], ['test', 'C:/Users/test', 14], ['proyectos', 'C:/Users/test/proyectos', 21]])
  expect((await pane.findAll({ type: 'Text', in: CRUMBS_KEY })).find(one => one.text === 'proyectos')?.props).toMatchObject({ bold: true })
  // A row selected is the path shown; let go of, the session's folder is again.
  const crumbText = async () => ((await crumbs())?.parts ?? []).map(part => part.text).join('')
  await pane.pointer({ type: 'down', x: 8, y: 9, button: 'left', in: TREE_KEY })
  expect(await crumbText()).toBe(' C: › setup.exe')
  await pane.pointer({ type: 'down', x: 8, y: 20, button: 'left', in: TREE_KEY })
  expect(await crumbText()).toBe(' C: › Users › test › proyectos')
  // A folder of the path pressed: the tree goes to it, and marks it.
  await pane.pointer({ type: 'down', x: 7, y: 0, button: 'left', in: CRUMBS_KEY })
  expect((await rowLook(pane, 'C:/Users'))?.backgroundColor).toBe('#ffd43b')
  expect(await crumbText()).toBe(' C: › Users')
  // A press between two folders does nothing.
  await pane.pointer({ type: 'down', x: 4, y: 0, button: 'left', in: CRUMBS_KEY })
  expect(await crumbText()).toBe(' C: › Users')
  await pane.pointer({ type: 'down', x: 8, y: 20, button: 'left', in: TREE_KEY })
  expect((await rowLook(pane, 'C:/Users'))?.backgroundColor).toBeUndefined()
  // A folder closed opens, read then; pressed again, it closes.
  await toggle(pane, 'C:/Windows')
  expect((await texts()).slice(-3)).toEqual(['  ▾ Windows', '    ▸ System32', '    setup.exe'])
  await toggle(pane, 'C:/Windows')
  expect((await texts()).slice(-2)).toEqual(['  ▸ Windows', '    setup.exe'])
  // A folder closed and opened again is read afresh, and so is every folder still open under it: what came
  // and went on the disk meanwhile shows.
  await toggle(pane, 'C:/Users')
  TREE['C:/Users']?.push({ name: 'Invitado', kind: 'dir' })
  TREE['C:/Users/test/proyectos']?.push({ name: 'nuevo.txt', kind: 'file' })
  await toggle(pane, 'C:/Users')
  expect((await texts()).slice(6, 12)).toEqual(['  ▾ Users', '    ▸ Invitado', '    ▸ Public', '    ▾ test', '      ▾ proyectos ●', '        ▸ facturas'])
  expect((await texts()).slice(12, 14)).toEqual(['          notas.txt', '          nuevo.txt'])
  TREE['C:/Users']?.pop()
  TREE['C:/Users/test/proyectos']?.pop()
  await toggle(pane, 'C:/Users')
  await toggle(pane, 'C:/Users')
  // One that cannot be read says so.
  await toggle(pane, 'C:/Users/test/proyectos/facturas')
  expect(await texts()).toContain('          (sin acceso)')
  // Another disk shows its own tree, and the first keeps what was open.
  await pane.press({ key: 'explorer-drive:D:/' })
  expect((await texts()).slice(4)).toEqual(['▾ D:\\', '  ▸ fotos'])
  await pane.press({ key: 'explorer-drive:C:/' })
  expect(await texts()).toContain('      ▾ proyectos ●')
  // The system's file manager is a press away, ↗, named by the system's own: Explorer here, Finder on a Mac.
  expect([systemTip(true), systemTip(false)]).toEqual(['Abrir con Explorer', 'Abrir con Finder'])
  // It opens the folder the path's row shows: the row selected, here the folder opened last.
  await pane.post({ isClicked: true }, { in: 'speedy:explorer-system:' })
  await w.clock.advance(100)
  expect(w.opened).toEqual(['folder C:\\Users\\test\\proyectos\\facturas'])
  // A file selected, by one click and no more: the folder it is in.
  await w.clock.advance(600)
  await pane.post({ pick: 'C:/setup.exe', isFolder: false }, { in: TREE_KEY })
  await w.clock.advance(600)
  await pane.post({ isClicked: true }, { in: 'speedy:explorer-system:' })
  await w.clock.advance(100)
  expect(w.opened.at(-1)).toBe('folder C:\\')
  // None selected: the session's folder.
  await pane.post({ drop: true }, { in: TREE_KEY })
  await pane.post({ isClicked: true }, { in: 'speedy:explorer-system:' })
  await w.clock.advance(100)
  expect(w.opened.at(-1)).toBe('folder C:\\Users\\test\\proyectos')
  expect(w.opened.length).toBe(3)
  // The path shown is the row selected, else the session's folder, where it is on the disk shown; else the disk.
  const where = { drives: ['C:/', 'D:/'], drive: 'C:/', open: [], listed: {}, here: 'C:/Users/ana', caseless: true, top: 0 }
  expect([shownPath(where), shownPath({ ...where, picked: 'C:/Windows' }), shownPath({ ...where, drive: 'D:/', picked: 'C:/Windows' })]).toEqual(['C:/Users/ana', 'C:/Windows', 'D:/'])
  // A text file pressed opens in the viewer, in the middle of the screen; a file it does not show is not a button.
  // Its Copiar says what it took: the text goes into the prompt too, on a line of its own.
  VIEWER.says = 'copied aG9sYSDDsQ==\r\n'
  VIEWER.stays = true
  await openRow(pane, 'C:/Users/test/proyectos/notas.txt')
  // The name pressed is green until the popup is up, however long it takes, and stays green while the popup
  // shows it, as the file being looked at, until another press.
  const viewLook = async () => rowLook(pane, 'C:/Users/test/proyectos/notas.txt')
  await w.clock.advance(100)
  expect(await viewLook()).toMatchObject({ backgroundColor: '#51cf66' })
  VIEWER.isLate = true
  await openRow(pane, 'C:/Users/test/proyectos/notas.txt')
  expect(await viewLook()).toMatchObject({ backgroundColor: '#51cf66' })
  await w.clock.advance(3000)
  expect(await viewLook()).toMatchObject({ backgroundColor: '#51cf66' })
  VIEWER.isLate = false
  await w.clock.advance(200)
  expect(await viewLook()).toMatchObject({ backgroundColor: '#51cf66' })
  await toggle(pane, 'C:/Windows')
  expect((await viewLook())?.backgroundColor).toBeUndefined()
  await toggle(pane, 'C:/Windows')
  await w.clock.advance(100)
  expect(prompt.fills.at(-1)).toBe('\nhola ñ\n')
  VIEWER.says = ''
  await w.clock.advance(100)
  const viewer = w.ran.filter(argv => argv.some(arg => arg.endsWith('view_file.ps1')))
  expect(viewer.length).toBe(2)
  // The popup closed, the file is no more marked, and the folder it is in is the row selected.
  await openRow(pane, 'C:/Users/test/proyectos/notas.txt')
  await w.clock.advance(200)
  expect(await viewLook()).toMatchObject({ backgroundColor: '#51cf66' })
  VIEWER.stays = false
  await w.clock.advance(300)
  expect((await viewLook())?.backgroundColor).toBeUndefined()
  expect((await treeProps(pane))?.pick?.path).toBe('C:/Users/test/proyectos')
  VIEWER.stays = true
  // Windows PowerShell by its path: `powershell` on the PATH may be a shim to PowerShell 7.
  expect(viewer[0]?.[0]?.endsWith('\\System32\\WindowsPowerShell\\v1.0\\powershell.exe')).toBe(true)
  expect(w.spoken.at(-1)?.SPEEDY_FILE).toBe('C:\\Users\\test\\proyectos\\notas.txt')
  // A file of this machine has the popup's arrows to the others of its kind in its folder (SPEEDY_SIBLINGS):
  // the one an arrow shows, said as `viewing` and its path, is then the one marked yellow.
  expect(w.spoken.at(-1)?.SPEEDY_SIBLINGS).toBe('1')
  // A folder's own arrows: no title, no opener's list.
  expect(w.spoken.at(-1)?.SPEEDY_TITLE).toBeUndefined()
  expect(w.spoken.at(-1)?.SPEEDY_STEPS).toBeUndefined()
  // With no filter, the arrows go to all the folder holds: no names are given.
  expect(w.spoken.at(-1)?.SPEEDY_AMONG).toBeUndefined()
  VIEWER.later = `viewing ${btoa('C:\\setup.exe')}\r\n`
  await openRow(pane, 'C:/Users/test/proyectos/notas.txt')
  await w.clock.advance(100)
  expect(await viewLook()).toMatchObject({ backgroundColor: '#51cf66' })
  await w.clock.advance(400)
  expect((await rowLook(pane, 'C:/setup.exe'))?.backgroundColor).toBe('#51cf66')
  expect((await viewLook())?.backgroundColor).toBeUndefined()
  // A video made again took the place of the one that could not play, in its folder (`replaced`, the old path
  // and the new one): the folder is read again, and the new one is the one marked.
  const folderBefore = [...(TREE['C:/Users/test/proyectos'] ?? [])]
  VIEWER.later = `replaced ${btoa('C:\\Users\\test\\proyectos\\notas.txt')} ${btoa('C:\\Users\\test\\proyectos\\notas.mp4')}\r\n`
  await openRow(pane, 'C:/Users/test/proyectos/notas.txt')
  TREE['C:/Users/test/proyectos'] = folderBefore.map(entry => entry.name === 'notas.txt' ? { ...entry, name: 'notas.mp4' } : entry)
  await w.clock.advance(600)
  expect((await rowLook(pane, 'C:/Users/test/proyectos/notas.mp4'))?.backgroundColor).toBe('#51cf66')
  expect(await rowLook(pane, 'C:/Users/test/proyectos/notas.txt')).toBeUndefined()
  // And back, for what follows.
  VIEWER.later = `replaced ${btoa('C:\\Users\\test\\proyectos\\notas.mp4')} ${btoa('C:\\Users\\test\\proyectos\\notas.txt')}\r\n`
  await openRow(pane, 'C:/Users/test/proyectos/notas.mp4')
  TREE['C:/Users/test/proyectos'] = folderBefore
  await w.clock.advance(600)
  expect(await viewLook()).toMatchObject({ backgroundColor: '#51cf66' })
  // An arrow to a file of another kind (`next` and its path): a popup of that kind shows it, with the arrows of
  // its folder too, and the one before closes once that one is up. That file is the one marked.
  VIEWER.later = `next ${btoa('C:\\setup.exe')}\r\n`
  await openRow(pane, 'C:/Users/test/proyectos/notas.txt')
  await w.clock.advance(200)
  VIEWER.later = ''
  // Up: notas.txt's, and the video's pressed before, which a popup of another kind leaves.
  expect(VIEWER.open).toBe(2)
  await w.clock.advance(500)
  expect(w.spoken.at(-1)).toMatchObject({ SPEEDY_FILE: 'C:\\setup.exe', SPEEDY_SIBLINGS: '1' })
  expect(VIEWER.open).toBe(2)
  expect((await rowLook(pane, 'C:/setup.exe'))?.backgroundColor).toBe('#51cf66')
  expect((await viewLook())?.backgroundColor).toBeUndefined()
  // That one closed: the press is over, and the folder of the file it showed is the row selected.
  VIEWER.stays = false
  await w.clock.advance(300)
  expect(VIEWER.open).toBe(0)
  expect((await rowLook(pane, 'C:/setup.exe'))?.backgroundColor).toBeUndefined()
  expect((await treeProps(pane))?.pick?.path).toBe('C:/')
  VIEWER.stays = true
  await openRow(pane, 'C:/Users/test/proyectos/notas.txt')
  await w.clock.advance(600)
  VIEWER.later = ''
  VIEWER.stays = false
  await w.clock.advance(300)
  // Every file is a row that opens in the viewer, the ones it does not draw too: it describes them.
  expect(await rowLook(pane, 'C:/setup.exe')).toMatchObject({ kind: 'file', menu: 'file', color: '#ffd43b', fill: '#ffd43b' })
  expect(await rowLook(pane, 'C:/Windows')).toMatchObject({ kind: 'dir', menu: 'dir', color: '#74c0fc', fill: '#74c0fc', at: 2 })
  expect(await rowLook(pane, 'C:/')).toMatchObject({ kind: 'dir', menu: 'disk', at: 0 })
  // The whole tree is one Client and the scroll bar another: no Client for each row, none for each tool.
  expect((await pane.findAll({ type: 'Client' })).map(one => one.key)).toEqual([CRUMBS_KEY, 'speedy:explorer-collapse:', 'speedy:explorer-system:', 'speedy:explorer-field-mark', 'speedy:explorer-search:', 'speedy:explorer-and:', 'speedy:explorer-or:', TREE_KEY, 'speedy:explorer-bar'])
  // The field's line. Its magnifier is yellow, and the field is as wide as the rest of the line, so a press
  // anywhere on it gives the field the keys. A press on the magnifier asks them for the field: of the pane, and
  // where the pane has not got them, the pane asks the prompt for them first. A prompt with text keeps its keys:
  // then a toast says where to press. A pane of the test kit never holds the keys, so here it ends in the toast.
  expect((await pane.find({ key: 'speedy:explorer-field-mark' }))?.props?.props).toMatchObject({ color: '#ffd43b' })
  expect((await pane.findAll({ type: 'Box' })).some(box => box.props?.flexDirection === 'column' && box.props?.width === 45)).toBe(true)
  expect(keysWanted.length).toBe(0)
  await pane.post({ isClicked: true }, { in: 'speedy:explorer-field-mark' })
  expect(keysWanted).toEqual(['speedy-code-explorer'])
  expect(TOASTS.at(-1)).toBe('speedy-code: con texto en el prompt, hacé clic sobre el campo para escribir ahí.')
  // What the tree's Client draws, a Text for each row. Under the pointer a file's fills yellow and a folder's
  // blue, each row by itself, the row's `fill`: the test kit does not report a hover inside a Client's drawing.
  const rowAt = async (path: string) => (await treeProps(pane))?.rows.findIndex(row => row.path === path) ?? -1
  const drawn = async (path: string) => (await pane.findAll({ type: 'Text', in: TREE_KEY }))[await rowAt(path)]
  const press = async (path: string, x: number, how: { button?: 'left' | 'right', ctrl?: true } = {}) => pane.pointer({ type: 'down', x, y: await rowAt(path), button: how.button ?? 'left', ...(how.ctrl ? { ctrl: true } : {}), in: TREE_KEY })
  const menuTexts = async () => (await pane.findAll({ type: 'Text', in: TREE_KEY })).map(one => one.text ?? '').filter(text => /^(Abrir|Crear|Copiar|Pegar|Renombrar|Borrar|Cambiar|Info)/.test(text)).map(text => text.trimEnd())
  const viewers = () => w.ran.filter(argv => argv.some(arg => arg.endsWith('view_file.ps1'))).length
  // A click selects a file: its row stays filled, with ⋯ at its end, and nothing opens.
  const opened = viewers()
  await press('C:/setup.exe', 8)
  expect((await drawn('C:/setup.exe'))?.props).toMatchObject({ backgroundColor: '#ffd43b', color: '#1a1a1a', bold: true })
  expect(await pane.find({ type: 'Text', text: ' ⋯ ', in: TREE_KEY })).toBeDefined()
  await w.clock.advance(100)
  expect(viewers()).toBe(opened)
  // A second click too late is one more click: nothing opens. Two in time are a double click: the viewer opens.
  await w.clock.advance(600)
  await press('C:/setup.exe', 8)
  await w.clock.advance(100)
  expect(viewers()).toBe(opened)
  await w.clock.advance(600)
  await press('C:/setup.exe', 8)
  await press('C:/setup.exe', 8)
  await w.clock.advance(100)
  expect(viewers()).toBe(opened + 1)
  expect(w.spoken.at(-1)?.SPEEDY_FILE).toBe('C:\\setup.exe')
  // A click on a folder's name selects it and leaves it as it is; another row selected lets go of the first.
  await w.clock.advance(600)
  await press('C:/Windows', 8)
  expect((await drawn('C:/Windows'))?.props).toMatchObject({ backgroundColor: '#74c0fc', bold: true })
  expect((await drawn('C:/setup.exe'))?.props?.backgroundColor).toBeUndefined()
  expect(await texts()).toContain('  ▸ Windows')
  // A double click on its name opens it, and one more closes it; its ▸ or ▾ does it with one click.
  await w.clock.advance(600)
  await press('C:/Windows', 8)
  await press('C:/Windows', 8)
  expect(await texts()).toContain('  ▾ Windows')
  await w.clock.advance(600)
  await press('C:/Windows', 2)
  expect(await texts()).toContain('  ▸ Windows')
  await press('C:/Windows', 3)
  expect(await texts()).toContain('  ▾ Windows')
  await press('C:/Windows', 2)
  expect(await texts()).toContain('  ▸ Windows')
  // The right button on a row selects it and opens its menu under it, inside the tree: the tools one under
  // the other, each with what it does. A press on one does it, and the menu closes.
  expect(await menuTexts()).toEqual([])
  await press('C:/Windows', 10, { button: 'right' })
  expect(await menuTexts()).toEqual(['Crear carpeta', 'Copiar carpeta', 'Pegar: primero copiá algo', 'Copiar path', 'Renombrar carpeta', 'Borrar carpeta', 'Cambiar espacio de trabajo', 'Info de la carpeta'])
  const menu = async () => (await pane.find({ key: 'menu', in: TREE_KEY }))?.props
  expect(await menu()).toMatchObject({ position: 'absolute', top: (await rowAt('C:/Windows')) + 1, left: 10, height: 10 })
  DIALOG.asked = []
  DIALOG.answer = 'cancel'
  await pane.pointer({ type: 'down', x: 14, y: (await rowAt('C:/Windows')) + 2, button: 'left', in: TREE_KEY })
  await w.clock.advance(100)
  expect(DIALOG.asked).toEqual(['mkdir dir'])
  expect(await menu()).toBeUndefined()
  // The row is green for a second, as a sign the tool was taken; then it is the row selected again.
  expect((await drawn('C:/Windows'))?.props).toMatchObject({ backgroundColor: '#51cf66' })
  await w.clock.advance(1000)
  expect((await drawn('C:/Windows'))?.props).toMatchObject({ backgroundColor: '#74c0fc' })
  // Ctrl with a click opens it too, and so does ⋯ at the end of the row selected, from the tree's right edge.
  await press('C:/setup.exe', 6, { ctrl: true })
  expect(await menuTexts()).toEqual(['Abrir archivo', 'Copiar archivo', 'Copiar path', 'Renombrar archivo', 'Borrar archivo', 'Info del archivo'])
  // A press outside the menu closes it and does nothing else: the row under it is not selected.
  await press('C:/Users', 8)
  expect(await menu()).toBeUndefined()
  expect((await drawn('C:/setup.exe'))?.props).toMatchObject({ backgroundColor: '#ffd43b' })
  expect((await drawn('C:/Users'))?.props?.backgroundColor).toBeUndefined()
  const width = (await treeProps(pane))?.width ?? 0
  await press('C:/setup.exe', width - 1)
  expect(await menuTexts()).toEqual(['Abrir archivo', 'Copiar archivo', 'Copiar path', 'Renombrar archivo', 'Borrar archivo', 'Info del archivo'])
  // Asked at ⋯, the menu ends at the tree's right edge.
  expect(await menu()).toMatchObject({ top: (await rowAt('C:/setup.exe')) + 1, left: width - (cells('Renombrar archivo') + 8), width: cells('Renombrar archivo') + 8, height: 8 })
  // In a room with no rows left under the row, its menu stands over it.
  await pane.redraw({ ...PANE.props, title: 'Explorador', bodyColumns: 48, scroll: { offset: 0, bodyRows: 16 } })
  expect((await treeProps(pane))?.room).toBe(12)
  expect(await menu()).toMatchObject({ top: (await rowAt('C:/setup.exe')) - 8 })
  await pane.redraw({ ...PANE.props, title: 'Explorador', bodyColumns: 48 })
  expect(await menu()).toMatchObject({ top: (await rowAt('C:/setup.exe')) + 1 })
  // 📂 Abrir archivo opens the file in the viewer, as a double click on its name does, and the menu closes.
  const before = viewers()
  await pane.pointer({ type: 'down', x: width - cells('Renombrar archivo') - 4, y: (await rowAt('C:/setup.exe')) + 2, button: 'left', in: TREE_KEY })
  await w.clock.advance(100)
  expect(viewers()).toBe(before + 1)
  expect(w.spoken.at(-1)?.SPEEDY_FILE).toBe('C:\\setup.exe')
  expect(await menu()).toBeUndefined()
  await w.clock.advance(1000)
  // Its popup closed, the folder it is in is the row selected: setup.exe is selected again by a click.
  expect((await treeProps(pane))?.pick?.path).toBe('C:/')
  await press('C:/setup.exe', 6)
  await press('C:/setup.exe', width - 1)
  expect(await menuTexts()).toEqual(['Abrir archivo', 'Copiar archivo', 'Copiar path', 'Renombrar archivo', 'Borrar archivo', 'Info del archivo'])
  // The frame takes no press; a grey tool says why it does nothing, and asks nothing.
  await pane.pointer({ type: 'down', x: width - 1, y: (await rowAt('C:/setup.exe')) + 1, button: 'left', in: TREE_KEY })
  expect(await menu()).toBeDefined()
  await press('C:/Windows', 10, { button: 'right' })
  DIALOG.asked = []
  await pane.pointer({ type: 'down', x: 14, y: (await rowAt('C:/Windows')) + 3 + 1, button: 'left', in: TREE_KEY })
  await w.clock.advance(100)
  expect(TOASTS.at(-1)).toBe('speedy-code: primero copiá un archivo o una carpeta con 📋.')
  expect(DIALOG.asked).toEqual([])
  // The tree moved, or what it holds changed, and the row is no longer where its menu was asked: the menu
  // closes, and does not come back when the row does.
  await press('C:/Windows', 10, { button: 'right' })
  expect(await menu()).toBeDefined()
  await toggle(pane, 'C:/Users/Public')
  expect(await menu()).toBeUndefined()
  await toggle(pane, 'C:/Users/Public')
  expect(await menu()).toBeUndefined()
  // A press on a link, or on the room left under the rows, lets go of the row selected.
  await press('C:/Documents and Settings', 6)
  expect((await drawn('C:/Windows'))?.props?.backgroundColor).toBeUndefined()
  expect(await pane.find({ type: 'Text', text: ' ⋯ ', in: TREE_KEY })).toBeUndefined()
  // While a dialog of the explorer is up, the explorer holds still: the tree is told
  // so and takes no press, fills no row and opens no menu; its bar and its header move nothing. The popup
  // gone, it is as before.
  const isHeld = async () => (await treeProps(pane))?.isHeld === true
  const barHeld = async () => ((await pane.find({ key: 'speedy:explorer-bar' }))?.props?.props as { isHeld?: boolean } | undefined)?.isHeld === true
  expect([await isHeld(), await barHeld()]).toEqual([false, false])
  await press('C:/Windows', 8)
  DIALOG.isLate = true
  DIALOG.asked = []
  await menuAct(pane, 'rename', 'C:/Windows')
  await w.clock.advance(100)
  expect(DIALOG.asked).toEqual(['rename dir'])
  expect([await isHeld(), await barHeld()]).toEqual([true, true])
  // The row the dialog asks about stays the one selected; no other is, and none opens or closes.
  await press('C:/setup.exe', 8)
  expect((await drawn('C:/setup.exe'))?.props?.backgroundColor).toBeUndefined()
  expect((await drawn('C:/Windows'))?.props).toMatchObject({ backgroundColor: '#74c0fc' })
  await press('C:/setup.exe', 8, { button: 'right' })
  expect(await menu()).toBeUndefined()
  await toggle(pane, 'C:/Windows')
  await openRow(pane, 'C:/Windows', true)
  expect(await texts()).toContain('  ▸ Windows')
  await pane.post({ scrollTo: 3 }, { in: 'speedy:explorer-bar' })
  await pane.press({ key: 'explorer-drive:D:/' })
  await pane.post({ isClicked: true }, { in: 'speedy:explorer-collapse:' })
  await w.clock.advance(100)
  expect((await texts())[4]).toBe('▾ C:\\')
  expect(DIALOG.asked).toEqual(['rename dir'])
  DIALOG.isLate = false
  await w.clock.advance(200)
  expect([await isHeld(), await barHeld()]).toEqual([false, false])
  await press('C:/setup.exe', 8)
  expect((await drawn('C:/setup.exe'))?.props).toMatchObject({ backgroundColor: '#ffd43b' })
  // The viewer's popup does not hold it: with a file shown, the explorer goes on as ever, and another file
  // opened takes the popup's place.
  await w.clock.advance(600)
  const shownBefore = viewers()
  VIEWER.stays = true
  await openRow(pane, 'C:/setup.exe')
  await w.clock.advance(100)
  expect(viewers()).toBe(shownBefore + 1)
  expect([await isHeld(), await barHeld()]).toEqual([false, false])
  await press('C:/Windows', 8)
  expect((await drawn('C:/Windows'))?.props).toMatchObject({ backgroundColor: '#74c0fc' })
  await w.clock.advance(600)
  await openRow(pane, 'C:/Users/test/proyectos/notas.txt')
  await w.clock.advance(100)
  expect(viewers()).toBe(shownBefore + 2)
  VIEWER.stays = false
  await w.clock.advance(300)
  expect(await isHeld()).toBe(false)
  await press('C:/Documents and Settings', 6)
  // A disk's 📋, ✏ and 🗑 do nothing but say so.
  DIALOG.asked = []
  await menuAct(pane, 'trash', 'C:/')
  await menuAct(pane, 'rename', 'C:/')
  await w.clock.advance(100)
  expect(DIALOG.asked).toEqual([])
  expect(TOASTS.at(-1)).toBe('speedy-code: un disco no se copia, no se renombra ni se borra.')
  // 📥, after 📋, is grey while 📋 took nothing: pressed, it says what to do first and asks nothing.
  const pasteItem = async () => (await treeProps(pane))?.menus.dir?.items.find(item => item.kind === 'paste')
  expect((await pasteItem())?.icon.trimEnd()).toBe('↧')
  expect(await pasteItem()).toMatchObject({ isIdle: true })
  expect((await pasteItem())?.text.trimEnd()).toBe('Pegar: primero copiá algo')
  DIALOG.asked = []
  await menuAct(pane, 'paste', 'C:/Windows')
  await w.clock.advance(100)
  expect(TOASTS.at(-1)).toBe('speedy-code: primero copiá un archivo o una carpeta con 📋.')
  expect(DIALOG.asked).toEqual([])
  // 📋 puts the file itself on the clipboard; 🔗 its path, as Windows writes it.
  FILES.copied = []
  FILES.trashed = []
  await menuAct(pane, 'copy', 'C:/Users/test/proyectos/notas.txt')
  expect(FILES.copied).toEqual(['C:\\Users\\test\\proyectos\\notas.txt'])
  // And attached to the prompt, as Claude Code mentions a file.
  // The prompt already ends in the line break the popup's text left: no space before the mention.
  expect(prompt.fills.at(-1)).toBe('@C:\\Users\\test\\proyectos\\notas.txt ')
  expect(TOASTS.at(-1)).toBe('speedy-code: notas.txt está adjunto en el prompt y en el portapapeles; pegalo en una carpeta.')
  // Pressed again, it is in the prompt once: the mention there already is not written twice.
  const fills = prompt.fills.length
  await menuAct(pane, 'copy', 'C:/Users/test/proyectos/notas.txt')
  expect(prompt.fills.length).toBe(fills)
  // A file taken lights 📥, and its label says what it pastes: a file. It goes into another folder as a folder
  // does: whether to copy or move it, then whether for sure.
  expect((await pasteItem())?.icon.trimEnd()).toBe('📥')
  expect((await pasteItem())?.text.trimEnd()).toBe('Pegar archivo')
  DIALOG.answer = 'copy'
  PASTE.ran = []
  await menuAct(pane, 'paste', 'C:/Windows')
  await w.clock.advance(100)
  expect(DIALOG.asked.at(-1)).toBe('paste')
  expect(PASTE.ran).toEqual(['copy C:\\Users\\test\\proyectos\\notas.txt -> C:\\Windows\\notas.txt'])
  expect(TOASTS.at(-1)).toBe('speedy-code: notas.txt se copió a Windows.')
  // Into the folder it is in, its name is taken: a new one is asked first, a free one offered, name and
  // extension; then Copiar alone, under that name (moved there, it would only be renamed).
  DIALOG.asked = []
  DIALOG.names = []
  DIALOG.queue = [`rename ${btoa('notas viejas.md')}`, 'copy']
  PASTE.ran = []
  await menuAct(pane, 'paste', 'C:/Users/test/proyectos')
  await w.clock.advance(100)
  expect(DIALOG.asked).toEqual(['rename', 'paste only copy'])
  expect(DIALOG.names).toEqual(['notas (2).txt', 'notas viejas.md'])
  expect(PASTE.ran).toEqual(['copy C:\\Users\\test\\proyectos\\notas.txt -> C:\\Users\\test\\proyectos\\notas viejas.md'])
  expect(TOASTS.at(-1)).toBe('speedy-code: notas.txt se copió a proyectos como notas viejas.md.')
  // A new name taken too pastes nothing, and says so.
  DIALOG.queue = [`rename ${btoa('facturas')}`]
  PASTE.ran = []
  await menuAct(pane, 'paste', 'C:/Users/test/proyectos')
  await w.clock.advance(100)
  expect(PASTE.ran).toEqual([])
  expect(TOASTS.at(-1)).toBe('speedy-code: ya hay un facturas en esa carpeta.')
  DIALOG.answer = 'cancel'
  PASTE.ran = []
  await menuAct(pane, 'path', 'C:/Users/test/proyectos/notas.txt')
  // The row whose tool was pressed is green for a second, then goes back to its look.
  expect(await viewLook()).toMatchObject({ backgroundColor: '#51cf66' })
  await w.clock.advance(1000)
  expect((await viewLook())?.backgroundColor).toBeUndefined()
  expect(copies).toEqual(['C:\\Users\\test\\proyectos\\notas.txt'])
  // The path goes into the prompt as well; the text before it already ends in a space.
  expect(prompt.fills.at(-1)).toBe('C:\\Users\\test\\proyectos\\notas.txt ')
  // Once too: 🔗 pressed again writes nothing more; the path is a word apart from the mention @path.
  const pathFills = prompt.fills.length
  await menuAct(pane, 'path', 'C:/Users/test/proyectos/notas.txt')
  expect(prompt.fills.length).toBe(pathFills)
  // ℹ shows what file_info.py read of the file in the dialog, a row each (`label<TAB>value`), and its row is
  // green for a second. Cerrar puts nothing in the prompt; Copiar puts it all there, apart, and on the clipboard.
  DIALOG.asked = []
  DIALOG.infos = []
  await menuAct(pane, 'info', 'C:/Users/test/proyectos/notas.txt')
  expect(await viewLook()).toMatchObject({ backgroundColor: '#51cf66' })
  await w.clock.advance(1000)
  expect(FILE_INFO.asked.at(-1)).toBe('C:\\Users\\test\\proyectos\\notas.txt')
  expect(DIALOG.asked).toEqual(['info'])
  expect(DIALOG.infos.at(-1)).toBe('Nombre\tnotas.txt\nTipo\tTexto\nTamaño\t13 bytes')
  expect(prompt.fills.length).toBe(pathFills)
  DIALOG.answer = 'copy'
  await menuAct(pane, 'info', 'C:/Users/test/proyectos/notas.txt')
  DIALOG.answer = 'cancel'
  expect(prompt.fills.at(-1)).toBe('\nNombre: notas.txt\nTipo: Texto\nTamaño: 13 bytes\n')
  expect(copies.at(-1)).toBe('Nombre: notas.txt\nTipo: Texto\nTamaño: 13 bytes')
  expect(TOASTS.at(-1)).toBe('speedy-code: la info de notas.txt está en el prompt y en el portapapeles')
  // What file_info.py could not read is said, and no dialog comes up.
  const said = FILE_INFO.says
  FILE_INFO.says = JSON.stringify({ error: 'not found' })
  await menuAct(pane, 'info', 'C:/Users/test/proyectos/notas.txt')
  FILE_INFO.says = said
  expect(DIALOG.asked).toEqual(['info', 'info'])
  expect(TOASTS.at(-1)).toBe('speedy-code: no pude leer la info de notas.txt.')
  // A disk's root has its Info too, its path as Windows writes it.
  await menuAct(pane, 'info', 'C:/')
  expect(FILE_INFO.asked.at(-1)).toBe('C:\\')
  expect(DIALOG.asked).toEqual(['info', 'info', 'info dir'])
  expect(FILE_INFO.briefs.at(-1)).toBe('')
  // The viewer's popup of a file of the explorer's has Info at the left of its bottom line (SPEEDY_HAS_INFO); its
  // press (`info` and the file shown) shows what a file manager says of that file (file_info.py, SPEEDY_BRIEF) in
  // the dialog, and Copiar puts it in the prompt, apart, and on the clipboard.
  const briefSaid = FILE_INFO.says
  FILE_INFO.says = JSON.stringify({ rows: [['Nombre', 'notas.txt'], ['Fecha de modificación', '06/12/2026 18:41'], ['Tipo', 'Texto'], ['Tamaño', '13 bytes'], ['Path', 'C:\\Users\\test\\proyectos\\notas.txt']] })
  DIALOG.answer = 'copy'
  VIEWER.later = `info ${btoa('C:\\Users\\test\\proyectos\\notas.txt')}\r\n`
  await openRow(pane, 'C:/Users/test/proyectos/notas.txt')
  await w.clock.advance(1000)
  VIEWER.later = ''
  DIALOG.answer = 'cancel'
  FILE_INFO.says = briefSaid
  expect(w.spoken.at(-1)?.SPEEDY_HAS_INFO).toBe('1')
  expect(FILE_INFO.asked.at(-1)).toBe('C:\\Users\\test\\proyectos\\notas.txt')
  expect(FILE_INFO.briefs.at(-1)).toBe('1')
  expect(DIALOG.asked).toEqual(['info', 'info', 'info dir', 'info'])
  expect(DIALOG.infos.at(-1)).toBe('Nombre\tnotas.txt\nFecha de modificación\t06/12/2026 18:41\nTipo\tTexto\nTamaño\t13 bytes\nPath\tC:\\Users\\test\\proyectos\\notas.txt')
  expect(prompt.fills.at(-1)).toBe('\nNombre: notas.txt\nFecha de modificación: 06/12/2026 18:41\nTipo: Texto\nTamaño: 13 bytes\nPath: C:\\Users\\test\\proyectos\\notas.txt\n')
  expect(copies.at(-1)).toBe('Nombre: notas.txt\nFecha de modificación: 06/12/2026 18:41\nTipo: Texto\nTamaño: 13 bytes\nPath: C:\\Users\\test\\proyectos\\notas.txt')
  expect([isInDraft('a @C:/x.md b', 'C:/x.md'), isInDraft('a @C:/x.md', '@C:/x.md'), isInDraft('C:/x.md', 'C:/x.md'), isInDraft('C:/x.mdy', 'C:/x.md'), isInDraft('@"C:/a b.md" ', '@"C:/a b.md"')]).toEqual([false, true, true, false, true])
  // 📥 is lit on every folder's row once 📋 took a folder; a file's row has no 📥 nor 📁. On a folder's row it asks
  // whether the folder is copied or moved into it, and whether for sure: Cancelar does nothing; Copiar copies it
  // and the folder stays taken.
  await menuAct(pane, 'copy', 'C:/Users/test/proyectos/facturas')
  expect(FILES.copied.at(-1)).toBe('C:\\Users\\test\\proyectos\\facturas')
  expect((await pasteItem())?.icon.trimEnd()).toBe('📥')
  expect(await pasteItem()).toMatchObject({ color: '#ffa94d' })
  expect((await pasteItem())?.text.trimEnd()).toBe('Pegar carpeta')
  expect((await pasteItem())?.isIdle).toBeUndefined()
  DIALOG.asked = []
  DIALOG.answer = 'cancel'
  await menuAct(pane, 'paste', 'C:/Windows')
  await w.clock.advance(100)
  expect(DIALOG.asked).toEqual(['paste dir'])
  expect(PASTE.ran).toEqual([])
  DIALOG.answer = 'copy'
  await menuAct(pane, 'paste', 'C:/Windows')
  await w.clock.advance(100)
  expect(PASTE.ran).toEqual(['copy C:\\Users\\test\\proyectos\\facturas -> C:\\Windows\\facturas'])
  expect(TOASTS.at(-1)).toBe('speedy-code: facturas se copió a Windows.')
  // On a disk's root's own row too.
  PASTE.ran = []
  await menuAct(pane, 'paste', 'C:/')
  await w.clock.advance(100)
  expect(PASTE.ran).toEqual(['copy C:\\Users\\test\\proyectos\\facturas -> C:\\facturas'])
  expect(TOASTS.at(-1)).toBe('speedy-code: facturas se copió a C:.')
  // Into the folder it is in, a folder too is asked a new name, one field, a free one offered.
  DIALOG.asked = []
  DIALOG.names = []
  DIALOG.queue = [`rename ${btoa('facturas 2025')}`, 'copy']
  PASTE.ran = []
  await menuAct(pane, 'paste', 'C:/Users/test/proyectos')
  await w.clock.advance(100)
  expect(DIALOG.asked).toEqual(['rename dir', 'paste dir only copy'])
  expect(DIALOG.names).toEqual(['facturas (2)', 'facturas 2025'])
  expect(PASTE.ran).toEqual(['copy C:\\Users\\test\\proyectos\\facturas -> C:\\Users\\test\\proyectos\\facturas 2025'])
  expect(TOASTS.at(-1)).toBe('speedy-code: facturas se copió a proyectos como facturas 2025.')
  // What paste.py could not do is said, and the file stays taken.
  PASTE.says = 'error'
  await menuAct(pane, 'paste', 'C:/Windows')
  await w.clock.advance(100)
  expect(TOASTS.at(-1)).toBe('speedy-code: no pude copiar facturas.')
  PASTE.says = 'done'
  // Mover moves it: nothing is taken any more, and 📥 is grey again.
  DIALOG.answer = 'move'
  await menuAct(pane, 'paste', 'C:/Windows')
  await w.clock.advance(100)
  expect(PASTE.ran.at(-1)).toBe('move C:\\Users\\test\\proyectos\\facturas -> C:\\Windows\\facturas')
  expect(TOASTS.at(-1)).toBe('speedy-code: facturas se movió a Windows.')
  expect((await pasteItem())?.icon.trimEnd()).toBe('↧')
  // 📋 and 📥 go one right after the other: another icon of the explorer, or a control of the footer, lets go
  // of the folder 📋 took, and 📥 is grey again.
  await menuAct(pane, 'copy', 'C:/Users/test/proyectos/facturas')
  expect((await pasteItem())?.icon.trimEnd()).toBe('📥')
  await menuAct(pane, 'path', 'C:/Users/test/proyectos/notas.txt')
  expect((await pasteItem())?.icon.trimEnd()).toBe('↧')
  await menuAct(pane, 'copy', 'C:/Users/test/proyectos/facturas')
  await footer.post({ isClicked: true }, { in: 'speedy:copy' })
  expect((await pasteItem())?.icon.trimEnd()).toBe('↧')
  DIALOG.answer = 'cancel'
  // 📁 asks the new folder's name in a dialog: Cancelar makes nothing; Crear makes it, in the folder of the row
  // pressed. A name that is there already makes nothing.
  FILES.made = []
  DIALOG.asked = []
  await menuAct(pane, 'mkdir', 'C:/Windows')
  await w.clock.advance(100)
  expect(DIALOG.asked).toEqual(['mkdir dir'])
  expect(FILES.made).toEqual([])
  DIALOG.answer = 'mkdir QcOxbyAyMDI1'
  await menuAct(pane, 'mkdir', 'C:/Windows')
  await w.clock.advance(100)
  expect(FILES.made).toEqual(['C:\\Windows\\Año 2025'])
  expect(TOASTS.at(-1)).toBe('speedy-code: se creó la carpeta Año 2025 en Windows.')
  await menuAct(pane, 'mkdir', 'C:/Users/test/proyectos')
  await w.clock.advance(100)
  expect(FILES.made.at(-1)).toBe('C:\\Users\\test\\proyectos\\Año 2025')
  expect(TOASTS.at(-1)).toBe('speedy-code: se creó la carpeta Año 2025 en proyectos.')
  DIALOG.answer = 'mkdir ZmFjdHVyYXM='
  await menuAct(pane, 'mkdir', 'C:/Users/test/proyectos')
  await w.clock.advance(100)
  expect(FILES.made.length).toBe(2)
  expect(TOASTS.at(-1)).toBe('speedy-code: ya hay un facturas en esa carpeta.')
  DIALOG.answer = 'cancel'
  // ✏ asks the new name in a dialog in the middle of the screen; Cancelar leaves the file; Aceptar renames it.
  FILES.renamed = []
  DIALOG.asked = []
  DIALOG.answer = 'cancel'
  await menuAct(pane, 'rename', 'C:/Users/test/proyectos/notas.txt')
  expect(DIALOG.asked).toEqual(['rename'])
  expect(FILES.renamed).toEqual([])
  DIALOG.answer = 'rename YXB1bnRlcy50eHQ='
  // The path's row, under the disks, and the row the tree is told to take as its selected one.
  const pathRow = async () => (((await pane.find({ key: CRUMBS_KEY }))?.props?.props as { parts?: CrumbDrawn[] } | undefined)?.parts ?? []).map(part => part.text).join('').trimEnd()
  const told = async () => (await treeProps(pane))?.pick?.path
  await press('C:/Users/test/proyectos/notas.txt', 12)
  expect(await pathRow()).toMatch(/notas\.txt$/)
  await menuAct(pane, 'rename', 'C:/Users/test/proyectos/notas.txt')
  expect(FILES.renamed).toEqual(['C:\\Users\\test\\proyectos\\notas.txt -> apuntes.txt'])
  expect(TOASTS.at(-1)).toBe('speedy-code: notas.txt ahora se llama apuntes.txt.')
  // Renamed, the row selected is the file under its new name: the path's row shows no path that is gone.
  expect(await pathRow()).toMatch(/apuntes\.txt$/)
  expect(await told()).toBe('C:/Users/test/proyectos/apuntes.txt')
  // 🗑 asks in a dialog: No leaves the file; Sí sends it to the Recycle Bin and the folder is read again.
  DIALOG.answer = 'cancel'
  await menuAct(pane, 'trash', 'C:/Users/test/proyectos/notas.txt')
  expect(DIALOG.asked.at(-1)).toBe('delete')
  expect(FILES.trashed).toEqual([])
  DIALOG.answer = 'delete'
  TREE['C:/Users/test/proyectos'] = [{ name: 'facturas', kind: 'dir' }]
  await w.clock.advance(1000)
  await press('C:/Users/test/proyectos/notas.txt', 12)
  expect(await pathRow()).toMatch(/notas\.txt$/)
  const firstRow = (await treeProps(pane))?.rows[0]?.path
  await menuAct(pane, 'trash', 'C:/Users/test/proyectos/notas.txt')
  DIALOG.answer = 'cancel'
  expect(FILES.trashed).toEqual(['C:\\Users\\test\\proyectos\\notas.txt'])
  expect(TOASTS.at(-1)).toBe('speedy-code: notas.txt fue a la papelera.')
  expect(await texts()).not.toContain('          notas.txt')
  // Gone, the folder that held it is the row selected, filled with ⋯ at its end, and the one the path's row
  // shows; the tree stays where it was.
  expect(await pathRow()).toMatch(/proyectos$/)
  expect(await told()).toBe('C:/Users/test/proyectos')
  expect((await drawn('C:/Users/test/proyectos'))?.props).toMatchObject({ backgroundColor: '#74c0fc', bold: true })
  expect(await pane.find({ type: 'Text', text: ' ⋯ ', in: TREE_KEY })).toBeDefined()
  expect((await treeProps(pane))?.rows[0]?.path).toBe(firstRow)
  // A row selected by hand after that is the tree's own again, and one sent to the trash while another row
  // is the one selected leaves that one selected.
  await press('C:/setup.exe', 8)
  expect((await drawn('C:/Users/test/proyectos'))?.props?.backgroundColor).toBeUndefined()
  expect((await drawn('C:/setup.exe'))?.props).toMatchObject({ backgroundColor: '#ffd43b' })
  DIALOG.answer = 'delete'
  await menuAct(pane, 'trash', 'C:/Users/test/proyectos/facturas')
  DIALOG.answer = 'cancel'
  expect(await pathRow()).toMatch(/setup\.exe$/)
  expect((await drawn('C:/setup.exe'))?.props).toMatchObject({ backgroundColor: '#ffd43b' })
  FILES.trashed = ['C:\\Users\\test\\proyectos\\notas.txt']
  await press('C:/Documents and Settings', 6)
  // A folder's ✏ asks one name, with no extension; its 🗑 asks too, and the folder goes with what it holds.
  DIALOG.asked = []
  DIALOG.answer = 'rename ZmFjdHVyYXMuMjAyNQ=='
  await menuAct(pane, 'rename', 'C:/Users/test/proyectos/facturas')
  expect(DIALOG.asked).toEqual(['rename dir'])
  expect(FILES.renamed.at(-1)).toBe('C:\\Users\\test\\proyectos\\facturas -> facturas.2025')
  DIALOG.answer = 'delete'
  await menuAct(pane, 'trash', 'C:/Users/test/proyectos/facturas')
  DIALOG.answer = 'cancel'
  expect(DIALOG.asked.at(-1)).toBe('delete dir')
  expect(FILES.trashed.at(-1)).toBe('C:\\Users\\test\\proyectos\\facturas')
  await pane.unmount()
  // A path pasted in the field under the disks, Enter: the tree opens down to it, on its disk, and marks it in
  // the middle; a file, in its folder. Quotes and the case do not matter, as in Windows.
  const near = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 48, scroll: { offset: 0, bodyRows: 7 } }, surface: 'terminal' })
  await typeField(near, ' "D:\\FOTOS\\Viaje.JPG" ')
  const marked = async () => (await explorerRows(near)).filter(row => row.look.backgroundColor === '#ffd43b').map(row => row.text.trimEnd())
  expect((await near.find({ type: 'Text', text: ' D: ' }))?.props).toMatchObject({ backgroundColor: '#5fd7ff', color: '#1a1a1a' })
  expect(await marked()).toEqual(['      viaje.jpg'])
  // A folder is marked the same way, and the tree shows it in the middle of a short body.
  await typeField(near, 'C:\\Users\\test\\')
  expect(await marked()).toEqual(['    ▾ test'])
  expect((await explorerRows(near)).map(row => row.text.trimEnd()).slice(4)).toEqual(['    ▸ Public', '    ▾ test', '      ▾ proyectos ●'])
  // A path that is not there says so, and the tree stays.
  await typeField(near, 'C:\\nada\\falta.txt')
  expect(TOASTS.at(-1)).toBe('speedy-code: no existe C:/nada/falta.txt.')
  expect(await marked()).toEqual(['    ▾ test'])
  // Any press in the explorer takes the mark off: the yellow fill is the pointer's again, and follows it.
  await toggle(near, 'C:/Users/Public')
  expect(await marked()).toEqual([])
  // The tree stays where the path took it: a folder opened next to it does not send it back to the session's.
  expect((await explorerRows(near)).map(row => row.text.trimEnd()).slice(4)).toEqual(['    ▾ Public', '      (sin acceso)', '    ▾ test'])
  // A link is marked too, as a macOS app in /Applications often is one.
  await typeField(near, 'C:\\Documents and Settings')
  expect(await marked()).toEqual(['  ↪ Documents and Settings'])
  await typeField(near, 'D:\\fotos\\viaje.jpg')
  expect(await marked()).toEqual(['      viaje.jpg'])
  await menuAct(near, 'path', 'D:/fotos/viaje.jpg')
  expect(await marked()).toEqual([])
  await near.press({ key: 'explorer-drive:C:/' })
  await near.unmount()
  // ⊟ beside the disks collapses every disk: the session's is left open down to its folder, the others all
  // closed. The disk shown stays shown, the session's or not.
  const tree = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 48 }, surface: 'terminal' })
  await toggle(tree, 'C:/Windows')
  await tree.press({ key: 'explorer-drive:D:/' })
  expect((await explorerRows(tree)).map(row => row.text.trimEnd())).toContain('  ▾ fotos')
  await tree.post({ isClicked: true }, { in: 'speedy:explorer-collapse:' })
  expect((await tree.find({ type: 'Text', text: ' D: ' }))?.props).toMatchObject({ backgroundColor: '#5fd7ff', color: '#1a1a1a' })
  const onD = (await explorerRows(tree)).map(row => row.text.trimEnd())
  expect(onD).toContain('▾ D:\\')
  expect(onD).toContain('  ▸ fotos')
  expect(onD).not.toContain('    viaje.jpg')
  await tree.press({ key: 'explorer-drive:C:/' })
  const shown = (await explorerRows(tree)).map(row => row.text.replace(/ {2,}$/, ''))
  expect(shown).toContain('      ▾ proyectos ●')
  expect(shown).toContain('  ▸ Windows')
  expect(shown).not.toContain('    ▸ System32')
  // Collapsed, nothing is marked: the path found goes.
  expect((await explorerRows(tree)).some(row => row.look.backgroundColor === '#ffd43b')).toBe(false)
  // The filter: a pattern, Enter, and the folder the path's row shows is searched, with all under it: the
  // session's while no row is selected. The tree starts at that folder.
  const filtered = async () => (await explorerRows(tree)).map(row => row.text.replace(/ {2,}$/, '')).slice(3)
  // With no filter the field's row is the field alone: × and ‖ come with a filter.
  expect(await tree.find({ key: 'speedy:explorer-unfilter:' })).toBeUndefined()
  expect(await tree.find({ key: 'speedy:explorer-pause:' })).toBeUndefined()
  await goTo(tree, 'C:\\Users\\test\\proyectos')
  FINDER.lines = [JSON.stringify({ paths: ['C:/Users/test/proyectos/informe.pdf', 'C:/Users/test/proyectos/facturas/enero.pdf'], seen: 40, done: true, cut: false })]
  await typeField(tree, '*.pdf')
  await w.clock.advance(100)
  expect(FINDER.asked.at(-1)).toMatchObject({ SPEEDY_ROOT: 'C:\\Users\\test\\proyectos', SPEEDY_FIRST: 'C:\\Users\\test\\proyectos', SPEEDY_PATTERN: '*.pdf' })
  expect(await filtered()).toEqual(['─ *.pdf: 2 archivos ────────────────────────────', '▾ proyectos ●', '  ▾ facturas', '      enero.pdf', '    informe.pdf'])
  // A file the filter found, viewed and closed, its folder left selected: another pattern still searches the
  // folder this one did.
  await openRow(tree, 'C:/Users/test/proyectos/facturas/enero.pdf')
  await w.clock.advance(300)
  await typeField(tree, 'enero')
  await w.clock.advance(100)
  expect(FINDER.asked.at(-1)).toMatchObject({ SPEEDY_ROOT: 'C:\\Users\\test\\proyectos', SPEEDY_PATTERN: 'enero' })
  // That folder pressed: the person goes there, and there is searched.
  await tree.post({ pick: 'C:/Users/test/proyectos/facturas', isFolder: true }, { in: TREE_KEY })
  await typeField(tree, 'enero')
  await w.clock.advance(100)
  expect(FINDER.asked.at(-1)).toMatchObject({ SPEEDY_ROOT: 'C:\\Users\\test\\proyectos\\facturas', SPEEDY_PATTERN: 'enero' })
  await goTo(tree, 'C:\\Users\\test\\proyectos')
  // Nothing found there says so under the folder searched, not under the disk.
  FINDER.lines = [JSON.stringify({ paths: [], seen: 4, done: true, cut: false })]
  await typeField(tree, '*.zip')
  await w.clock.advance(100)
  expect(await filtered()).toEqual(['─ *.zip: 0 archivos ────────────────────────────', '▾ proyectos ●', '  (nada coincide)'])
  // The disk in the path's row, the whole disk: the session's folder first; the tree holds only the files found,
  // under their folders, all open, and the rule says how many.
  await goTo(tree, 'C:\\')
  FINDER.lines = [
    JSON.stringify({ paths: ['C:/Users/test/proyectos/informe.pdf'], seen: 40 }),
    JSON.stringify({ paths: ['C:/Users/Public/Guía.PDF', 'C:/apuntes.pdf'], seen: 90, done: true, cut: false })
  ]
  await typeField(tree, ' *.pdf ')
  await w.clock.advance(100)
  expect(FINDER.asked.at(-1)).toMatchObject({ SPEEDY_ROOT: 'C:\\', SPEEDY_FIRST: 'C:\\Users\\test\\proyectos', SPEEDY_PATTERN: '*.pdf', SPEEDY_MOST: '50000' })
  expect(await filtered()).toEqual([
    '─ *.pdf: 3 archivos ────────────────────────────',
    '▾ C:\\',
    '  ▾ Users',
    '    ▾ Public',
    '        Guía.PDF',
    '    ▾ test',
    '      ▾ proyectos ●',
    '          informe.pdf',
    '    apuntes.pdf'
  ])
  expect((await fieldOf(tree))?.props).toMatchObject({ value: '*.pdf' })
  // What of each name the pattern matched is marked: the tree's Client is told where, and draws it white and bold.
  expect((await rowLook(tree, 'C:/Users/test/proyectos/informe.pdf'))?.marks).toEqual([[17, 21]])
  expect((await rowLook(tree, 'C:/Users/Public/Guía.PDF'))?.marks).toEqual([[12, 16]])
  expect((await rowLook(tree, 'C:/Users/test'))?.marks).toBeUndefined()
  expect((await tree.findAll({ type: 'Text', in: TREE_KEY })).filter(one => one.props?.color === '#ffffff' && one.props?.bold).map(one => one.text)).toEqual(['.PDF', '.pdf', '.pdf'])
  // A filter on: × at the field's right clears it, and ‖ before it holds a search that runs; each an icon
  // alone, its name hidden until the pointer is on it.
  expect((await tree.find({ key: 'speedy:explorer-unfilter:' }))?.props?.props).toMatchObject({ label: ' × ', color: '#ff6b6b' })
  expect((await tree.find({ key: 'speedy:explorer-pause:' }))?.props?.props).toMatchObject({ label: ' ‖ ', color: '#868e96' })
  expect((await tree.findAll({ type: 'Text' })).map(one => one.text ?? '').filter(text => HEADER_TIP.test(text))).toEqual([' Colapsar ', ' Abrir con Explorer ', ' Pausar ', ' Limpiar Filtro ', ' Buscar ', ' Y (&&) ', ' O (||) '])
  // A folder of a filter's tree closes with a press, and opens with another.
  await toggle(tree, 'C:/Users/test')
  expect(await filtered()).toContain('    ▸ test')
  expect(await filtered()).not.toContain('          informe.pdf')
  await toggle(tree, 'C:/Users/test')
  expect(await filtered()).toContain('          informe.pdf')
  // A filter of files finds the folders by their names too: one found shows closed, and a press opens it
  // there, with all it holds; the filter stays on.
  const pdfs = FINDER.lines
  await goTo(tree, 'C:\\')
  FINDER.lines = [JSON.stringify({ paths: ['C:/Users/test/proyectos/'], seen: 30, done: true, cut: false })]
  await typeField(tree, 'proyectos')
  await w.clock.advance(100)
  expect(await filtered()).toEqual(['─ proyectos: 1 carpeta ─────────────────────────', '▾ C:\\', '  ▾ Users', '    ▾ test', '      ▸ proyectos ●'])
  expect((await rowLook(tree, 'C:/Users/test/proyectos'))?.marks).toEqual([[8, 17]])
  await toggle(tree, 'C:/Users/test/proyectos')
  expect(await filtered()).toEqual(['─ proyectos: 1 carpeta ─────────────────────────', '▾ C:\\', '  ▾ Users', '    ▾ test', '      ▾ proyectos ●', '        ▸ facturas'])
  expect((await fieldOf(tree))?.props).toMatchObject({ value: 'proyectos' })
  await toggle(tree, 'C:/Users/test/proyectos')
  expect(await filtered()).toContain('      ▸ proyectos ●')
  // A file the filter found has the popup's arrows to the others it found in its folder alone, not to all the
  // folder holds: their names, SPEEDY_AMONG, in Base64, one a line.
  await goTo(tree, 'C:\\')
  FINDER.lines = [JSON.stringify({ paths: ['C:/Users/test/proyectos/gol 1.mp4', 'C:/Users/test/proyectos/gol 2.mp4', 'C:/Users/Public/gol 3.mp4'], seen: 30, done: true, cut: false })]
  await typeField(tree, 'gol')
  await w.clock.advance(100)
  await openRow(tree, 'C:/Users/test/proyectos/gol 2.mp4')
  await w.clock.advance(300)
  expect(w.spoken.at(-1)).toMatchObject({ SPEEDY_FILE: 'C:\\Users\\test\\proyectos\\gol 2.mp4', SPEEDY_SIBLINGS: '1' })
  expect(atob(w.spoken.at(-1)?.SPEEDY_AMONG ?? '')).toBe('gol 1.mp4\ngol 2.mp4')
  FINDER.lines = pdfs
  await typeField(tree, ' *.pdf ')
  await w.clock.advance(100)
  // Another disk is searched with the same filter; one with no file that matches says so.
  FINDER.lines = [JSON.stringify({ paths: [], seen: 7, done: true, cut: false })]
  await tree.press({ key: 'explorer-drive:D:/' })
  await w.clock.advance(100)
  expect(FINDER.asked.at(-1)).toMatchObject({ SPEEDY_ROOT: 'D:\\', SPEEDY_PATTERN: '*.pdf' })
  expect(await filtered()).toEqual(['─ *.pdf: 0 archivos ────────────────────────────', '▾ D:\\', '  (nada coincide)'])
  // ⏎ searches for what was typed in the field, as Enter does, and is green for a second. It stands right
  // after the field's text, a cell left for the cursor, over the engine's own ⏎, which is drawn with no word.
  const search = async () => (await tree.find({ key: 'speedy:explorer-search:' }))?.props?.props
  const searchAt = async () => (await tree.find({ key: 'explorer-search-at' }))?.props
  expect(await search()).toMatchObject({ label: ' ⏎ ', color: '#ffd43b' })
  expect((await fieldOf(tree))?.props?.submitLabel).toBe('')
  expect(await searchAt()).toMatchObject({ position: 'absolute', top: 0, left: 3 + cells('*.pdf') + 1 })
  const searches = FINDER.asked.length
  await tree.input({ key: String((await fieldOf(tree))?.key), text: '*.txt y algo más largo', kind: 'change' })
  expect(await searchAt()).toMatchObject({ left: 3 + cells('*.txt y algo más largo') + 1 })
  // Past the field's end it stays within the line, before ‖ and ×.
  await tree.input({ key: String((await fieldOf(tree))?.key), text: 'x'.repeat(80), kind: 'change' })
  expect(await searchAt()).toMatchObject({ left: 48 - 3 - 3 - 3 - 3 - 3 })
  await tree.input({ key: String((await fieldOf(tree))?.key), text: '*.txt', kind: 'change' })
  expect(FINDER.asked.length).toBe(searches)
  await tree.post({ isClicked: true }, { in: 'speedy:explorer-search:' })
  await w.clock.advance(100)
  expect(FINDER.asked.at(-1)).toMatchObject({ SPEEDY_ROOT: 'D:\\', SPEEDY_PATTERN: '*.txt' })
  expect(await search()).toMatchObject({ color: '#51cf66' })
  expect((await fieldOf(tree))?.props?.value).toBe('*.txt')
  await w.clock.advance(1000)
  expect(await search()).toMatchObject({ color: '#ffd43b' })
  // With nothing typed since, it searches again for the filter the field shows.
  await tree.post({ isClicked: true }, { in: 'speedy:explorer-search:' })
  await w.clock.advance(1100)
  expect(FINDER.asked.length).toBe(searches + 2)
  // && and || after ⏎ go at the end of the field's text, a space at each side, for the next pattern: one at its
  // end already is changed for the other. Green for a second; nothing is searched for until Enter or ⏎.
  expect((await tree.find({ key: 'speedy:explorer-and:' }))?.props?.props).toMatchObject({ label: '&& ', color: '#a5d8ff' })
  expect((await tree.find({ key: 'speedy:explorer-or:' }))?.props?.props).toMatchObject({ label: '|| ', color: '#a5d8ff' })
  await tree.input({ key: String((await fieldOf(tree))?.key), text: 'boca', kind: 'change' })
  const keyBefore = (await fieldOf(tree))?.key
  await tree.post({ isClicked: true }, { in: 'speedy:explorer-and:' })
  await w.clock.advance(300)
  expect((await fieldOf(tree))?.props?.value).toBe('boca && ')
  expect((await tree.find({ key: 'speedy:explorer-and:' }))?.props?.props).toMatchObject({ color: '#51cf66' })
  // The field drawn after && is a new one, its cursor at the end of its text: it has another key.
  expect((await fieldOf(tree))?.key).not.toBe(keyBefore)
  await tree.post({ isClicked: true }, { in: 'speedy:explorer-or:' })
  await w.clock.advance(300)
  expect((await fieldOf(tree))?.props?.value).toBe('boca || ')
  await tree.input({ key: String((await fieldOf(tree))?.key), text: 'boca || *.videos', kind: 'change' })
  await tree.post({ isClicked: true }, { in: 'speedy:explorer-and:' })
  await w.clock.advance(300)
  expect((await fieldOf(tree))?.props?.value).toBe('boca || *.videos && ')
  expect(FINDER.asked.length).toBe(searches + 2)
  await w.clock.advance(1100)
  // Patterns joined are one filter: find_files.py is given them all, and the field shows them as searched.
  await tree.input({ key: String((await fieldOf(tree))?.key), text: 'boca || *.videos && gol', kind: 'change' })
  await tree.post({ isClicked: true }, { in: 'speedy:explorer-search:' })
  await w.clock.advance(100)
  expect(FINDER.asked.at(-1)).toMatchObject({ SPEEDY_PATTERN: 'boca || *.videos && gol' })
  expect((await fieldOf(tree))?.props?.value).toBe('boca || *.videos && gol')
  await w.clock.advance(1100)
  // ‖ pausar holds a search that runs, by the file it was started with, and ▶ seguir lets it go on from there.
  FINDER.isLong = true
  await typeField(tree, '*.pdf')
  await w.clock.advance(100)
  const pause = async () => (await tree.find({ key: 'speedy:explorer-pause:' }))?.props?.props
  const held = FINDER.asked.at(-1)?.SPEEDY_PAUSE ?? ''
  expect(held).toContain('find-')
  expect(await pause()).toMatchObject({ label: ' ‖ ', color: '#ffd43b' })
  await tree.post({ isClicked: true }, { in: 'speedy:explorer-pause:' })
  expect(WRITTEN.at(-1)).toEqual([held.split('\\').join('/'), '1'])
  expect(await pause()).toMatchObject({ label: ' ▸ ', color: '#51cf66' })
  expect(await tree.find({ type: 'Text', text: ' Seguir ' })).toBeDefined()
  expect((await filtered())[0]).toContain('en pausa')
  await w.clock.advance(300)
  expect((await filtered())[0]).toContain('en pausa')
  await tree.post({ isClicked: true }, { in: 'speedy:explorer-pause:' })
  expect(WRITTEN.at(-1)).toEqual([held.split('\\').join('/'), '0'])
  expect(await pause()).toMatchObject({ label: ' ‖ ', color: '#ffd43b' })
  expect((await filtered())[0]).toContain('buscando…')
  FINDER.isLong = false
  await w.clock.advance(300)
  expect(await pause()).toMatchObject({ label: ' ‖ ', color: '#868e96' })
  // × clears the filter: the field empties and the whole tree is back.
  await tree.post({ isClicked: true }, { in: 'speedy:explorer-unfilter:' })
  expect((await fieldOf(tree))?.props).toMatchObject({ value: '' })
  expect(await tree.find({ key: 'speedy:explorer-unfilter:' })).toBeUndefined()
  expect(await filtered()).toEqual(['─'.repeat(48), '▾ D:\\', '  ▸ fotos'])
  await tree.press({ key: 'explorer-drive:C:/' })
  await tree.unmount()
  // The footer's folder clicked again closes the explorer.
  await footer.post({ isClicked: true }, { in: 'speedy:place' })
  await w.clock.advance(100)
  expect(closed).toEqual(['speedy-code-explorer', 'speedy-code-explorer'])
  // Another machine, reached by ssh: remote.py names it, and its disk stands after this machine's.
  REMOTE.hosts = ['mac']
  await footer.post({ isClicked: true }, { in: 'speedy:place' })
  await w.clock.advance(100)
  const far = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 48 }, surface: 'terminal' })
  const farRows = async () => (await explorerRows(far)).map(row => row.text.replace(/ {2,}$/, ''))
  expect((await farRows()).slice(1, 4)).toEqual([' C: ', ' D: ', ' mac '])
  // Its disk pressed: its root is read there, and a folder of it when opened.
  await far.press({ key: 'explorer-drive:mac:/' })
  await w.clock.advance(100)
  expect((await farRows()).slice(5)).toEqual(['▾ mac:/', '  ▸ Users', '    nota.md'])
  await toggle(far, 'mac:/Users')
  expect((await farRows()).slice(5)).toEqual(['▾ mac:/', '  ▾ Users', '    ▸ ana', '    nota.md'])
  expect(REMOTE.asked.slice(-2)).toEqual([{ mode: 'list', host: 'mac', path: '/' }, { mode: 'list', host: 'mac', path: '/Users' }])
  // A folder that does not answer says so, as one of this machine's.
  await toggle(far, 'mac:/Users/ana')
  expect(await farRows()).toContain('      (sin acceso)')
  // A file of it pressed is fetched, and the viewer shows the copy.
  VIEWER.says = ''
  await openRow(far, 'mac:/nota.md')
  await w.clock.advance(100)
  expect(REMOTE.asked.at(-1)).toEqual({ mode: 'fetch', host: 'mac', path: '/nota.md' })
  expect(w.spoken.at(-1)?.SPEEDY_FILE).toBe('C:\\Temp\\speedy-remote\\ab12\\nota.md')
  // Its Info is of the file there, not of the copy here: remote.py reads it on the machine, brief, and no row of
  // the machine's own comes first.
  expect(w.spoken.at(-1)?.SPEEDY_HAS_INFO).toBe('1')
  VIEWER.later = `info ${btoa('C:\\Temp\\speedy-remote\\ab12\\nota.md')}\r\n`
  await openRow(far, 'mac:/nota.md')
  await w.clock.advance(1000)
  VIEWER.later = ''
  expect(REMOTE.asked.filter(one => one.mode === 'info').at(-1)).toEqual({ mode: 'info', host: 'mac', path: '/nota.md', brief: '1' })
  expect(DIALOG.infos.at(-1)).toBe('Nombre\tnota.md\nRuta\t/nota.md')
  // 🔗 copies its path as that machine writes it; 📋 puts the copy on the clipboard and the path there in the prompt.
  await menuAct(far, 'path', 'mac:/nota.md')
  expect(copies.at(-1)).toBe('/nota.md')
  // ℹ reads it there, by remote.py, which runs file_info.py on the machine; the machine's name comes first.
  await menuAct(far, 'info', 'mac:/nota.md')
  expect(REMOTE.asked.filter(one => one.mode === 'info').at(-1)).toEqual({ mode: 'info', host: 'mac', path: '/nota.md' })
  expect(DIALOG.infos.at(-1)).toBe('Máquina\tmac\nNombre\tnota.md\nRuta\t/nota.md')
  await menuAct(far, 'copy', 'mac:/nota.md')
  expect(FILES.copied.at(-1)).toBe('C:\\Temp\\speedy-remote\\ab12\\nota.md')
  expect(prompt.fills.at(-1)).toContain('mac:/nota.md')
  // 📥 goes across machines, copied or moved as the dialog said. What 📋 took there comes here by remote.py
  // (`pull`): a file, and a folder, which 📋 takes without the clipboard.
  await far.press({ key: 'explorer-drive:C:/' })
  await w.clock.advance(100)
  DIALOG.asked = []
  DIALOG.answer = 'move'
  REMOTE.moved = []
  await menuAct(far, 'paste', 'C:/Windows')
  await w.clock.advance(100)
  expect(DIALOG.asked).toEqual(['paste'])
  expect(REMOTE.moved).toEqual(['pull move mac /nota.md -> C:\\Windows\\nota.md'])
  expect(TOASTS.at(-1)).toBe('speedy-code: nota.md se movió a Windows.')
  DIALOG.asked = []
  await far.press({ key: 'explorer-drive:mac:/' })
  await w.clock.advance(100)
  await menuAct(far, 'copy', 'mac:/Users')
  await w.clock.advance(100)
  expect(TOASTS.at(-1)).toBe('speedy-code: la carpeta Users de mac está lista para pegar con 📥.')
  await far.press({ key: 'explorer-drive:C:/' })
  await w.clock.advance(100)
  DIALOG.answer = 'copy'
  PASTE.ran = []
  REMOTE.moved = []
  await menuAct(far, 'paste', 'C:/Windows')
  await w.clock.advance(100)
  expect(DIALOG.asked).toEqual(['paste dir'])
  expect(REMOTE.moved).toEqual(['pull copy mac /Users -> C:\\Windows\\Users'])
  expect(PASTE.ran).toEqual([])
  expect(TOASTS.at(-1)).toBe('speedy-code: Users se copió a Windows.')
  await far.press({ key: 'explorer-drive:mac:/' })
  await w.clock.advance(100)
  // Within the machine (`paste`): into another folder of it.
  DIALOG.answer = 'copy'
  REMOTE.tree['/tmp'] = []
  REMOTE.tree['/']?.push({ name: 'tmp', kind: 'dir', isLink: false })
  await toggle(far, 'mac:/')
  await toggle(far, 'mac:/')
  await w.clock.advance(100)
  await menuAct(far, 'paste', 'mac:/tmp')
  await w.clock.advance(100)
  expect(REMOTE.moved.at(-1)).toBe('paste copy mac /Users -> /tmp/Users')
  // What this machine holds goes there (`push`). What remote.py could not do is said.
  await far.press({ key: 'explorer-drive:C:/' })
  await w.clock.advance(100)
  await menuAct(far, 'copy', 'C:/Windows')
  await far.press({ key: 'explorer-drive:mac:/' })
  await w.clock.advance(100)
  await menuAct(far, 'paste', 'mac:/tmp')
  await w.clock.advance(100)
  expect(REMOTE.moved.at(-1)).toBe('push copy mac C:\\Windows -> /tmp/Windows')
  expect(TOASTS.at(-1)).toBe('speedy-code: Windows se copió a tmp.')
  REMOTE.says = 'error'
  await menuAct(far, 'paste', 'mac:/Users')
  await w.clock.advance(100)
  expect(TOASTS.at(-1)).toBe('speedy-code: no pude copiar Windows.')
  REMOTE.says = 'done'
  DIALOG.answer = 'cancel'
  REMOTE.tree['/']?.pop()
  delete REMOTE.tree['/tmp']
  await toggle(far, 'mac:/')
  await toggle(far, 'mac:/')
  await w.clock.advance(100)
  // ✏ and 🗑 work on another machine's files too, by remote.py (`rename`, `trash`), once the dialog asked;
  // the dialog shows the file as the explorer writes it.
  REMOTE.moved = []
  DIALOG.answer = `rename ${btoa('notas viejas.md')}`
  await menuAct(far, 'rename', 'mac:/nota.md')
  await w.clock.advance(100)
  expect(DIALOG.files.at(-1)).toBe('mac:/nota.md')
  expect(REMOTE.moved).toEqual(['rename mac /nota.md -> notas viejas.md'])
  expect(TOASTS.at(-1)).toBe('speedy-code: nota.md ahora se llama notas viejas.md.')
  // A name already there is refused, and nothing is asked of the machine.
  DIALOG.answer = `rename ${btoa('Users')}`
  await menuAct(far, 'rename', 'mac:/nota.md')
  await w.clock.advance(100)
  expect(REMOTE.moved.length).toBe(1)
  expect(TOASTS.at(-1)).toBe('speedy-code: ya hay un archivo Users en esa carpeta.')
  DIALOG.answer = 'delete'
  await menuAct(far, 'trash', 'mac:/nota.md')
  await w.clock.advance(100)
  expect(REMOTE.moved.at(-1)).toBe('trash mac /nota.md')
  expect(TOASTS.at(-1)).toBe('speedy-code: nota.md fue a la papelera.')
  REMOTE.says = 'error'
  await menuAct(far, 'trash', 'mac:/nota.md')
  await w.clock.advance(100)
  expect(TOASTS.at(-1)).toBe('speedy-code: no pude mandar nota.md a la papelera.')
  REMOTE.says = 'done'
  DIALOG.answer = 'cancel'
  // A machine with Windows shows its disks under its root, `mac:/D:`: a file in a disk's root goes to the
  // trash, and that disk's root is read again, the file's row gone, as in any other folder; renamed, too.
  REMOTE.tree['/']?.push({ name: 'D:', kind: 'dir', isLink: false })
  REMOTE.tree['/D:'] = [{ name: '.DS_Store', kind: 'file', isLink: false }, { name: 'fotos.zip', kind: 'file', isLink: false }]
  await toggle(far, 'mac:/')
  await toggle(far, 'mac:/')
  await toggle(far, 'mac:/D:')
  await w.clock.advance(100)
  expect(await farRows()).toContain('      .DS_Store')
  await far.pointer({ type: 'down', x: 10, y: (await treeProps(far))?.rows.findIndex(row => row.path === 'mac:/D:/.DS_Store') ?? -1, button: 'left', in: TREE_KEY })
  REMOTE.tree['/D:'] = [{ name: 'fotos.zip', kind: 'file', isLink: false }]
  DIALOG.answer = 'delete'
  await menuAct(far, 'trash', 'mac:/D:/.DS_Store')
  await w.clock.advance(100)
  expect(REMOTE.moved.at(-1)).toBe('trash mac /D:/.DS_Store')
  expect(REMOTE.asked.at(-1)).toEqual({ mode: 'list', host: 'mac', path: '/D:' })
  expect(await farRows()).toContain('      fotos.zip')
  expect(await farRows()).not.toContain('      .DS_Store')
  // The disk that held it is the row selected, and the one the path's row shows.
  expect((await farRows())[0]).toMatch(/D:$/)
  expect((await treeProps(far))?.pick?.path).toBe('mac:/D:')
  DIALOG.answer = `rename ${btoa('viaje.zip')}`
  await menuAct(far, 'rename', 'mac:/D:/fotos.zip')
  await w.clock.advance(100)
  expect(REMOTE.moved.at(-1)).toBe('rename mac /D:/fotos.zip -> viaje.zip')
  expect(REMOTE.asked.at(-1)).toEqual({ mode: 'list', host: 'mac', path: '/D:' })
  await toggle(far, 'mac:/D:')
  REMOTE.tree['/']?.pop()
  delete REMOTE.tree['/D:']
  await toggle(far, 'mac:/')
  await toggle(far, 'mac:/')
  await w.clock.advance(100)
  DIALOG.answer = 'cancel'
  // 📁 makes a folder there too, by remote.py (`mkdir`); the dialog shows the folder as the explorer writes it.
  REMOTE.moved = []
  DIALOG.answer = 'mkdir Rm90b3M='
  await menuAct(far, 'mkdir', 'mac:/Users')
  await w.clock.advance(100)
  expect(DIALOG.asked.at(-1)).toBe('mkdir dir')
  expect(DIALOG.files.at(-1)).toBe('mac:/Users')
  expect(REMOTE.moved).toEqual(['mkdir mac /Users/Fotos'])
  expect(TOASTS.at(-1)).toBe('speedy-code: se creó la carpeta Fotos en Users.')
  // On its disk's root too; a name taken there is said, and nothing is made.
  await menuAct(far, 'mkdir', 'mac:/')
  await w.clock.advance(100)
  expect(DIALOG.files.at(-1)).toBe('mac:/')
  expect(REMOTE.moved.at(-1)).toBe('mkdir mac /Fotos')
  DIALOG.answer = 'mkdir YW5h'
  await menuAct(far, 'mkdir', 'mac:/Users')
  await w.clock.advance(100)
  expect(REMOTE.moved.length).toBe(2)
  expect(TOASTS.at(-1)).toBe('speedy-code: ya hay un ana en esa carpeta.')
  DIALOG.answer = 'cancel'
  // A path of it pasted in the field opens the tree down to it.
  await typeField(far, 'mac:/Users/ana')
  await w.clock.advance(100)
  expect(REMOTE.asked.some(one => one.mode === 'stat' && one.path === '/Users/ana')).toBe(true)
  // The filter searches that machine, the folder shown: remote.py is asked, and what it found is drawn under it.
  FINDER.lines = [JSON.stringify({ paths: ['mac:/Users/ana/informe.pdf'], seen: 12, done: true, cut: false })]
  await typeField(far, '*.pdf')
  await w.clock.advance(100)
  expect(REMOTE.asked.at(-1)).toEqual({ mode: 'find', host: 'mac', pattern: '*.pdf', root: '/Users/ana' })
  expect((await farRows()).slice(5)).toEqual(['▾ ana', '    informe.pdf'])
  // A machine's disk opens at its person's folder, in the middle and marked; one with Windows, as `mac` here
  // said it was, at its root. Where each one opens is asked once.
  await far.post({ isClicked: true }, { in: 'speedy:explorer-unfilter:' })
  await far.unmount()
  REMOTE.hosts = ['studio']
  REMOTE.home = '/Users/ana'
  REMOTE.tree['/Users/ana'] = [{ name: 'apuntes.txt', kind: 'file', isLink: false }]
  await footer.post({ isClicked: true }, { in: 'speedy:place' })
  await w.clock.advance(100)
  await footer.post({ isClicked: true }, { in: 'speedy:place' })
  await w.clock.advance(100)
  const studio = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 48 }, surface: 'terminal' })
  await studio.press({ key: 'explorer-drive:studio:/' })
  for (let turn = 0; turn < 5; turn++) await w.clock.advance(100)
  expect(REMOTE.asked.some(one => one.mode === 'home' && one.host === 'studio')).toBe(true)
  expect((await explorerRows(studio)).map(row => row.text.replace(/ {2,}$/, '')).slice(5)).toEqual(['▾ studio:/', '  ▾ Users', '    ▾ ana', '        apuntes.txt', '    nota.md'])
  REMOTE.home = '/'
  delete REMOTE.tree['/Users/ana']
  REMOTE.hosts = []
  await studio.unmount()
  await footer.unmount()
})

test('filterRows, filterNote, filterLine, filterPattern and filterMoved: a filter’s tree holds the files found under their folders; a file renamed or trashed follows', () => {
  const state = { drives: ['/'], drive: '/', open: [], listed: {}, here: '/Users/ana', caseless: false, top: 0 }
  const filter = { pattern: 'a*.docx', paths: ['/Users/ana/b/acta 10.docx', '/Users/ana/b/acta 2.docx', '/Users/ana/Acta.docx'], seen: 1200, isBusy: true, isCut: false, closed: [] as string[] }
  const texts = (rows: ReturnType<typeof filterRows>) => rows.map(row => `${'  '.repeat(row.depth)}${row.kind === 'dir' ? (row.isOpen ? '▾ ' : '▸ ') : ''}${row.name}${row.isHere ? ' ●' : ''}`)
  expect(texts(filterRows(state, filter))).toEqual(['▾ /', '  ▾ Users', '    ▾ ana ●', '      ▾ b', '        acta 2.docx', '        acta 10.docx', '      Acta.docx'])
  expect(texts(treeRows({ ...state, filter: { ...filter, closed: ['/Users/ana/b'] } }))).toEqual(['▾ /', '  ▾ Users', '    ▾ ana ●', '      ▸ b', '      Acta.docx'])
  expect(texts(filterRows(state, { ...filter, paths: [] }))).toEqual(['▾ /', '  buscando…'])
  expect(texts(filterRows(state, { ...filter, paths: [], isBusy: false }))).toEqual(['▾ /', '  (nada coincide)'])
  expect(texts(filterRows(state, { ...filter, paths: ['/a.docx'], isCut: true }))).toEqual(['▾ /', '  a.docx', '  … hay más: son los primeros 1'])
  expect(filterNote(filter)).toBe(' a*.docx: 3 archivos, buscando… (1.200 vistos) ')
  expect(filterNote({ ...filter, paths: ['/a.docx'], isBusy: false })).toBe(' a*.docx: 1 archivo ')
  expect(filterNote({ ...filter, paths: ['/a.docx'], isBusy: false, isPaused: true })).toBe(' a*.docx: 1 archivo, en pausa ')
  expect(filterLine('{"paths": ["C:/a.pdf", 3], "seen": 12, "done": true, "cut": true}')).toEqual({ paths: ['C:/a.pdf'], seen: 12, isDone: true, isCut: true })
  expect(filterLine('{"paths": [], "seen": 5}')).toEqual({ paths: [], seen: 5, isDone: false, isCut: false })
  expect(filterLine('Traceback')).toBeUndefined()
  expect(filterPattern('  "*.pdf" ')).toBe('*.pdf')
  expect(filterPattern('   ')).toBe('')
  expect(filterMoved({ ...state, filter }, '/Users/ana/b', '/Users/ana/c').filter?.paths).toEqual(['/Users/ana/c/acta 10.docx', '/Users/ana/c/acta 2.docx', '/Users/ana/Acta.docx'])
  expect(filterMoved({ ...state, filter }, '/Users/ana/Acta.docx').filter?.paths).toEqual(['/Users/ana/b/acta 10.docx', '/Users/ana/b/acta 2.docx'])
  expect(filterMoved(state, '/Users/ana/Acta.docx')).toBe(state)
  // A file pasted shows in the filter's tree when its name matches the pattern, as find_files.py matches it.
  expect(filterAdded({ ...state, filter }, '/Users/ana/acta 3.docx').filter?.paths).toEqual([...filter.paths, '/Users/ana/acta 3.docx'])
  expect(filterAdded({ ...state, filter }, '/Users/ana/foto.jpg').filter?.paths).toEqual(filter.paths)
  expect(filterAdded({ ...state, filter }, filter.paths[0] ?? '').filter?.paths).toEqual(filter.paths)
  expect(filterAdded(state, '/Users/ana/acta 3.docx')).toBe(state)
  expect([filterMatches('*.dll', 'SyncFusion.XlsIO.Base (2).DLL'), filterMatches('sync', 'SyncFusion.dll'), filterMatches('a?c.txt', 'abc.txt'), filterMatches('*.pdf', 'a.pdf.txt')]).toEqual([true, true, true, false])
})

test('filterFolder: a filter searches the folder the path’s row shows; a file selected, the folder it is in; its tree starts there', () => {
  const listed = { '/Users/ana': { entries: [{ name: 'b', kind: 'dir' as const }, { name: 'nota.txt', kind: 'file' as const }], left: 0 } }
  const state = { drives: ['/'], drive: '/', open: [], listed, here: '/Users/ana', caseless: false, top: 0 }
  expect(filterFolder(state)).toBe('/Users/ana')
  expect(filterFolder({ ...state, picked: '/Users/ana/b' })).toBe('/Users/ana/b')
  expect(filterFolder({ ...state, picked: '/Users/ana/nota.txt' })).toBe('/Users/ana')
  expect(filterFolder({ ...state, picked: '/' })).toBe('/')
  // With a filter on, a file it found leaves the search in the folder it had; a folder takes it there.
  const filter = { pattern: '*.docx', folder: '/Users/ana', paths: ['/Users/ana/b/acta.docx', '/Users/ana/b/'], seen: 3, isBusy: false, isCut: false, closed: [] as string[] }
  expect(filterFolder({ ...state, picked: '/Users/ana/b/acta.docx', filter })).toBe('/Users/ana')
  expect(filterFolder({ ...state, picked: '/Users/ana/b', filter: { ...filter, rests: '/Users/ana/b' } })).toBe('/Users/ana')
  expect(filterFolder({ ...state, picked: '/Users/ana/b', filter })).toBe('/Users/ana/b')
  // The next filter goes on from there: the same row left selected is still no place the person went to.
  const found = { ...state, picked: '/Users/ana/b/acta.docx', filter }
  const next = filterStarted(found, '*.txt', filterFolder(found))
  expect(filterFolder(next)).toBe('/Users/ana')
  expect(filterFolder(filterStarted(next, '*.md', filterFolder(next)))).toBe('/Users/ana')
  const rested = { ...state, picked: '/Users/ana/b', filter: { ...filter, rests: '/Users/ana/b' } }
  expect(filterFolder(filterStarted(rested, '*.txt', '/Users/ana'))).toBe('/Users/ana')
  // With no filter, that file is known as one though its folder was never listed: the folder it is in.
  expect(filterFolder(filterEnded(found))).toBe('/Users/ana/b')
  expect(filterFolder(filterEnded(next))).toBe('/Users/ana/b')
  expect(filterEnded(found)).toMatchObject({ filter: undefined, cleared: 1 })
  // The session's folder on another disk: the whole disk shown.
  expect(filterFolder({ ...state, drives: ['/', 'mac:/'], drive: 'mac:/' })).toBe('mac:/')
  // The tree starts at the folder searched, and holds nothing from outside it.
  const texts = (rows: ReturnType<typeof filterRows>) => rows.map(row => `${'  '.repeat(row.depth)}${row.kind === 'dir' ? (row.isOpen ? '▾ ' : '▸ ') : ''}${row.name}${row.isHere ? ' ●' : ''}`)
  expect(texts(filterRows(state, { ...filter, paths: ['/Users/ana/b/acta.docx', '/Users/luz/otra.docx'] }))).toEqual(['▾ ana ●', '  ▾ b', '    acta.docx'])
  expect(texts(filterRows(state, { ...filter, paths: [] }))).toEqual(['▾ ana ●', '  (nada coincide)'])
  // A file pasted outside it is not the filter's; one inside is.
  expect(filterAdded({ ...state, filter }, '/Users/luz/otra.docx').filter?.paths).toEqual(filter.paths)
  expect(filterAdded({ ...state, filter }, '/Users/ana/otra.docx').filter?.paths).toEqual([...filter.paths, '/Users/ana/otra.docx'])
  // The folder searched renamed: the filter follows it.
  expect(filterMoved({ ...state, filter }, '/Users/ana', '/Users/eva').filter).toMatchObject({ folder: '/Users/eva', paths: ['/Users/eva/b/acta.docx', '/Users/eva/b/'] })
  // In the trash, it or one over it: there is nothing left to filter.
  expect(filterMoved({ ...state, filter }, '/Users/ana')).toMatchObject({ filter: undefined, cleared: 1 })
  expect(filterMoved({ ...state, filter }, '/Users')).toMatchObject({ filter: undefined, cleared: 1 })
})

test('matchSpans: what of a name a filter’s pattern matched, for the tree to mark', () => {
  // The pattern's own letters, not what `*` and `?` stood for; whatever the case.
  expect(matchSpans('*.pdf', 'informe.pdf')).toEqual([[7, 11]])
  expect(matchSpans('*.PDF', 'Guía.pdf')).toEqual([[4, 8]])
  expect(matchSpans('a*.docx', 'acta final.docx')).toEqual([[0, 1], [10, 15]])
  expect(matchSpans('a?c', 'abc')).toEqual([[0, 1], [2, 3]])
  // A pattern with neither is a part of the name: where it first is.
  expect(matchSpans('nota', 'mis notas y notas.txt')).toEqual([[4, 8]])
  expect(matchSpans(' (v2).txt ', 'informe (v2).txt')).toEqual([[8, 16]])
  // A name the pattern does not match has nothing marked; nor has any name with an empty pattern, or with * alone.
  expect([matchSpans('*.pdf', 'informe.txt'), matchSpans('', 'informe.txt'), matchSpans('*', 'informe.txt')]).toEqual([[], [], []])
})

test('a pattern with / or \\ before or after it, \\videos, videos\\, /videos or videos/, filters the folders by that name: it is no path to go to', () => {
  for (const text of ['\\videos', 'videos\\', '/videos', 'videos/', ' videos/ ', '"videos/"']) {
    expect(folderPattern(text)).toBe('videos')
    expect(isPathText(text)).toBe(false)
  }
  expect(['videos', '*.mp4', 'C:\\', '/', 'mac:/', 'a/b', '/Users/ana', '~/', '../'].map(folderPattern)).toEqual(Array(9).fill(undefined))
  const state = { drives: ['/'], drive: '/', open: [], listed: {}, here: '/Users/ana', caseless: false, top: 0 }
  const filter = { pattern: 'videos/', paths: ['/Users/ana/Videos', '/Users/ana/Videos/videos viejos', '/srv/videos'], seen: 40, isBusy: false, isCut: false, closed: [] as string[] }
  const texts = (rows: ReturnType<typeof filterRows>) => rows.map(row => `${'  '.repeat(row.depth)}${row.kind === 'dir' ? (row.isOpen ? '▾ ' : '▸ ') : ''}${row.name}${row.isHere ? ' ●' : ''}`)
  // The folders found, under the folders down to each; one that holds no other found shows closed.
  expect(texts(filterRows(state, filter))).toEqual(['▾ /', '  ▾ srv', '    ▸ videos', '  ▾ Users', '    ▾ ana ●', '      ▾ Videos', '        ▸ videos viejos'])
  expect(texts(filterRows(state, { ...filter, paths: [] }))).toEqual(['▾ /', '  (ninguna carpeta coincide)'])
  expect(filterNote(filter)).toBe(' videos/: 3 carpetas ')
  expect(filterNote({ ...filter, paths: ['/srv/videos'] })).toBe(' videos/: 1 carpeta ')
  // A folder pasted shows when its name matches; a file never does, nor a folder in a filter of files.
  // A folder pasted shows when its name matches, said with `/` at its end; a file never does in a filter of folders.
  expect(filterAdded({ ...state, filter }, '/tmp/mis videos', 'dir').filter?.paths).toEqual([...filter.paths, '/tmp/mis videos/'])
  expect(filterAdded({ ...state, filter }, '/tmp/videos.mp4').filter?.paths).toEqual(filter.paths)
  // A filter of files finds the folders by their names too.
  expect(filterAdded({ ...state, filter: { ...filter, pattern: '*.mp4' } }, '/tmp/clips.mp4', 'dir').filter?.paths).toEqual([...filter.paths, '/tmp/clips.mp4/'])
})

test('patterns joined with && all match a name, with || either does, && first; each part keeps what it finds alone', () => {
  expect(filterTerms(' boca && *.videos || "gol/" ||  && ')).toEqual([['boca', '*.videos'], ['gol/']])
  expect(filterTerms('*.pdf')).toEqual([['*.pdf']])
  expect(filterTerms('  ')).toEqual([])
  // A file's name or a folder's: a kind's part finds files alone, a folder's part folders alone.
  const finds = (pattern: string) => [['la boca.mp4', false], ['la boca.mp3', false], ['gol', true], ['gol', false], ['boca', true]].map(([name, isDir]) => patternMatches(pattern, name as string, isDir as boolean))
  expect(finds('boca && *.videos || gol/')).toEqual([true, false, true, false, false])
  expect(finds('boca || gol')).toEqual([true, true, true, true, true])
  expect(finds('boca && gol')).toEqual([false, false, false, false, false])
  expect(finds('boca')).toEqual([true, true, false, false, true])
  // A filter of folders alone: each of its || parts has a folder's.
  expect([findsFoldersOnly('videos/'), findsFoldersOnly('videos/ || fotos/'), findsFoldersOnly('videos/ || *.pdf'), findsFoldersOnly('*.pdf'), findsFoldersOnly('')]).toEqual([true, true, false, false, false])
  // What is marked: what each part of the || parts that match found, those that touch made one.
  expect(patternSpans('boca && *.videos', 'la boca.mp4', false)).toEqual([[3, 11]])
  expect(patternSpans('gol || boca', 'gol.txt', false)).toEqual([[0, 3]])
  expect(patternSpans('gol && boca', 'gol de boca.txt', false)).toEqual([[0, 3], [7, 11]])
  expect(patternSpans('videos/ || x', 'mis videos', true)).toEqual([[4, 10]])
  expect(patternSpans('gol && boca', 'gol.txt', false)).toEqual([])
  // Joined patterns are no path to go to, though a part has a `/`.
  expect([isPathText('videos/ || fotos/'), isPathText('a && b/'), isPathText('C:/Users'), isPathText('a || b')]).toEqual([false, false, true, false])
  // && or || at the end of the field's text, for the next pattern; one there already is changed for the other.
  expect([joinedField('boca', '&&'), joinedField('boca && ', '||'), joinedField('boca ||', '&&'), joinedField('a && b', '&&'), joinedField('', '&&'), joinedField('  ', '||')]).toEqual(['boca && ', 'boca || ', 'boca && ', 'a && b && ', '', '  '])
  // A filter's tree and its rule with joined patterns: folders alone when each part is a folder's.
  const state = { drives: ['/'], drive: '/', open: [], listed: {}, here: '/Users/ana', caseless: false, top: 0 }
  const filter = { pattern: 'videos/ || fotos/', paths: ['/Users/ana/videos/', '/Users/ana/fotos/'], seen: 40, isBusy: false, isCut: false, closed: [] as string[] }
  expect(filterNote(filter)).toBe(' videos/ || fotos/: 2 carpetas ')
  expect(filterRows(state, { ...filter, paths: [] }).map(row => row.name)).toEqual(['/', '(ninguna carpeta coincide)'])
  // A file or a folder pasted shows when the whole pattern matches its name.
  const either = { ...filter, pattern: 'boca && *.videos || gol/', paths: [] as string[] }
  expect(filterAdded({ ...state, filter: either }, '/tmp/la boca.mp4').filter?.paths).toEqual(['/tmp/la boca.mp4'])
  expect(filterAdded({ ...state, filter: either }, '/tmp/boca.txt').filter?.paths).toEqual([])
  expect(filterAdded({ ...state, filter: either }, '/tmp/gol', 'dir').filter?.paths).toEqual(['/tmp/gol/'])
  expect(filterAdded({ ...state, filter: either }, '/tmp/gol').filter?.paths).toEqual([])
})

test('*.imagenes, *.videos and *.audios filter every picture, video or sound by its extension, and no folder', () => {
  expect([kindTypes('*.imagenes')?.has('heic'), kindTypes(' *.Imágenes ')?.has('png'), kindTypes('*.VIDEOS')?.has('mkv'), kindTypes('*.audio')?.has('tta'), kindTypes('*.fotos')?.has('jpg'), kindTypes('*.musica')?.has('mp3')]).toEqual([true, true, true, true, true, true])
  expect([kindTypes('*.pdf'), kindTypes('videos'), kindTypes('videos/'), kindTypes('*videos')]).toEqual([undefined, undefined, undefined, undefined])
  // A video is not a sound, nor a sound a video.
  expect([kindTypes('*.audios')?.has('mp4'), kindTypes('*.videos')?.has('mp3')]).toEqual([false, false])
  expect(['gol.MP4', 'clip.mkv', 'tema.mp3', 'foto.jpg', 'videos', 'mp4'].map(name => filterMatches('*.videos', name))).toEqual([true, true, false, false, false, false])
  // A TypeScript declaration is no video, though `.mts` is one's.
  expect([filterMatches('*.videos', 'index.d.mts'), filterMatches('*.videos', 'boda.MTS')]).toEqual([false, true])
  // What is marked is the extension.
  expect(matchSpans('*.videos', 'gol de boca.mp4')).toEqual([[11, 15]])
  expect(matchSpans('*.videos', 'tema.mp3')).toEqual([])
  const state = { drives: ['/'], drive: '/', open: [], listed: {}, here: '/Users/ana', caseless: false, top: 0 }
  const filter = { pattern: '*.videos', paths: ['/Users/ana/gol.mp4'], seen: 40, isBusy: false, isCut: false, closed: [] as string[] }
  expect(filterAdded({ ...state, filter }, '/tmp/clip.webm').filter?.paths).toEqual(['/Users/ana/gol.mp4', '/tmp/clip.webm'])
  expect(filterAdded({ ...state, filter }, '/tmp/videos.mp4', 'dir').filter?.paths).toEqual(['/Users/ana/gol.mp4'])
  expect(filterAdded({ ...state, filter }, '/tmp/tema.mp3').filter?.paths).toEqual(['/Users/ana/gol.mp4'])
})

test('a filter of files finds the folders by their names too; a folder that holds nothing found opens with all it holds, the filter staying on', () => {
  const state = { drives: ['/'], drive: '/', open: [], here: '/Users/ana', caseless: false, top: 0,
    listed: { '/srv/boca': { entries: [{ name: 'fotos', kind: 'dir' as const }, { name: 'gol.mp4', kind: 'file' as const }], left: 0 } } }
  const filter = { pattern: 'boca', paths: ['/srv/boca/', '/Users/ana/la boca.mp4'], seen: 40, isBusy: false, isCut: false, closed: [] as string[] }
  const texts = (rows: ReturnType<typeof filterRows>) => rows.map(row => `${'  '.repeat(row.depth)}${row.kind === 'dir' ? (row.isOpen ? '▾ ' : '▸ ') : ''}${row.name}${row.isMatch ? ' *' : ''}`)
  // A folder found shows closed; what was found is marked (*).
  expect(texts(filterRows(state, filter))).toEqual(['▾ /', '  ▾ srv', '    ▸ boca *', '  ▾ Users', '    ▾ ana', '      la boca.mp4 *'])
  expect(filterNote(filter)).toBe(' boca: 1 archivo y 1 carpeta ')
  expect(filterNote({ ...filter, paths: ['/Users/ana/la boca.mp4'] })).toBe(' boca: 1 archivo ')
  expect(filterNote({ ...filter, paths: ['/srv/boca/'] })).toBe(' boca: 1 carpeta ')
  expect(texts(filterRows(state, { ...filter, paths: [], isBusy: false }))).toEqual(['▾ /', '  (nada coincide)'])
  // Opened by a press: all it holds, as the disk lists it, under it.
  expect(texts(filterRows(state, { ...filter, opened: ['/srv/boca'] }))).toEqual(['▾ /', '  ▾ srv', '    ▾ boca *', '      ▸ fotos', '      gol.mp4', '  ▾ Users', '    ▾ ana', '      la boca.mp4 *'])
  // Renamed, a folder found follows, still a folder.
  expect(filterMoved({ ...state, filter }, '/srv/boca', '/srv/BOCA JRS').filter?.paths).toEqual(['/srv/BOCA JRS/', '/Users/ana/la boca.mp4'])
})

test('isPathText and crumbsOf: the explorer’s one field tells a path from a pattern; the path’s row fits its folders to its width', () => {
  // A path has a separator, or is a disk: the tree goes to it. Anything else is a filter's pattern.
  expect(['D:\\Excel\\rand.xlsx', ' "C:/Users/ana" ', 'src/app.ts', 'D:', 'mac:', 'mac:/Users/ana', '@C:\\x.md', '/Users/ana'].map(isPathText)).toEqual([true, true, true, true, true, true, true, true])
  expect(['*.pdf', 'a*.docx', 'notas', 'notas.txt', '', '  '].map(isPathText)).toEqual([false, false, false, false, false, false])
  // Each folder from the disk down, ` › ` between them, each with the cell it starts at.
  const all = crumbsOf('C:/Users/ana/docs', 'C:/', 40)
  expect(all.map(part => part.text).join('')).toBe(' C: › Users › ana › docs')
  expect(all.filter(part => part.path).map(part => [part.path, part.at, part.width])).toEqual([['C:/', 1, 2], ['C:/Users', 6, 5], ['C:/Users/ana', 14, 3], ['C:/Users/ana/docs', 20, 4]])
  // Too long for its row: the disk, …, and the last folders that fit.
  expect(crumbsOf('C:/Users/ana/docs/informes/2025', 'C:/', 30).map(part => part.text).join('')).toBe(' C: › … › informes › 2025')
  expect(crumbsOf('C:/Users/ana/docs/informes/2025', 'C:/', 30).filter(part => part.path).map(part => part.path)).toEqual(['C:/', 'C:/Users/ana/docs/informes', 'C:/Users/ana/docs/informes/2025'])
  // Not even the last one fits: it is cut.
  expect(crumbsOf('C:/Users/un_nombre_muy_largo_de_carpeta', 'C:/', 20).map(part => part.text).join('')).toBe(' C: › … › un_nombre…')
  expect(crumbsOf('C:/un_nombre_muy_largo_de_carpeta', 'C:/', 16).map(part => part.text).join('')).toBe(' C: › un_nombre…')
  // A disk's root is the disk alone; another machine's path starts at its disk.
  expect(crumbsOf('D:/', 'D:/', 40).map(part => part.text).join('')).toBe(' D:')
  expect(crumbsOf('mac:/Users/ana', 'mac:/', 40).map(part => part.text).join('')).toBe(' mac › Users › ana')
})

test('pastedPath: a path as pasted in the explorer’s field, quotes, spaces and a mention’s @ off, with / for \\', () => {
  expect(pastedPath(' "D:\\Excel\\rand.xlsx" ')).toBe('D:/Excel/rand.xlsx')
  expect(pastedPath('@C:\\Users\\test\\')).toBe('C:/Users/test')
  expect(pastedPath('d:')).toBe('d:/')
  expect(pastedPath('D:\\')).toBe('D:/')
  expect(pastedPath("'/Users/ana/notas.md'")).toBe('/Users/ana/notas.md')
  expect(pastedPath('/')).toBe('/')
  expect([pastedPath('mac:'), pastedPath('mac:/'), pastedPath('mac:/Users/ana/')]).toEqual(['mac:/', 'mac:/', 'mac:/Users/ana'])
  expect(pastedPath('   ')).toBe('')
})

test('windowTop: the first tree row in the window, kept so the last row stays at the bottom; just opened, the session’s folder in the middle', () => {
  const rows = Array.from({ length: 20 }, (_, i) => ({ path: `C:/${i}`, name: String(i), depth: 1, kind: 'dir' as const, isOpen: false, isHere: i === 12 }))
  expect(windowTop(rows, -1, 6)).toBe(9)
  expect(windowTop(rows, 0, 6)).toBe(0)
  expect(windowTop(rows, 30, 6)).toBe(14)
  expect(windowTop(rows.slice(0, 4), 2, 6)).toBe(0)
  expect(windowTop(rows.map(row => ({ ...row, isHere: false })), -1, 6)).toBe(0)
  expect(windowTop(rows.map((row, i) => ({ ...row, isHere: i === 19 })), -1, 6)).toBe(14)
  // A path found by the field is put in the middle before the session's folder.
  expect(windowTop(rows.map((row, i) => ({ ...row, isFound: i === 4 })), -1, 6)).toBe(1)
})

test('wheeledTop: the wheel moves the tree by its step and stops at the first row and at the last', () => {
  const rows = Array.from({ length: 20 }, (_, i) => ({ path: `C:/${i}`, name: String(i), depth: 1, kind: 'dir' as const, isOpen: false, isHere: i === 12 }))
  expect(wheeledTop(rows, 6, 3, 6)).toBe(9)
  expect(wheeledTop(rows, 6, -3, 6)).toBe(3)
  expect(wheeledTop(rows, 13, 3, 6)).toBe(14)
  // Just opened (-1), it moves from where the session's folder put it.
  expect(wheeledTop(rows, -1, -3, 6)).toBe(6)
  // One or two rows from the top, a step up stops at the first row: a row before it is what the tree takes
  // for "the session's folder in the middle", and the tree jumped back down there.
  expect(wheeledTop(rows, 1, -3, 6)).toBe(0)
  expect(wheeledTop(rows, 2, -3, 6)).toBe(0)
})

test('⚙ → Claude Code: Code Mode is off until switched on; the switch writes the settings, says it applies next time, and switches it off again', { timeoutMs: 30000 }, async ($, on) => {
  CODE_MODE.on = false
  CODE_MODE.ran = []
  try {
    const { ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' } })
    await ui.post({ isClicked: true }, { in: 'speedy:settings' })
    const band = await $.ui.mount(BAND)
    await band.press({ key: 'settings:claude' })
    expect((await band.find({ type: 'Text', text: /^Apagado$/ }))?.text).toBe('Apagado')
    // Only read so far: nothing written to the settings.
    expect(CODE_MODE.ran.every(action => action === 'status')).toBe(true)
    await band.press({ key: 'claude:code-mode' })
    expect(CODE_MODE.ran.at(-1)).toBe('on')
    expect((await band.find({ type: 'Text', text: /^Encendido$/ }))?.text).toBe('Encendido')
    expect(TOASTS.at(-1)).toBe('speedy-code: Code Mode encendido; se aplica la próxima vez que abras Claude Code.')
    await band.press({ key: 'claude:code-mode' })
    expect(CODE_MODE.ran.at(-1)).toBe('off')
    expect((await band.find({ type: 'Text', text: /^Apagado$/ }))?.text).toBe('Apagado')
    await band.unmount()
    await ui.unmount()
  } finally {
    CODE_MODE.on = false
    CODE_MODE.ran = []
  }
})

test('cutCells and explorerColumns: a name keeps to its row, cut with …; the explorer asks a little more than a third of the terminal', () => {
  expect(cutCells('notas.txt', 20)).toBe('notas.txt')
  expect(cutCells('guia_fundamentos_javascript_mouredevpro.pdf', 20)).toBe('guia_fundamentos_ja…')
  expect(cells(cutCells('01-01-Qué es RAG y por qué es importante.mp4', 12))).toBeLessThanOrEqual(12)
  expect(cells(cutCells('漢字漢字漢字漢字', 7))).toBeLessThanOrEqual(7)
  expect(explorerColumns(0)).toBe(44)
  expect(explorerColumns(100)).toBe(44)
  expect(explorerColumns(230)).toBe(69)
})

test('fromBase64Utf8 and fileMention: what the viewer copied, read back; a file as a prompt mentions it', () => {
  expect(fromBase64Utf8('aG9sYSDDsQ==')).toBe('hola ñ')
  expect(fromBase64Utf8('TMOtbmVhIDEKTMOtbmVhIDI=')).toBe('Línea 1\nLínea 2')
  expect(fromBase64Utf8('')).toBe('')
  expect(fromBase64Utf8('no es base64!')).toBe('')
  expect(fileMention('C:\\Users\\test\\notas.txt')).toBe('@C:\\Users\\test\\notas.txt')
  expect(fileMention('C:\\Mis Cosas\\notas.txt')).toBe('@"C:\\Mis Cosas\\notas.txt"')
})

test('the explorer docked beside the transcript gives its columns back to the footer, and takes them again when it closes', { timeoutMs: 30000 }, async ($, on) => {
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.close', () => ({ value: undefined }))
  on('ui.panes', () => ({ value: [{ id: 'speedy-code-explorer', title: 'Explorador', isShown: true, isFocused: false, isPlaced: true }] }))
  on('session.cwd', () => ({ value: 'C:/Users/test/proyectos' }))
  const { w, ui } = await footerSession($, on, { picks: { es: 'es-AR-ElenaNeural', active: 'es' }, socials: { github: 'octo' } })
  await w.clock.advance(100)
  await ui.unmount()
  const has = async (view: { find: typeof ui.find }, key: string) => view.find({ type: 'Text', in: key }).then(found => found !== undefined, () => false)
  // 110 columns of transcript: the footer alone would send controls to ⋯.
  const alone = await $.ui.mount({ ...FOOTER, viewport: { columns: 110, rows: 30 } })
  expect(await has(alone, 'speedy:more')).toBe(true)
  await alone.unmount()
  // The explorer docked, 80 columns wide: the footer runs the whole 191 columns, all its controls in sight.
  const pane = await $.ui.mount({ ...PANE, requestId: 'speedy-code-explorer', props: { ...PANE.props, title: 'Explorador', bodyColumns: 80, placement: 'dock' }, surface: 'terminal' })
  const docked = await $.ui.mount({ ...FOOTER, viewport: { columns: 110, rows: 30 } })
  expect(await has(docked, 'speedy:more')).toBe(false)
  expect(await has(docked, 'speedy:socials')).toBe(true)
  await docked.unmount()
  // Closed by the footer's folder: the width is the transcript's again.
  await pane.unmount()
  const closing = await $.ui.mount({ ...FOOTER, viewport: { columns: 110, rows: 30 } })
  await closing.post({ isClicked: true }, { in: 'speedy:place' })
  await closing.unmount()
  const after = await $.ui.mount({ ...FOOTER, viewport: { columns: 110, rows: 30 } })
  expect(await has(after, 'speedy:more')).toBe(true)
  await after.unmount()
})

test('popupPaste: what a popup copied goes into the prompt between two line breaks, never doubled at its end', () => {
  expect(popupPaste('hola ñ')).toBe('\nhola ñ\n')
  expect(popupPaste('línea 1\nlínea 2\n\n')).toBe('\nlínea 1\nlínea 2\n')
})

test('badFileName: a new name is refused empty, as . or .., or with a folder separator or a character Windows forbids', () => {
  expect(badFileName('apuntes.txt')).toBe('')
  expect(badFileName('año 2026 (copia).md')).toBe('')
  expect(badFileName('  ')).toBe('el nombre está vacío')
  expect(badFileName('..')).toBe('ese nombre no es válido')
  for (const name of ['a/b', 'a\\b', 'a:b', 'a*b', 'a?b', 'a"b', 'a<b', 'a>b', 'a|b']) expect([name, badFileName(name)]).toEqual([name, 'el nombre no puede tener \\ / : * ? " < > |'])
})

test('infoRowsOf, infoText and toBase64Utf8: what file_info.py said, as the Info dialog and Copiar take it', () => {
  // Its last line is the answer; a value of more than one line is one line; what is no row is left out.
  expect(infoRowsOf('ruido\r\n{"rows": [["Nombre", "a\\tb\\nc.txt"], ["Tama\\u00f1o", "13 bytes"], ["solo"], [1, 2]]}\r\n')).toEqual([['Nombre', 'a b c.txt'], ['Tamaño', '13 bytes']])
  expect([infoRowsOf('{"error": "no path"}'), infoRowsOf(''), infoRowsOf('no es JSON')]).toEqual([[], [], []])
  expect(infoText([['Nombre', 'a.txt'], ['Tipo', 'Texto']])).toBe('Nombre: a.txt\nTipo: Texto')
  // The dialog is given its rows in Base64 of UTF-8: they come back whole, accents and all.
  for (const text of ['', 'a', 'ab', 'abc', 'Tamaño\t1,5 MB\nÚltimo acceso\thace 1 año ✓']) expect(fromBase64Utf8(toBase64Utf8(text))).toBe(text)
  expect(toBase64Utf8('hola ñ')).toBe('aG9sYSDDsQ==')
})
