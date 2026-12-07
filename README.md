 Bolt — A Voice-Controlled Windows Assistant in Python

Control your Windows PC with your voice: open and close apps, search the web, dictate text with punctuation, play songs on Spotify, take photos, and more. Built step by step, from a simple speech-to-text script to a full assistant with a wake word.

> Platform: Windows 10/11 only (uses `os.startfile`, `taskkill`, `winsound` and Windows app names).

---

Project Structure

The project is built in four stages. Each file builds on the previous one, so you can run any stage on its own.

| # | File | What it does |
|---|------|--------------|
| 1 | `1_speech-to-text.py` | Listens through the microphone and prints what you say. Say **"stop"** to quit. |
| 2 | `2_app-opener.py` | Voice commands to **open / close** Windows apps (e.g. "open notepad", "close chrome"). |
| 3 | `3_Auto-typing.py` | Adds **dictation** (auto-typing with punctuation and capitalization), web search, click spots, and camera commands. |
| 4 | `4_CallByName.py` | The complete assistant. Adds a **wake word** ("Bolt"), sleep mode, a keyboard hotkey, and Spotify song playback. |

---

 Features

**Stage 1 – Speech to text**
- Ambient noise calibration
- Google Web Speech API recognition
- Graceful handling of silence, unclear speech, and network errors

**Stage 2 – App control**
- Open and close apps by voice (Notepad, Calculator, Paint, Chrome, Edge, Word, Excel, PowerPoint, Settings, WhatsApp, and more)
- Falls back to [AppOpener](https://pypi.org/project/AppOpener/) for apps that aren't in the built-in list
- Safe design: `explorer.exe` is intentionally excluded from the close list

**Stage 3 – Dictation & automation**
- Dictate into any app; text is pasted via the clipboard, so it also works for non-English text (e.g. Hindi)
- Spoken punctuation: *"comma"*, *"full stop"*, *"question mark"*, *"open bracket"*, *"hyphen"*, *"at the rate"*, etc.
- Auto-capitalization after sentences, and "i" → "I"
- *"new line"* / *"new paragraph"* (uses Shift+Enter in chat apps so messages aren't sent by accident)
- *"delete that"* / *"scratch that"* and *"delete last word"*
- Web search on 15+ sites: *"search lofi on youtube"*, *"search laptops on amazon"*
- Voice key commands: *"press enter"*, *"new tab"*, *"select all"*, *"volume up"*, *"next song"*, etc.
- **Click spots:** teach the assistant where a button is, then click it by voice
- **Camera:** open the Camera app or take a photo straight from your webcam with a countdown

**Stage 4 – The full assistant ("Bolt")**
- **Wake word:** say *"Bolt"* (or *"Hey Bolt"*) to wake it, and combine it with a command: *"Bolt open notepad"*
- **Sleep mode:** *"go to sleep"*, plus an auto-sleep timeout after 30 seconds of silence
- **Hotkey:** `Ctrl + Alt + V` to wake or sleep from the keyboard
- **Spotify:** *"search song <name>"* or *"play song <name>"*
- Smarter app names: *"open my Microsoft Excel app"* → Excel, *"open docs"* → Word

---

 Requirements

- Windows 10 or 11
- Python 3.8+
- A working microphone
- Internet connection (speech recognition uses Google's free web API)

Install dependencies

```bash
python -m pip install SpeechRecognition pyaudio pyautogui pyperclip pygetwindow keyboard opencv-python AppOpener
```

| Package | Used for | Needed by |
|---------|----------|-----------|
| `SpeechRecognition` | Speech-to-text | All stages |
| `pyaudio` | Microphone access | All stages |
| `AppOpener` | Opening/closing apps not in the built-in list | Stages 2–4 |
| `pyautogui` | Keyboard and mouse automation | Stages 3–4 |
| `pyperclip` | Clipboard-based typing | Stages 3–4 |
| `pygetwindow` | Focusing app windows | Stages 3–4 (optional) |
| `opencv-python` | Webcam photos | Stages 3–4 |
| `keyboard` | Global hotkey | Stage 4 (optional) |

> **Tip:** If `pip install pyaudio` fails on Windows, try `python -m pip install pipwin` then `pipwin install pyaudio`, or download a matching wheel for your Python version.

---

 Usage

Run whichever stage you want:

```bash
python 1_speech-to-text.py
python 2_app-opener.py
python 3_Auto-typing.py
python 4_CallByName.py
```

### Example commands

| Say this | What happens |
|----------|--------------|
| `Bolt` | Wakes the assistant (Stage 4) |
| `Bolt open notepad` | Wakes and opens Notepad in one go |
| `open chrome` | Opens Chrome |
| `close notepad` | Closes Notepad |
| `search python tutorials on youtube` | Opens YouTube search results |
| `search for best pizza near me` | Searches Google |
| `play song Believer` | Searches Spotify and plays the first result |
| `start typing` | Starts dictation mode |
| `hello comma how are you question mark` | Types "Hello, how are you?" |
| `new line` | Inserts a line break |
| `delete that` | Erases the last phrase |
| `stop typing` | Leaves dictation mode |
| `take a picture` | 3-second countdown, then saves a photo |
| `save spot first song` | Saves your mouse position (5-second countdown) |
| `click first song` | Clicks the saved spot |
| `go to sleep` | Pauses listening (Stage 4) |
| `stop listening` | Quits the program |

 Configuration

Settings are at the top of each script and are easy to edit.

```python
WAKE_WORDS = ("bolt", "hey bolt", "bold", "bald")   # name + common mishearings
SLEEP_PHRASES = ("go to sleep", "sleep now", "pause listening")
AWAKE_TIMEOUT = 30                                    # seconds before auto-sleep
HOTKEY = "ctrl+alt+v"                                 # wake / sleep shortcut
PHOTO_FOLDER = Path.home() / "Pictures" / "VoiceAssistant"
DEFAULT_ENGINE = "google"
```

To add your own app, add it to `APP_MAP` (how to launch it) and `PROCESS_MAP` (how to close it):

```python
APP_MAP["vlc"] = "vlc"
PROCESS_MAP["vlc"] = "vlc.exe"
```

Files Created at Runtime

| File / Folder | Created by | Purpose |
|---------------|-----------|---------|
| `click_spots.json` | `save spot ...` command | Stores saved click positions (as screen percentages, so they work across resolutions) |
| `Pictures/VoiceAssistant/` | `take a picture` | Stores photos taken from the webcam |


Notes & Limitations

- **Windows only.** Not compatible with macOS or Linux.
- **Internet required** for speech recognition (`recognize_google`).
- **Safety:** `pyautogui.FAILSAFE` is on. Slam your mouse into a screen corner to abort any runaway automation.
- **Closing apps** uses `taskkill` without `/f` by default, so apps can prompt you to save unsaved work.
- **Spotify "play song"** needs a one-time setup: open Spotify search results, then say `save spot first song` and hover over the first result.
- **Hotkey** may require running the terminal as Administrator on some systems.
- **Wake word accuracy** depends on your microphone and accent. Add any mishearings you see in the console to `WAKE_WORDS`.
- **External webcam:** change `cv2.VideoCapture(0, ...)` to `1` in the script.
- On older Windows versions, change `CalculatorApp.exe` to `Calculator.exe` in `PROCESS_MAP`.


 Roadmap Ideas

- Offline speech recognition (e.g. Vosk or Whisper)
- Text-to-speech responses
- Custom user-defined commands via a config file
- Cross-platform support