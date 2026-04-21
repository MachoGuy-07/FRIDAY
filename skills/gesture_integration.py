import subprocess
import os

# Placeholder for the gesture process
_gesture_process = None

def toggle_gesture_controls(enable: bool) -> str:
    """Starts or stops the gesture control background script."""
    global _gesture_process
    
    # Check if the script exists from the previous project
    script_path = "gesture_controls.py" # You may need to update this path
    
    if enable:
        if _gesture_process and _gesture_process.poll() is None:
            return "Gesture controls are already active."
        
        if not os.path.exists(script_path):
            return f"I cannot find the gesture control script at {script_path}. Please place it in the project root."
        
        try:
            # Start in background
            _gesture_process = subprocess.Popen(["python3", script_path])
            return "Activating gesture controls."
        except Exception as e:
            return f"Error activating gestures: {e}"
    else:
        if _gesture_process and _gesture_process.poll() is None:
            _gesture_process.terminate()
            _gesture_process = None
            return "Deactivating gesture controls."
        else:
            return "Gesture controls are not currently active."
