import os
import re
import json
import time
import subprocess
import webbrowser
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

import pyautogui
import pyperclip
import speech_recognition as sr
import winsound

try:
    import keyboard            # python -m pip install keyboard
except ImportError:
    keyboard = None

try:
    import pygetwindow as gw   # python -m pip install pygetwindow
except ImportError:
    gw = None

try:
    import cv2                 # python -m pip install opencv-python
except ImportError:
    cv2 = None

recognizer = sr.Recognizer()
pyautogui.FAILSAFE = True  # slam the mouse into a screen corner to abort

# ===============================================================
# SETTINGS  (edit these)
# ===============================================================
WAKE_WORDS = ("bolt", "hey bolt", "bold", "bald")  # name + mishearings
SLEEP_PHRASES = ("go to sleep", "sleep now", "pause listening")
AWAKE_TIMEOUT = 30          # seconds of silence before sleeping (not while dictating)
HOTKEY = "ctrl+alt+v"       # wake / sleep from the keyboard

APP_LOAD_DELAY = 2.0
BROWSER_LOAD_DELAY = 3.5
SITE_LOAD_DELAY = 6.0
PHOTO_DELAY = 3             # seconds of countdown before a picture
SPOTS_FILE = "click_spots.json"
PHOTO_FOLDER = Path.home() / "Pictures" / "VoiceAssistant"
DEFAULT_ENGINE = "google"
SPOTIFY_APP = "spotify"

# ===============================================================
# APPS, SITES, SEARCH
# ===============================================================
APP_MAP = {
    "notepad": "notepad",
    "calculator": "calc",
    "paint": "mspaint",
    "command prompt": "cmd",
    "chrome": "chrome",
    "edge": "msedge",
    "word": "winword",
    "excel": "excel",
    "powerpoint": "powerpnt",
    "file explorer": "explorer",
    "settings": "ms-settings:",
    "whatsapp": "whatsapp:",
    "spotify": "spotify:",
    "code": "code",
    "brave": "brave",
}

SITES = {
    "instagram": "https://www.instagram.com/direct/inbox/",
    "whatsapp web": "https://web.whatsapp.com",
    "facebook": "https://www.facebook.com",
    "messenger": "https://www.messenger.com",
    "gmail": "https://mail.google.com",
    "youtube": "https://www.youtube.com",
    "twitter": "https://x.com",
    "linkedin": "https://www.linkedin.com",
    "telegram web": "https://web.telegram.org",
    "google": "https://www.google.com",
}

# Spoken name -> Windows process name (do NOT add explorer.exe)
PROCESS_MAP = {
    "notepad": "notepad.exe",
    "calculator": "CalculatorApp.exe",   # older Windows: Calculator.exe
    "paint": "mspaint.exe",
    "command prompt": "cmd.exe",
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "word": "WINWORD.EXE",
    "excel": "EXCEL.EXE",
    "powerpoint": "POWERPNT.EXE",
    "settings": "SystemSettings.exe",
    "whatsapp": "WhatsApp.exe",
    "spotify": "Spotify.exe",
    "camera": "WindowsCamera.exe",
    "code": "Code.exe",
    "brave": "brave.exe",
}

WINDOW_TITLES = {
    "whatsapp": "WhatsApp",
    "notepad": "Notepad",
    "word": "Word",
    "excel": "Excel",
    "spotify": "Spotify",
}

# Other ways you might say an app name -> the name used above
APP_ALIASES = {
    "docs": "word", "doc": "word", "document": "word", "documents": "word",
    "google chrome": "chrome", "vs code": "code", "visual studio code": "code",
}

BROWSERS = ("chrome", "edge", "brave")

# Dictation starts automatically only for apps you type in
AUTO_DICTATION_APPS = (
    "notepad", "word", "excel", "powerpoint", "whatsapp", "whatsapp web",
    "instagram", "messenger", "telegram web", "gmail", "chrome", "edge", "brave",
)

# In these apps Enter SENDS the message, so "new line" uses Shift+Enter
CHAT_TARGETS = ("whatsapp", "whatsapp web", "instagram", "messenger", "telegram web")

