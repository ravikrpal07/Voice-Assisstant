import speech_recognition as sr

recognizer = sr.Recognizer()

def listen_once():
    with sr.Microphone() as source:
        print("Adjusting for background noise... please wait")
        recognizer.adjust_for_ambient_noise(source, duration=1)

        print("Listening... speak now")
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            print("No speech detected. Try again.")
            return None

    try:
        print("Recognizing...")
        text = recognizer.recognize_google(audio)  
        return text
    except sr.UnknownValueError:
        print("Sorry, I couldn't understand that.")
    except sr.RequestError as e:
        print(f"Could not reach the speech service: {e}")
    return None

if __name__ == "__main__":
    print("Say 'stop' to quit.\n")
    while True:
        text = listen_once()
        if text:
            print(f"You said: {text}\n")
            if text.lower().strip() == "stop":
                print("Goodbye!")
                break