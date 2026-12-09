"""What speedy's buttons do for agy, apart from the window: the narrator, the histories, the capture, the
pen. They call the same scripts Claude Code's speedy calls (plugins/speedy-code/hooks) with the same
settings and folders, so a voice, a copy or a narration is the same in both."""
import base64
import datetime
import json
import os
import re
import subprocess
import sys
import threading
import uuid

HOOKS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hooks')
# speedy's own folders, as Claude Code's speedy keeps them; SPEEDY_AGY_DATA puts them elsewhere (a test's scratch).
LOCAL = os.environ.get('SPEEDY_AGY_DATA') or os.path.join(
    os.environ.get('LOCALAPPDATA') or os.path.join(os.path.expanduser('~'), '.cache'), 'speedy-code')
# The folders Claude Code's speedy keeps them in (register.tsx: CLIPBOARD_DIR, HISTORY_DIR, the captures').
CLIPBOARD_DIR = os.path.join(LOCAL, 'clipboard')
AUDIO_DIR = os.path.join(LOCAL, 'audio')
SHOTS_DIR = os.path.join(LOCAL, 'shots')
# Where a narration's pause word is left for speak.ps1 and play.ps1 (register.tsx: CONTROL_DIR).
CONTROL_DIR = os.path.join(os.path.expanduser('~'), '.claude', 'speedy-code')
CLAUDE_STORE = os.path.join(os.path.expanduser('~'), '.claude', 'plugins', 'store')
# The conversations agy keeps: each one's steps, as agy writes them, in its transcript.
AGY_BRAIN = os.path.join(os.path.expanduser('~'), '.gemini', 'antigravity-cli', 'brain')

APP_NAME = 'Antigravity'
DEFAULT_LANG = 'es'
DEFAULT_PICKS = {'es': 'es-AR-ElenaNeural'}
SPEED = 1.3
SHORT_ANSWER = 3000
WHOLE_READ = 8000
HISTORY_LENGTH = 10
HISTORY_NAME_LENGTH = 40
SHOT_WAIT = 60
NO_WINDOW = 0x08000000

LANGUAGES = {'es': 'Spanish', 'en': 'English', 'fr': 'French', 'it': 'Italian', 'pt': 'Portuguese',
             'ru': 'Russian', 'zh': 'Chinese', 'ar': 'Arabic', 'hi': 'Hindi', 'bn': 'Bengali', 'ur': 'Urdu'}
STOPWORDS = {
    'es': ['el', 'la', 'que', 'de', 'y', 'en', 'los', 'las', 'es', 'por', 'con', 'una', 'para', 'del', 'se'],
    'en': ['the', 'and', 'is', 'of', 'to', 'you', 'it', 'that', 'with', 'for', 'this', 'are'],
    'pt': ['não', 'você', 'é', 'uma', 'com', 'os', 'do', 'da', 'que', 'para', 'em', 'são'],
    'fr': ['le', 'les', 'est', 'et', 'une', 'des', 'vous', 'pas', 'pour', 'dans', 'que', 'sur'],
    'it': ['il', 'gli', 'che', 'di', 'non', 'per', 'sono', 'della', 'questo', 'anche', 'come', 'più'],
}

# The pen, as Claude Code's asks Groq (register.tsx: POLISH_MODEL, POLISH_SYSTEM).
POLISH_MODEL = 'openai/gpt-oss-120b'
POLISH_SYSTEM = """You clean up a message a developer is about to send to an AI coding assistant. It was dictated to a microphone and transcribed, typed by hand, or both.

Return the same message, improved:
- Fix grammar, spelling, punctuation and syntax.
- Fix words the transcription most likely misheard, using the context: technical terms above all (pitest -> pytest, empoint -> endpoint, log de React -> hook de React, use effect -> useEffect).
- Put spoken thoughts in a clear, logical order; drop fillers, repetitions and false starts.
- Keep every marker like [[1]] exactly as it is, where it belongs in the message: it stands for an attached image or text.
- Keep the person's language, voice and register (rioplatense Spanish stays rioplatense) and keep English technical terms in English.
- Keep every request, detail, name, path, number and piece of code. Add nothing, answer nothing, explain nothing.

Answer with the improved message alone: no quotes, no preamble, no notes."""
# What a narration asks the model, as Claude Code asks Haiku and OpenCode Groq (register.tsx: narrationOf).
NARRATION_SYSTEM = ('You turn an assistant reply into text a speech synthesizer reads aloud. Plain sentences only: '
                    'no markdown, lists, emojis or code; no URLs, file paths or hashes spelled out. Answer with the '
                    'text alone.')


