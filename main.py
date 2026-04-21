import re
import time

from core.wake_word import listen_for_wake_word
from core.audio_input import listen
from core.audio_output import speak
from core.ai_brain import AIBrain

from skills.system_control import open_application, adjust_volume, get_system_status
from skills.web_search import search_web, search_news, format_search_results
from skills.gesture_integration import toggle_gesture_controls

# --------------------------------------------------------------------------- #
#  Intent detection helpers
# --------------------------------------------------------------------------- #

_STOP_WORDS = {"stop", "exit", "quit", "goodbye", "sleep", "shut down", "shutdown"}

def _extract_app(text: str) -> str:
    """Pull the app name from phrases like 'open safari'."""
    cleaned = re.sub(r'\b(open|launch|start|run)\b', '', text, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r'\bplease\b', '', cleaned, flags=re.IGNORECASE).strip()
    return cleaned

def _extract_volume(text: str) -> int | None:
    nums = re.findall(r'\d+', text)
    return int(nums[0]) if nums else None

def _detect_intent(text: str) -> str:
    """Return one of: stop | open_app | volume | system_status |
                       news | web_search | gesture_on | gesture_off | chat"""
    t = text.lower()

    if any(w in t for w in _STOP_WORDS):
        return "stop"
    if re.search(r'\b(open|launch|start)\b', t) and len(t.split()) <= 6:
        return "open_app"
    if "volume" in t and re.search(r'\d+', t):
        return "volume"
    if "system status" in t or ("status" in t and "system" in t):
        return "system_status"
    if re.search(r'\b(news|headlines|top stories)\b', t) and not re.search(r'\b(about|on|regarding)\b', t):
        return "news"
    if re.search(r'\bgesture\b', t):
        return "gesture_on" if re.search(r'\b(on|activate|start|enable)\b', t) else "gesture_off"
    # Everything else → web_search + AI answer
    return "web_search"

# --------------------------------------------------------------------------- #
#  Main loop
# --------------------------------------------------------------------------- #

def main():
    print("Initializing FRIDAY...")
    brain = AIBrain()
    speak("Initialization complete. All systems are online. I am ready.")

    # Conversation context: remember recent topics for follow-ups
    last_topic: str = ""          # e.g. "Henry Zeffman Robbins revelations Starmer"
    last_search_context: str = "" # raw search snippets from last query

    while True:
        try:
            # ── 1. Wake word ──────────────────────────────────────────────── #
            listen_for_wake_word("friday")
            speak("Yes?")

            # ── 2. Listen for command ─────────────────────────────────────── #
            command = listen()
            if not command:
                continue

            intent = _detect_intent(command)
            response = ""

            # ── 3. Dispatch ───────────────────────────────────────────────── #

            if intent == "stop":
                speak("Goodbye. Powering down.")
                break

            elif intent == "open_app":
                app = _extract_app(command)
                response = open_application(app) if app else "Which application should I open?"

            elif intent == "volume":
                level = _extract_volume(command)
                response = adjust_volume(level) if level is not None else "I didn't catch the volume level."

            elif intent == "system_status":
                response = get_system_status()

            elif intent == "news":
                # Fetch live news headlines relevant to optional topic
                topic_match = re.search(r'news\s+(?:about|on|regarding)?\s*(.*)', command, re.IGNORECASE)
                news_query = topic_match.group(1).strip() if topic_match and topic_match.group(1).strip() else "top news today"
                results = search_news(news_query, max_results=4)
                if results:
                    headlines = [r.get("title", "") for r in results]
                    last_topic = " ".join(headlines[:2])   # remember for follow-ups
                    last_search_context = format_search_results(results)
                    # Let the AI narrate the headlines naturally
                    raw = "Here are the top headlines: " + ". ".join(headlines[:4]) + "."
                    if brain.cloud_model_ready:
                        response = brain.generate_response(
                            f"Summarise these news headlines in two or three spoken sentences: {raw}",
                            context=""
                        )
                    else:
                        response = raw
                else:
                    response = "I was unable to fetch the news right now."

            elif intent in ("gesture_on", "gesture_off"):
                response = toggle_gesture_controls(intent == "gesture_on")

            else:  # web_search / chat / follow-up
                # Build the search query: if it sounds like a follow-up, blend with last topic
                follow_up_signals = {"tell me more", "more about", "explain", "what happened",
                                     "why", "how", "who is", "details", "elaborate"}
                is_follow_up = any(sig in command.lower() for sig in follow_up_signals) and last_topic

                if is_follow_up:
                    search_query = f"{last_topic} {command}"
                else:
                    search_query = command

                print(f"[Web Search] Query: {search_query}")
                results = search_web(search_query, max_results=4)
                context = format_search_results(results) if results else last_search_context

                # Update memory
                if results:
                    last_search_context = context
                    last_topic = command  # new topic

                response = brain.generate_response(command, context=context)

            # ── 4. Speak ──────────────────────────────────────────────────── #
            speak(response)

        except KeyboardInterrupt:
            print("\nShutting down manually.")
            break
        except Exception as e:
            print(f"[Main loop error] {e}")
            speak("I encountered an unexpected error. Please try again.")
            time.sleep(1)


if __name__ == "__main__":
    main()
