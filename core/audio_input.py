import speech_recognition as sr

def listen() -> str:
    """Listens to the microphone and returns the transcribed text."""
    recognizer = sr.Recognizer()
    
    with sr.Microphone() as source:
        print("Adjusting for ambient noise...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("Listening...")
        
        try:
            # timeout=5 limits how long it waits for speech to start
            # phrase_time_limit=10 limits the length of the phrase
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            return ""

    try:
        print("Recognizing...")
        # Using Google's free web speech API for now.
        # Alternatively, could use whisper local model for better privacy/accuracy offline
        text = recognizer.recognize_google(audio)
        print(f"You said: {text}")
        return text.lower()
    except sr.UnknownValueError:
        print("Sorry, I could not understand the audio.")
        return ""
    except sr.RequestError as e:
        print(f"Could not request results from Google Speech Recognition service; {e}")
        return ""

if __name__ == "__main__":
    # Test the listening capability
    print("Test: Please say something.")
    result = listen()
    if result:
        print(f"Result: {result}")