SEARCH_ENGINES = {
    "google": "https://www.google.com/search?q={}",
    "google images": "https://www.google.com/search?tbm=isch&q={}",
    "google maps": "https://www.google.com/maps/search/{}",
    "bing": "https://www.bing.com/search?q={}",
    "duckduckgo": "https://duckduckgo.com/?q={}",
    "yahoo": "https://search.yahoo.com/search?p={}",
    "youtube": "https://www.youtube.com/results?search_query={}",
    "amazon": "https://www.amazon.in/s?k={}",
    "flipkart": "https://www.flipkart.com/search?q={}",
    "wikipedia": "https://en.wikipedia.org/w/index.php?search={}",
    "github": "https://github.com/search?q={}",
    "reddit": "https://www.reddit.com/search/?q={}",
    "pinterest": "https://www.pinterest.com/search/pins/?q={}",
    "twitter": "https://x.com/search?q={}",
    "linkedin": "https://www.linkedin.com/search/results/all/?keywords={}",
    "facebook": "https://www.facebook.com/search/top?q={}",
    "spotify web": "https://open.spotify.com/search/{}",
}

ENGINE_ALIASES = {
    "you tube": "youtube",
    "face book": "facebook",
    "git hub": "github",
    "linked in": "linkedin",
    "wiki": "wikipedia",
    "maps": "google maps",
    "images": "google images",
    "duck duck go": "duckduckgo",
}

SONG_SEARCH_PREFIXES = ("search song ", "search songs ", "find song ")
SONG_PLAY_PREFIXES = ("play song ", "play the song ")

KEY_COMMANDS = {
    "press enter": ("enter",),
    "send message": ("enter",),
    "press tab": ("tab",),
    "press escape": ("esc",),
    "press down": ("down",),
    "press up": ("up",),
    "new tab": ("ctrl", "t"),
    "close tab": ("ctrl", "w"),
    "go back": ("alt", "left"),
    "select address bar": ("ctrl", "l"),
    "select all": ("ctrl", "a"),
    "scroll down": ("pagedown",),
    "scroll up": ("pageup",),
    "search chat": ("ctrl", "f"),
    "search chats": ("ctrl", "f"),
    "search chart": ("ctrl", "f"),
    "play pause": ("playpause",),
    "pause music": ("playpause",),
    "resume music": ("playpause",),
    "next song": ("nexttrack",),
    "previous song": ("prevtrack",),
    "volume up": ("volumeup",),
    "volume down": ("volumedown",),
    "mute": ("volumemute",),
}

# ===============================================================
# DICTATION VOCABULARY
# ===============================================================
PUNCT_AFTER = {
    "full stop": ".",
    "period": ".",
    "comma": ",",
    "question mark": "?",
    "exclamation mark": "!",
    "exclamation point": "!",
    "colon": ":",
    "semicolon": ";",
    "close bracket": ")",
}
PUNCT_BEFORE = {"open bracket": "("}
PUNCT_INLINE = {"hyphen": "-", "at the rate": "@"}

UNDO_PHRASES = ("delete that", "undo that", "scratch that")
DELETE_WORD_PHRASES = ("delete last word", "delete word", "delete the last word")

OPEN_TRIGGERS = ("open ", "launch ", "start ")
CLOSE_TRIGGERS = ("close ", "quit ", "exit ")
STOP_WORDS = ("stop", "exit", "quit", "stop listening")
START_DICTATION = ("start typing", "start dictation", "dictate")
STOP_DICTATION = ("stop typing", "stop dictation", "stop dictating")
OPEN_CAMERA = ("open camera", "start camera", "launch camera")
PHOTO_PHRASES = (
    "take a picture", "take picture", "take a photo", "take photo",
    "click picture", "click a picture", "click photo", "click a photo",
)

# ===============================================================
# STATE
# ===============================================================
current_target = "default"     # last app/site opened (used for click spots)
dictating = False
pending_dictating = None       # set when an app command changes dictation mode
state = {"awake": False}
last_activity = time.time()

dstate = {
    "capitalize": True,        # next letter starts a sentence
    "ends_with_space": False,  # last thing typed was a space
    "last_len": 0,             # key presses used by the last phrase
    "snapshot": None,          # state before the last phrase (for undo)
}


def reset_dictation_state():
    dstate.update(capitalize=True, ends_with_space=False, last_len=0, snapshot=None)


