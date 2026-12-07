import os
import subprocess
import speech_recognition as sr

recognizer = sr.Recognizer()

# Spoken name -> what Windows should launch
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
}

# Spoken name -> Windows process name (check Task Manager > Details tab)
# Do NOT add explorer.exe here: killing it removes your taskbar and desktop.
PROCESS_MAP = {
    "notepad": "notepad.exe",
    "calculator": "CalculatorApp.exe",  
    "paint": "mspaint.exe",
    "command prompt": "cmd.exe",
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "word": "WINWORD.EXE",
    "excel": "EXCEL.EXE",
    "powerpoint": "POWERPNT.EXE",
    "settings": "SystemSettings.exe",
    "whatsapp": "WhatsApp.exe",
}

OPEN_TRIGGERS = ("open ", "launch ", "start ")
CLOSE_TRIGGERS = ("close ", "quit ", "exit ")
STOP_WORDS = ("stop", "exit", "quit")


def listen_once():
    with sr.Microphone() as source:
        print("Listening... speak now")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
        except sr.WaitTimeoutError:
            print("No speech detected.")
            return None

    try:
        return recognizer.recognize_google(audio).lower().strip()
    except sr.UnknownValueError:
        print("Couldn't understand that.")
    except sr.RequestError as e:
        print(f"Speech service error: {e}")
    return None


def open_app(app_name):
    """Try the dictionary first, then fall back to AppOpener."""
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

    # Fallback: AppOpener can find many installed apps by name
    try:
        from AppOpener import open as appopen
        appopen(app_name, match_closest=True, output=False)
        return True
    except Exception as e:
        print(f"AppOpener couldn't open '{app_name}': {e}")
        return False


def close_app(app_name, force=False):
    """Try taskkill with the process map, then fall back to AppOpener."""
    process = PROCESS_MAP.get(app_name)

    if process:
        cmd = ["taskkill", "/im", process]
        if force:
            cmd.append("/f")  # force kill: unsaved work is lost
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            return True
        print((result.stdout or result.stderr).strip())

    # Fallback: AppOpener can also close apps by name
    try:
        from AppOpener import close as appclose
        appclose(app_name, match_closest=True, output=False)
        return True
    except Exception as e:
        print(f"Could not close '{app_name}': {e}")
        return False


def handle_command(text):
    """Handle phrases like 'open notepad' or 'close notepad'."""
    # Check close first so "exit notepad" works as a close command
    for trigger in CLOSE_TRIGGERS:
        if text.startswith(trigger):
            app_name = text[len(trigger):].strip()
            print(f"Closing {app_name}...")
            if close_app(app_name):
                print(f"Done: {app_name} closed.\n")
            else:
                print(f"Couldn't close '{app_name}'. Is it running?\n")
            return

    for trigger in OPEN_TRIGGERS:
        if text.startswith(trigger):
            app_name = text[len(trigger):].strip()
            print(f"Opening {app_name}...")
            if open_app(app_name):
                print(f"Done: {app_name} opened.\n")
            else:
                print(f"Sorry, I don't know how to open '{app_name}'.\n")
            return

    print("Try 'open notepad' or 'close notepad'.\n")


if __name__ == "__main__":
    print("Say 'open notepad', 'close notepad', etc. Say 'stop' to quit.\n")
    while True:
        text = listen_once()
        if not text:
            continue

        print(f"You said: {text}")

        # Only exact matches stop the program, so "exit notepad" still closes Notepad
        if text in STOP_WORDS:
            print("Goodbye!")
            break

        handle_command(text)