import subprocess
import re

def open_application(app_name: str) -> str:
    """Opens a Mac application by name."""
    try:
        # Simple sanitization
        app_name = re.sub(r'[^a-zA-Z0-9 ]', '', app_name)
        subprocess.run(["open", "-a", app_name], check=True)
        return f"Opening {app_name}."
    except subprocess.CalledProcessError:
        return f"I could not find an application named {app_name}."
    except Exception as e:
        return f"Error opening application: {e}"

def adjust_volume(level: int) -> str:
    """Adjusts the Mac system volume (0-100)."""
    try:
        # Clamp between 0 and 100
        level = max(0, min(100, level))
        script = f"set volume output volume {level}"
        subprocess.run(["osascript", "-e", script], check=True)
        return f"Volume set to {level} percent."
    except Exception as e:
        return f"Error adjusting volume: {e}"

def get_system_status() -> str:
    """Returns basic system status (example)."""
    return "All system diagnostics are green. Hardware is functioning within normal parameters."