# ---- Processes ----------------------------------------------------------------------------------------


def python():
    """The mod's Python, the one every script of hooks/ runs in."""
    venv = os.path.join(os.path.expanduser('~'), '.claude', 'speedy-code', 'venv', 'Scripts', 'python.exe')
    return venv if os.path.exists(venv) else sys.executable


def powershell():
    """Windows PowerShell by its path: `powershell` on the PATH can be PowerShell 7, whose popups never show."""
    own = os.path.join(os.environ.get('SystemRoot', r'C:\Windows'), 'System32', 'WindowsPowerShell', 'v1.0',
                       'powershell.exe')
    return own if os.path.exists(own) else 'powershell'


def script(name, sta=False):
    return [powershell(), '-NoProfile', '-NonInteractive'] + (['-STA'] if sta else []) + [
        '-ExecutionPolicy', 'Bypass', '-File', os.path.join(HOOKS, name)]


def spawn(argv, env=None, stdin=False):
    full = dict(os.environ)
    full.update(env or {})
    full.setdefault('PYTHONIOENCODING', 'utf-8')
    return subprocess.Popen(argv, stdin=subprocess.PIPE if stdin else subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, env=full, creationflags=NO_WINDOW)


def lines_of(process):
    """What a script says, a line at a time, until it ends."""
    try:
        for raw in iter(process.stdout.readline, b''):
            yield raw.decode('utf-8', 'replace').rstrip('\r\n')
    finally:
        process.stdout.close()


def run(argv, env=None, data=None, timeout=None):
    """A script's whole output; '' when it could not run or took longer than `timeout`."""
    try:
        process = spawn(argv, env, stdin=data is not None)
    except OSError:
        return ''
    try:
        out, _ = process.communicate(data, timeout=timeout)
    except subprocess.SubprocessError:
        kill(process)
        return ''
    return out.decode('utf-8', 'replace')


def kill(process):
    """Ends a script and what it started (the voice's player, a popup's window)."""
    if process is not None and process.poll() is None:
        subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], capture_output=True,
                       creationflags=NO_WINDOW)


# ---- Settings -----------------------------------------------------------------------------------------


def claude_settings():
    """What was chosen in Claude Code's speedy (its ⚙): the voices, the narrator, the icons."""
    try:
        names = [name for name in os.listdir(CLAUDE_STORE) if name.startswith('speedy-code_speedy-code-')]
        with open(os.path.join(CLAUDE_STORE, names[0]), encoding='utf-8') as file:
            found = json.load(file)
        return found if isinstance(found, dict) else {}
    except (OSError, IndexError, ValueError):
        return {}


def voice_now():
    """The language narrated in and its voice, as Claude Code's voice menu left them."""
    picks = claude_settings().get('picks') or DEFAULT_PICKS
    lang = picks.get('active') or DEFAULT_LANG
    return lang, picks.get(lang) or DEFAULT_PICKS[DEFAULT_LANG]