# ===============================================================
# LISTENING
# ===============================================================
def listen_once(phrase_limit=10):
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=6, phrase_time_limit=phrase_limit)
        except sr.WaitTimeoutError:
            print("No speech detected.")
            return None

    try:
        return recognizer.recognize_google(audio).strip()
    except sr.UnknownValueError:
        print("Couldn't understand that.")
    except sr.RequestError as e:
        print(f"Speech service error: {e}")
    return None


def listen_for_wake():
    """Short listen used only while waiting for the wake word."""
    with sr.Microphone() as source:
        try:
            audio = recognizer.listen(source, timeout=3, phrase_time_limit=5)
        except sr.WaitTimeoutError:
            return None
    try:
        return recognizer.recognize_google(audio).strip()
    except sr.UnknownValueError:
        return None
    except sr.RequestError as e:
        print(f"Speech service error: {e}")
        time.sleep(2)
        return None


# ===============================================================
# OPEN / CLOSE / FOCUS
# ===============================================================
def normalize_app_name(name):
    """'my microsoft excel app' -> 'excel', 'microsoft docs' -> 'word'."""
    name = name.strip()
    for prefix in ("my ", "the ", "microsoft ", "ms "):
        if name.startswith(prefix):
            name = name[len(prefix):]
    for suffix in (" app", " application"):
        if name.endswith(suffix):
            name = name[:-len(suffix)]
    return APP_ALIASES.get(name, name)


def open_app(app_name):
    target = APP_MAP.get(app_name)
    if target:
        try:
            os.startfile(target)
            return True
        except OSError:
            try:
                subprocess.Popen(f'start "" "{target}"', shell=True)
                return True
            except Exception as e:
                print(f"Could not open {app_name}: {e}")

    try:
        from AppOpener import open as appopen
        appopen(app_name, match_closest=True, output=False)
        return True
    except Exception as e:
        print(f"AppOpener couldn't open '{app_name}': {e}")
        return False


def close_app(app_name, force=False):
    process = PROCESS_MAP.get(app_name)
    if process:
        cmd = ["taskkill", "/im", process]
        if force:
            cmd.append("/f")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            return True
        print((result.stdout or result.stderr).strip())

    try:
        from AppOpener import close as appclose
        appclose(app_name, match_closest=True, output=False)
        return True
    except Exception as e:
        print(f"Could not close '{app_name}': {e}")
        return False


def focus_window(title_part):
    if gw is None:
        return False
    for w in gw.getWindowsWithTitle(title_part):
        try:
            if w.isMinimized:
                w.restore()
            w.activate()
        except Exception:
            pass
        time.sleep(0.5)
        return True
    return False


# ===============================================================
# TYPING PRIMITIVES
# ===============================================================
def type_text(text):
    """Paste text into the active window (works for Hindi too)."""
    old_clipboard = pyperclip.paste()
    pyperclip.copy(text)
    time.sleep(0.1)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.2)
    pyperclip.copy(old_clipboard)


def backspace(n=1):
    if n > 0:
        pyautogui.press("backspace", presses=n, interval=0.02)


def press_newline():
    if current_target in CHAT_TARGETS:
        pyautogui.hotkey("shift", "enter")   # Enter would send the message
    else:
        pyautogui.press("enter")


# ===============================================================
# DICTATION ENGINE
# ===============================================================
def apply_punctuation(chunk):
    for word, sym in PUNCT_AFTER.items():
        chunk = re.sub(rf"\s*\b{re.escape(word)}\b", sym, chunk, flags=re.IGNORECASE)
    for word, sym in PUNCT_BEFORE.items():
        chunk = re.sub(rf"\b{re.escape(word)}\b\s*", sym, chunk, flags=re.IGNORECASE)
    for word, sym in PUNCT_INLINE.items():
        chunk = re.sub(rf"\s*\b{re.escape(word)}\b\s*", sym, chunk, flags=re.IGNORECASE)
    chunk = re.sub(r"\bi\b", "I", chunk)
    chunk = re.sub(r"\bi'm\b", "I'm", chunk, flags=re.IGNORECASE)
    return chunk.strip()


