import subprocess

def speak(text: str):
    """Converts text to speech and plays it using native macOS 'say'."""
    print(f"FRIDAY: {text}")
    # Using a female voice like Samantha or Victoria (built into macOS)
    # The rate can be adjusted with the -r flag (default is around 175)
    try:
        subprocess.run(["say", "-v", "Samantha", "-r", "185", text], check=True)
    except Exception as e:
        print(f"Error speaking: {e}")

if __name__ == "__main__":
    # Test the voice
    speak("Hello, I am Friday. All systems are online.")