class Settings:
    """agy's own switches, in its state folder: whether the narrator reads each answer. Until switched here it
    is as Claude Code's speedy has it."""

    def __init__(self, folder):
        self.path = os.path.join(folder, 'settings.json')

    def read(self):
        try:
            with open(self.path, encoding='utf-8') as file:
                found = json.load(file)
            return found if isinstance(found, dict) else {}
        except (OSError, ValueError):
            return {}

    @property
    def narrator(self):
        own = self.read().get('narrator')
        return own if isinstance(own, bool) else claude_settings().get('isEnabled') is not False

    @narrator.setter
    def narrator(self, value):
        self.write('narrator', bool(value))

    @property
    def mic(self):
        """The microphone dictation listens to ('' the system's default): as Claude Code's speedy picked it
        until one is picked here."""
        own = self.read().get('mic')
        return own if isinstance(own, str) else str(claude_settings().get('mic') or '')

    @mic.setter
    def mic(self, value):
        self.write('mic', value)

    def write(self, key, value):
        found = self.read()
        found[key] = value
        with open(self.path, 'w', encoding='utf-8') as file:
            json.dump(found, file)


def sign_env(cwd):
    """What a popup signs itself with on its bottom line: the program, the folder and its git branch."""
    branch = run(['git', '-C', cwd, 'branch', '--show-current'], timeout=5).strip()
    return {'SPEEDY_APP': APP_NAME, 'SPEEDY_PLACE': os.path.basename(cwd.rstrip('\\/')) or cwd,
            'SPEEDY_BRANCH': branch}


# ---- Texts --------------------------------------------------------------------------------------------