def capitalize_sentences(chunk, first_is_sentence_start):
    if first_is_sentence_start and chunk:
        chunk = chunk[0].upper() + chunk[1:]
    return re.sub(r"([.?!]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), chunk)


def dictate(text):
    """Type one spoken phrase, handling punctuation, new lines and capitals."""
    dstate["snapshot"] = dict(dstate)
    typed = 0

    parts = re.split(r"\b(new paragraph|new line)\b", text, flags=re.IGNORECASE)

    for part in parts:
        key = part.strip().lower()

        if key in ("new line", "new paragraph"):
            if dstate["ends_with_space"]:
                backspace(1)
                typed -= 1
            presses = 2 if key == "new paragraph" else 1
            for _ in range(presses):
                press_newline()
            typed += presses
            dstate["ends_with_space"] = False
            dstate["capitalize"] = True
            continue

        chunk = apply_punctuation(part)
        if not chunk:
            continue

        chunk = capitalize_sentences(chunk, dstate["capitalize"])

        if chunk[0] in ".,?!:;)" and dstate["ends_with_space"]:
            backspace(1)
            typed -= 1
            dstate["ends_with_space"] = False

        out = chunk + " "
        type_text(out)
        typed += len(out)
        dstate["ends_with_space"] = True
        dstate["capitalize"] = chunk.endswith((".", "?", "!"))

    dstate["last_len"] = max(typed, 0)
    print(f"[typed] {text}\n")


def undo_last_phrase():
    if not dstate["last_len"] or not dstate["snapshot"]:
        print("Nothing to undo.\n")
        return
    backspace(dstate["last_len"])
    dstate.update(dstate["snapshot"])
    dstate["last_len"] = 0
    dstate["snapshot"] = None
    print("[undo] last phrase deleted\n")


def delete_last_word():
    pyautogui.hotkey("ctrl", "backspace")
    dstate["ends_with_space"] = True
    dstate["capitalize"] = False
    dstate["last_len"] = 0
    print("[delete] last word\n")


# ===============================================================
# CLICK SPOTS
# ===============================================================
def load_spots():
    try:
        with open(SPOTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_spot(target, name):
    print(f"Move your mouse onto the '{name}' in {target}. Saving in...")
    for i in range(5, 0, -1):
        print(f"  {i}")
        time.sleep(1)
    x, y = pyautogui.position()
    w, h = pyautogui.size()

    spots = load_spots()
    spots.setdefault(target, {})[name] = [x / w, y / h]
    with open(SPOTS_FILE, "w", encoding="utf-8") as f:
        json.dump(spots, f, indent=2)
    print(f"Saved '{name}' for {target}.\n")


def click_spot(target, name):
    spot = load_spots().get(target, {}).get(name)
    if not spot:
        print(f"No saved spot '{name}' for {target}. Say 'save spot {name}' first.\n")
        return
    w, h = pyautogui.size()
    pyautogui.click(spot[0] * w, spot[1] * h)
    print(f"[click] {name}\n")


# ===============================================================
# SEARCH + SPOTIFY PLAY
# ===============================================================
def play_first_song():
    """Double-click the first song in Spotify's search results."""
    time.sleep(3.5)   # wait for the results to load
    spot = load_spots().get("spotify", {}).get("first song")
    if not spot:
        print("Say 'save spot first song' once to teach me where it is.\n")
        return
    w, h = pyautogui.size()
    pyautogui.moveTo(spot[0] * w, spot[1] * h, duration=0.3)
    pyautogui.doubleClick()
    print("[spotify] playing the first song\n")


def handle_search(lowered):
    """Handles 'search X on <site>', 'search for X', 'search/play song X'."""
    global current_target
    lowered = lowered.strip(" .,!?")
    engine, query, play_after = None, None, False

    names = {name: name for name in SEARCH_ENGINES}
    names[SPOTIFY_APP] = SPOTIFY_APP
    names.update(ENGINE_ALIASES)

    if lowered.startswith("search "):
        for spoken in sorted(names, key=len, reverse=True):
            suffix = f" on {spoken}"
            if lowered.endswith(suffix):
                engine = names[spoken]
                query = lowered[len("search "):-len(suffix)].strip()
                break

    if engine is None and lowered.startswith("search for "):
        engine = DEFAULT_ENGINE
        query = lowered[len("search for "):].strip()

    if engine is None:
        for prefix in SONG_SEARCH_PREFIXES:
            if lowered.startswith(prefix):
                engine = SPOTIFY_APP
                query = lowered[len(prefix):].strip()
                break
        for prefix in SONG_PLAY_PREFIXES:
            if lowered.startswith(prefix):
                engine = SPOTIFY_APP
                query = lowered[len(prefix):].strip()
                play_after = True
                break

    if not engine or not query:
        return False

    if engine == SPOTIFY_APP:
        current_target = "spotify"   # so click spots are saved under Spotify
        os.startfile(f"spotify:search:{quote(query)}")
        if play_after:
            play_first_song()
    else:
        webbrowser.open(SEARCH_ENGINES[engine].format(quote(query)))

    print(f"[search] '{query}' on {engine}\n")
    return True


# ===============================================================
# CAMERA
# ===============================================================
def take_photo_direct():
    if cv2 is None:
        print("Install OpenCV first: python -m pip install opencv-python\n")
        return
    PHOTO_FOLDER.mkdir(parents=True, exist_ok=True)
    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)   # change 0 to 1 for an external webcam
    if not cam.isOpened():
        print("Could not open the camera. Is another app using it?\n")
        return
    for _ in range(10):        # let the exposure settle
        cam.read()
    ok, frame = cam.read()
    cam.release()
    if not ok:
        print("The camera didn't return a picture.\n")
        return
    path = PHOTO_FOLDER / f"photo_{datetime.now():%Y%m%d_%H%M%S}.jpg"
    cv2.imwrite(str(path), frame)
    winsound.Beep(1200, 150)
    print(f"[camera] saved: {path}\n")


def take_photo():
    for n in range(PHOTO_DELAY, 0, -1):
        print(f"  {n}")
        winsound.Beep(800, 100)
        time.sleep(0.9)

    if gw and gw.getWindowsWithTitle("Camera"):   # Camera app is open
        focus_window("Camera")
        pyautogui.press("space")                  # space = shutter
        print("[camera] photo taken (saved in Pictures > Camera Roll)\n")
    else:
        take_photo_direct()


def handle_camera(lowered):
    lowered = lowered.strip(" .,!?")

    if lowered in OPEN_CAMERA:
        os.startfile("microsoft.windows.camera:")
        time.sleep(3)
        focus_window("Camera")
        print("[camera] Camera app opened. Say 'take a picture'.\n")
        return True

    if lowered in PHOTO_PHRASES:
        take_photo()
        return True

    return False


# ===============================================================
# COMMAND MODE
# ===============================================================
def handle_command(text):
    """Return True if dictation mode should start."""
    global current_target
    lowered = text.lower().strip(" .,!?")

    if lowered in START_DICTATION:
        return True

    for trigger in CLOSE_TRIGGERS:
        if lowered.startswith(trigger):
            app_name = normalize_app_name(lowered[len(trigger):])
            print(f"Closing {app_name}...")
            if close_app(app_name):
                print(f"Done: {app_name} closed.\n")
            else:
                print(f"Couldn't close '{app_name}'. Is it running?\n")
            return False

    for trigger in OPEN_TRIGGERS:
        if lowered.startswith(trigger):
            name = normalize_app_name(lowered[len(trigger):])
            print(f"Opening {name}...")

            if name in SITES:
                webbrowser.open(SITES[name])
                time.sleep(SITE_LOAD_DELAY)
            elif open_app(name):
                if name in BROWSERS:
                    time.sleep(BROWSER_LOAD_DELAY)
                    pyautogui.hotkey("ctrl", "l")
                else:
                    time.sleep(APP_LOAD_DELAY)
                    if name in WINDOW_TITLES:
                        focus_window(WINDOW_TITLES[name])
            else:
                print(f"Sorry, I don't know how to open '{name}'.\n")
                return False

            current_target = name
            if name not in AUTO_DICTATION_APPS:
                print(f"{name} opened. Staying in command mode.\n")
                return False
            print(f"{name} opened. Dictation mode ON. Say 'stop typing' to finish.\n")
            return True

    print("Try 'open notepad', 'search lofi on youtube', 'take a picture' or 'start typing'.\n")
    return False


def handle_app_commands(lowered):
    """'open X' / 'close X' while dictating, for known names only,
    so normal sentences like 'close the door' are still typed."""
    global pending_dictating
    for trigger in OPEN_TRIGGERS + CLOSE_TRIGGERS:
        if lowered.startswith(trigger):
            name = normalize_app_name(lowered[len(trigger):])
            if name in APP_MAP or name in PROCESS_MAP or name in SITES:
                pending_dictating = handle_command(trigger + name)
                if pending_dictating:
                    reset_dictation_state()
                return True
    return False


# ===============================================================
# VOICE COMMANDS WHILE DICTATING
# ===============================================================
def run_voice_command(lowered):
    """Return True if the phrase was a command (so it should NOT be typed)."""
    lowered = lowered.strip(" .,!?")

    if lowered in UNDO_PHRASES:
        undo_last_phrase()
        return True

    if lowered in DELETE_WORD_PHRASES:
        delete_last_word()
        return True

    if handle_search(lowered):
        return True

    if handle_camera(lowered):
        return True

    if lowered in KEY_COMMANDS:
        pyautogui.hotkey(*KEY_COMMANDS[lowered])
        print(f"[key] {lowered}\n")
        dstate.update(ends_with_space=False, capitalize=True, last_len=0, snapshot=None)
        return True

    if handle_app_commands(lowered):
        return True

    if lowered.startswith("click "):
        click_spot(current_target, lowered[len("click "):].strip())
        return True

    if lowered.startswith("save spot "):
        save_spot(current_target, lowered[len("save spot "):].strip())
        return True

    return False


# ===============================================================
# WAKE WORD + MAIN LOOP
# ===============================================================
def beep(high):
    winsound.Beep(1000 if high else 600, 150)


def wake_up():
    global last_activity
    state["awake"] = True
    last_activity = time.time()
    beep(True)
    print("Awake! Listening for commands...\n")


def go_to_sleep():
    global dictating
    state["awake"] = False
    dictating = False
    beep(False)
    print(f"Asleep. Say '{WAKE_WORDS[0]}' to wake me.\n")


def toggle_listening():   # hotkey: force wake / sleep
    if state["awake"]:
        go_to_sleep()
    else:
        wake_up()


def split_wake(lowered):
    """Return (heard_wake_word, rest_of_sentence)."""
    for w in sorted(WAKE_WORDS, key=len, reverse=True):
        m = re.search(rf"\b{re.escape(w)}\b", lowered)
        if m:
            return True, lowered[m.end():].strip(" ,.!?")
    return False, ""


def process_phrase(text):
    """Handle one phrase while awake. Return True to quit the program."""
    global dictating, last_activity, pending_dictating
    last_activity = time.time()
    lowered = text.lower()
    plain = lowered.strip(" .,!?")

    if plain in SLEEP_PHRASES:
        go_to_sleep()
        return False

    if dictating:
        if plain in STOP_DICTATION:
            dictating = False
            print("Dictation mode OFF. Back to command mode.\n")
        elif plain in STOP_WORDS:
            print("Goodbye!")
            return True
        else:
            pending_dictating = None
            if run_voice_command(lowered):
                if pending_dictating is not None:
                    dictating = pending_dictating
                    pending_dictating = None
            else:
                dictate(text)
    else:
        if plain in STOP_WORDS:
            print("Goodbye!")
            return True
        if handle_search(lowered):
            return False
        if handle_camera(lowered):
            return False
        dictating = handle_command(text)
        if dictating:
            reset_dictation_state()
    return False


if __name__ == "__main__":
    if keyboard:
        try:
            keyboard.add_hotkey(HOTKEY, toggle_listening)
        except Exception as e:
            print(f"Hotkey not available: {e}")
    else:
        print("Hotkey disabled (run: python -m pip install keyboard)")

    print("Calibrating the microphone, please stay quiet for a second...")
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)

    print(f"Ready. Say '{WAKE_WORDS[0]}' (or press {HOTKEY.upper()}) to wake me.")
    print("Say 'go to sleep' to pause, or 'stop listening' to quit.\n")

    while True:
        # ---- ASLEEP: only listen for the name ----
        if not state["awake"]:
            text = listen_for_wake()
            if not text:
                continue
            heard, rest = split_wake(text.lower())
            if not heard:
                print(f"  (heard: {text})")   # helps you spot mishearings of the name
                continue
            wake_up()
            if rest and process_phrase(rest):   # "Jarvis open notepad" in one go
                break
            continue

        # ---- AWAKE ----
        if not dictating and time.time() - last_activity > AWAKE_TIMEOUT:
            print("No commands for a while.")
            go_to_sleep()
            continue

        text = listen_once(phrase_limit=15 if dictating else 8)
        if not text:
            continue
        print(f"You said: {text}")
        if process_phrase(text):
            break