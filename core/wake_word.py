import speech_recognition as sr

def listen_for_wake_word(wake_word: str = "friday") -> bool:
    """Continuously listens offline using pocketsphinx until the wake word is heard."""
    recognizer = sr.Recognizer()
    
    with sr.Microphone() as source:
        print(f"Listening for wake word: '{wake_word}'...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        
        while True:
            try:
                # Use short phrase time limit for wake word detection
                audio = recognizer.listen(source, timeout=1, phrase_time_limit=3)
                # Use Google Speech Recognition for much higher accuracy
                text = recognizer.recognize_google(audio).lower()
                print(f"[Debug] Heard: {text}")
                
                # Check for "friday" in the text
                if wake_word in text:
                    print("Wake word detected!")
                    return True
            except sr.WaitTimeoutError:
                # No speech detected, loop again
                pass
            except sr.UnknownValueError:
                # Audio didn't make sense to Sphinx, ignore
                pass
            except Exception as e:
                print(f"Wake word error: {e}")
                pass

if __name__ == "__main__":
    print("Testing wake word detection...")
    if listen_for_wake_word():
        print("Success! Wake word works.")