def plain(markdown):
    """An answer as a voice reads it: no code, links, tables' bars, headings' or lists' marks (register.tsx: plain)."""
    text = re.sub(r'```[\s\S]*?```', ' ', markdown)
    text = re.sub(r'`([^`]*)`', r'\1', text)
    text = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'https?://\S+', ' ', text)
    text = re.sub(r'(?m)^\s*\|?[\s:-]*\|[\s|:-]*$', '', text)
    text = text.replace('|', ', ')
    text = re.sub(r'(?m)^\s{0,3}(#{1,6}|>|[-*+]|\d+\.)\s+', '', text)
    text = re.sub(r'[*_~]{1,3}([^*_~\n]+)[*_~]{1,3}', r'\1', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def guess_language(text):
    """The language `text` is in, among the ones the stopwords know; '' when it cannot tell."""
    words = re.split(r'[\W\d_]+', text.lower())
    best, best_count = '', 2
    for code, listed in STOPWORDS.items():
        known = set(listed)
        count = sum(1 for word in words if word in known)
        if count > best_count:
            best, best_count = code, count
    return best


def cut_whole(text, limit=WHOLE_READ):
    """`text` cut to `limit` at the last sentence end before it, or at the limit when it has none in its second half."""
    if len(text) <= limit:
        return text
    head = text[:limit]
    end = max(head.rfind(mark) for mark in ('. ', '.\n', '? ', '?\n', '! ', '!\n'))
    return (head[:end + 1] if end > limit / 2 else head).strip()


def narration_ask(text, lang, target, mode='answer'):
    """What the model is asked so `text` is narrated in `lang` (`target` its name); None when it is read as it
    is (register.tsx: narrationAsk)."""
    guessed = guess_language(text)
    is_own = guessed in (lang, '')
    is_short = len(text) <= SHORT_ANSWER
    if mode == 'whole' and is_own:
        return None
    if mode == 'answer' and is_short and is_own:
        return None
    if mode == 'summary' or (mode == 'answer' and not is_short):
        return ('Say what this reply tells, in %s, in two to four short sentences, in first person, speaking to '
                'the reader:\n\n%s' % (target, text))
    return ('Translate this reply into %s, faithfully and completely. If it is already in %s, answer with it '
            'unchanged:\n\n%s' % (target, target, text))


def ask_groq(system, text, timeout=90):
    """Groq's answer, through polish.py as Claude Code's pen asks it: (text, error)."""
    data = json.dumps({'model': POLISH_MODEL, 'system': system, 'text': text}, ensure_ascii=True).encode('ascii')
    out = run([python(), '-X', 'utf8', os.path.join(HOOKS, 'polish.py')], data=data, timeout=timeout)
    try:
        answer = json.loads(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return '', 'no pude hablar con Groq'
    return (answer.get('text') or '').strip(), answer.get('error') or ''


def narration_of(text, lang, mode='answer'):
    """What the voice reads for `text`: as it is, or translated or told short by the model. Read as it is when
    the model cannot be asked (as OpenCode's speedy does)."""
    spoken = cut_whole(plain(text)) if mode == 'whole' else plain(text)
    if not spoken:
        return ''
    ask = narration_ask(spoken, lang, LANGUAGES.get(lang, 'Spanish'), mode)
    if ask is None:
        return spoken
    answer, _ = ask_groq(NARRATION_SYSTEM, ask)
    return answer or cut_whole(spoken)


def stamp_of(now):
    return now.strftime('%y-%m-%d_%H-%M-%S')


def history_name(text, now):
    """A narration's file name: the start of its text, safe in a file name, then when it was written."""
    start = re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', text)
    start = re.sub(r'\s+', ' ', re.sub(r'[<>:"/\\|?*]', ' ', start)).strip()
    return '%s-%s.mp3' % (start[:HISTORY_NAME_LENGTH].strip().replace(' ', '-') or 'audio', stamp_of(now))


HISTORY_STAMP = re.compile(r'-(\d{2}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2})(?:-\d+)?(?:\.mp3)?$', re.I)


def history_split(name):
    """A kept narration's name as its description and its stamp."""
    found = HISTORY_STAMP.search(name)
    return (name[:found.start()], found.group(1)) if found else (name, '')


def list_clips(folder=AUDIO_DIR):
    """The narrations kept, newest first: the paths of the newest HISTORY_LENGTH."""
    try:
        names = [name for name in os.listdir(folder) if name.lower().endswith('.mp3')]
    except OSError:
        return []
    names.sort(key=lambda name: history_split(name)[1], reverse=True)
    return [os.path.join(folder, name) for name in names[:HISTORY_LENGTH]]


def clear_clips(folder=AUDIO_DIR):
    """Forgets every narration kept: its audio and its text."""
    try:
        names = os.listdir(folder)
    except OSError:
        return
    for name in names:
        if os.path.splitext(name)[1].lower() in ('.mp3', '.txt'):
            try:
                os.remove(os.path.join(folder, name))
            except OSError:
                pass


def read_history(folder=CLIPBOARD_DIR):
    """The texts and images copied, as clipboard.py keeps them."""
    try:
        with open(os.path.join(folder, 'history.json'), encoding='utf-8') as file:
            found = json.load(file)
    except (OSError, ValueError):
        return {'texts': [], 'images': []}
    return {'texts': found.get('texts') or [], 'images': found.get('images') or []}


def copied_meta(text, at):
    """What a copied text's row says before it: when it was copied, and its lines when more than one."""
    lines = len(text.split('\n'))
    return '%s%s' % (at[11:], ' · %d líneas' % lines if lines > 1 else '')


def copied_number(index):
    return '%02d' % (index + 1)


def clipboard_command(*args):
    """clipboard.py on the history's folder: clear and forget."""
    return run([python(), os.path.join(HOOKS, 'clipboard.py'), args[0], CLIPBOARD_DIR] + list(args[1:]), timeout=20)


def watch_clipboard():
    """clipboard.py watching Windows' clipboard while this host lives, as Claude Code's session starts it:
    every text and image copied goes to the history the ▾ menus show."""
    return spawn([python(), '-u', os.path.join(HOOKS, 'clipboard.py'), 'watch', CLIPBOARD_DIR])


def put_image(path):
    """The image at `path` on the clipboard, marked so the history does not keep it again; whether it is."""
    command = '; '.join([
        'Add-Type -AssemblyName System.Windows.Forms, System.Drawing',
        '$picture = [System.Drawing.Image]::FromFile($env:SPEEDY_IMAGE)',
        '$data = New-Object System.Windows.Forms.DataObject',
        '$data.SetImage($picture)',
        "$data.SetData('ExcludeClipboardContentFromMonitorProcessing', (New-Object System.IO.MemoryStream(, [byte[]](0, 0, 0, 0))))",
        '[System.Windows.Forms.Clipboard]::SetDataObject($data, $true)',
        '$picture.Dispose()',
        "'put'"])
    return run([powershell(), '-NoProfile', '-NonInteractive', '-STA', '-Command', command],
               env={'SPEEDY_IMAGE': path}, timeout=20).strip() == 'put'


def put_text(text):
    """`text` on the clipboard; whether it is."""
    command = '[Console]::OutputEncoding = [Text.Encoding]::UTF8; Set-Clipboard -Value $env:SPEEDY_TEXT; "put"'
    return run([powershell(), '-NoProfile', '-NonInteractive', '-STA', '-Command', command],
               env={'SPEEDY_TEXT': text}, timeout=20).strip() == 'put'


def file_info(path, brief=False):
    """What is known of a file, as the explorer's ℹ reads it: rows of (label, value)."""
    out = run([python(), os.path.join(HOOKS, 'file_info.py')],
              env=dict({'SPEEDY_FILE': path}, **({'SPEEDY_BRIEF': '1'} if brief else {})), timeout=30)
    try:
        rows = json.loads(out.strip().splitlines()[-1]).get('rows') or []
    except (ValueError, IndexError, AttributeError):
        return []
    return [(re.sub(r'\s+', ' ', label), re.sub(r'[\t\r\n]+', ' ', value)) for label, value in
            (row for row in rows if isinstance(row, list) and len(row) == 2)]


def info_dialog(path, rows, sign):
    """ℹ's dialog over the popups: 'copy' when Copiar was pressed."""
    info = base64.b64encode('\n'.join('%s\t%s' % row for row in rows).encode('utf-8')).decode('ascii')
    out = run(script('dialog.ps1'), env=dict(sign, SPEEDY_FILE=path, SPEEDY_MODE='info', SPEEDY_KIND='file',
                                               SPEEDY_TARGET='', SPEEDY_NAME='', SPEEDY_ONLY='', SPEEDY_INFO=info))
    return next((line.strip() for line in out.splitlines() if line.strip()), 'cancel')


def from_base64(text):
    try:
        return base64.b64decode(text.strip()).decode('utf-8')
    except (ValueError, UnicodeDecodeError):
        return ''


SHOT_SAID = re.compile(r'^shot (\d+x\d+)')


def shot_said(out):
    """What shot.ps1 said: ('shot', size), ('none', ''), or ('error', why)."""
    last = (out.strip().splitlines() or [''])[-1].strip()
    found = SHOT_SAID.match(last)
    if found:
        return 'shot', found.group(1)
    if last.startswith('error'):
        return 'error', last[len('error'):].strip()
    return 'none', ''


# ---- The answers ---------------------------------------------------------------------------------------


class Answers:
    """Follows the transcript agy writes of the conversation it shows, to know each answer as it ends: a
    model's step done that calls no tool and says something (agy has no hook a host can hand its answer to)."""

    def __init__(self, brain=AGY_BRAIN):
        self.brain = brain
        self.conversation = None
        self.path = ''
        self.offset = 0
        self.held = b''
        self.last = ''

    def transcript(self, conversation):
        return os.path.join(self.brain, conversation, '.system_generated', 'logs', 'transcript_full.jsonl')

    def follow(self, conversation):
        """Now the conversation agy shows: what it already said is not new, but its last answer can be read again."""
        if not conversation or conversation == self.conversation:
            return
        self.conversation = conversation
        self.path = self.transcript(conversation)
        self.offset, self.held = 0, b''
        said = self.poll()
        if said:
            self.last = said[-1]

    def poll(self):
        """The answers ended since the last poll, in order."""
        if not self.path:
            return []
        try:
            with open(self.path, 'rb') as file:
                if os.fstat(file.fileno()).st_size < self.offset:
                    self.offset, self.held = 0, b''
                file.seek(self.offset)
                data = file.read()
        except OSError:
            return []
        self.offset += len(data)
        lines = (self.held + data).split(b'\n')
        self.held = lines.pop()
        said = []
        for line in lines:
            try:
                step = json.loads(line.decode('utf-8', 'replace'))
            except ValueError:
                continue
            if (isinstance(step, dict) and step.get('type') == 'PLANNER_RESPONSE' and step.get('status') == 'DONE'
                    and not step.get('tool_calls') and (step.get('content') or '').strip()):
                said.append(step['content'].strip())
        if said:
            self.last = said[-1]
        return said


# ---- The narrator --------------------------------------------------------------------------------------


class Narrator:
    """The voice: reads a text (speak.ps1) or plays a narration kept (play.ps1), and pauses and goes on by the
    word left in its control file. `state` is idle, thinking (the text being made and its audio), playing or
    paused; `source` what it reads: 'answer', a 📎 row's name ('clipboard', 'summary') or a kept file's path."""

    def __init__(self, changed, said):
        self.changed = changed
        self.said = said
        self.lock = threading.Lock()
        self.state, self.source = 'idle', ''
        self.process = None
        self.control = ''
        self.serial = 0
        # The last narration written, and the file it was kept in: reading the same again asks no model.
        self.written = {}
        self.kept = {}
        self.paused_by_off = False

    def set(self, state, source=None, serial=None):
        with self.lock:
            if serial is not None and serial != self.serial:
                return False
            self.state = state
            if source is not None:
                self.source = source
        self.changed()
        return True

    def start(self):
        """A new narration's number: one started after it ends it."""
        with self.lock:
            self.serial += 1
            process, self.process = self.process, None
        kill(process)
        return self.serial

    def stop(self):
        self.start()
        self.set('idle', '')

    def new_control(self):
        os.makedirs(CONTROL_DIR, exist_ok=True)
        path = os.path.join(CONTROL_DIR, 'control-%s.txt' % uuid.uuid4())
        with open(path, 'w', encoding='utf-8') as file:
            file.write('play')
        self.control = path
        return path

    def word(self, word):
        try:
            with open(self.control, 'w', encoding='utf-8') as file:
                file.write(word)
        except OSError:
            pass

    def pause(self):
        if self.state == 'playing':
            self.word('pause')
            self.set('paused')

    def resume(self):
        if self.state == 'paused':
            self.word('play')
            self.set('playing')

    def narrate(self, text, mode='answer', source='answer'):
        """Reads `text` aloud, ending what was read before; it goes to the 📎 history."""
        serial = self.start()
        self.set('thinking', source)
        threading.Thread(target=self._narrate, args=(text, mode, source, serial), daemon=True).start()

    def _narrate(self, text, mode, source, serial):
        lang, voice = voice_now()
        key = (text, lang, mode)
        spoken = self.written.get(key) or narration_of(text, lang, mode)
        if serial != self.serial:
            return
        if not spoken:
            self.set('idle', '', serial)
            return
        self.written = {key: spoken}
        os.makedirs(AUDIO_DIR, exist_ok=True)
        save_as = os.path.join(AUDIO_DIR, history_name(spoken, datetime.datetime.now()))
        env = {'NARRATOR_TEXT': spoken, 'NARRATOR_VOICE': voice, 'NARRATOR_SPEED': str(SPEED),
               'NARRATOR_CONTROL': self.new_control(), 'NARRATOR_PYTHON': python(), 'NARRATOR_SAVE_AS': save_as}
        self._play(script('speak.ps1'), env, serial, voice_line=True)
        if os.path.exists(save_as):
            self.kept = {key: save_as}

    def play_clip(self, path, source=None):
        """Plays a narration kept, from its start."""
        serial = self.start()
        self.set('playing', path if source is None else source)
        env = {'SPEEDY_CLIP': path, 'SPEEDY_CONTROL': self.new_control()}
        threading.Thread(target=self._play, args=(script('play.ps1'), env, serial, False), daemon=True).start()

    def _play(self, argv, env, serial, voice_line):
        try:
            process = spawn(argv, env)
        except OSError as error:
            self.said('no pude leer: %s' % error)
            self.set('idle', '', serial)
            return
        with self.lock:
            if serial != self.serial:
                kill(process)
                return
            self.process = process
        for line in lines_of(process):
            if voice_line and line.startswith('voice '):
                self.set('playing', serial=serial)
            elif line.startswith('error'):
                self.said('no pude leer: %s' % line[len('error'):].strip())
        process.wait()
        with self.lock:
            if self.process is process:
                self.process = None
        self.set('idle', '', serial)

    def kept_for(self, text):
        """The file the narration of `text` was kept in, when it is still there."""
        lang, _ = voice_now()
        path = self.kept.get((text, lang, 'answer'), '')
        return path if path and os.path.exists(path) else ''


# ---- Dictation ----------------------------------------------------------------------------------------

LISTEN = os.path.join(HOOKS, 'listen.py')


def list_mics():
    """The microphones connected, as Windows names them (listen.py --list)."""
    out = run([python(), LISTEN, '--list'], timeout=60)
    return [line[4:].strip() for line in out.splitlines() if line.startswith('mic ')]


def mic_name(name):
    """`Auriculares con micrófono (2- JBL Tune 520BT)` → `JBL Tune 520BT`: the device, not its kind
    (register.tsx: micName)."""
    inner = re.search(r'\(([^()]*)\)\s*$', name)
    return re.sub(r'^\d+-\s*', '', inner.group(1) if inner else name).strip()


class Dictation:
    """🎙 as Claude Code's speedy dictates: listen.py, a speech model on this machine, writes each phrase as it
    is said. `changed()` when the state changes (off, loading while the model loads, on while it listens);
    `heard(number, text)` with the words still guessed at of phrase `number` (None once they are written);
    `said(words)` with the words written, to go into the prompt as they come; `failed(why)`."""

    def __init__(self, changed, heard, said, failed):
        self.changed, self.heard, self.said, self.failed = changed, heard, said, failed
        self.state = 'off'
        self.control = ''
        self.process = None

    def set(self, state):
        if state != self.state:
            self.state = state
            self.changed()

    def start(self, lang, mic=''):
        if self.state != 'off':
            return
        os.makedirs(CONTROL_DIR, exist_ok=True)
        self.control = os.path.join(CONTROL_DIR, 'listen-%s.txt' % uuid.uuid4())
        with open(self.control, 'w', encoding='utf-8') as file:
            file.write('listen')
        self.set('loading')
        try:
            self.process = spawn([python(), '-u', LISTEN, lang, self.control, mic])
        except OSError as error:
            self.failed(str(error))
            self.end()
            return
        threading.Thread(target=self.read, args=(self.process,), daemon=True).start()

    def read(self, process):
        for line in lines_of(process):
            said = re.match(r'(partial|text) (\d+) ?(.*)$', line)
            if line == 'ready':
                if self.state == 'loading':
                    self.set('on')
            elif said and said.group(1) == 'partial':
                self.heard(int(said.group(2)), said.group(3))
            elif said:
                self.heard(int(said.group(2)), None)
                if said.group(3).strip():
                    self.said(said.group(3))
            elif line.startswith('error '):
                self.failed(line[6:])
        process.wait()
        self.end()

    def stop(self):
        """Ends the dictation: the phrase under way is written out first."""
        if self.control:
            try:
                with open(self.control, 'w', encoding='utf-8') as file:
                    file.write('stop')
            except OSError:
                kill(self.process)

    def end(self):
        if self.control:
            try:
                os.remove(self.control)
            except OSError:
                pass
        self.control, self.process = '', None
        self.set('off')

    def close(self):
        """As the host ends: the dictation with it, at once."""
        kill(self.process)
