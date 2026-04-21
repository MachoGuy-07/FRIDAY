import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

SYSTEM_PROMPT = """You are FRIDAY, an advanced AI personal assistant.
You are highly intelligent, efficient, and professional, with a slight dry wit inspired by the AI from Iron Man.
Keep your answers concise and conversational — they will be spoken aloud by a text-to-speech engine.
Do NOT use markdown formatting (asterisks, hashes, bullet points, dashes etc) — plain spoken sentences only.
When you are given web search results as context, use them to answer accurately and naturally.
If a question is ambiguous, ask for clarification in one short sentence."""

class AIBrain:
    def __init__(self):
        self.ready = False
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

        groq_key = os.getenv("GROQ_API_KEY")
        if groq_key:
            try:
                self.client = Groq(api_key=groq_key)
                # Verify connection with a lightweight ping
                self.client.chat.completions.create(
                    model="llama3-8b-8192",
                    messages=[{"role": "user", "content": "ping"}],
                    max_tokens=5,
                )
                self.model = "llama3-70b-8192"  # Use the bigger model for quality
                self.ready = True
                print(f"Cloud LLM (Groq / {self.model}) ready.")
            except Exception as e:
                print(f"Groq init failed: {e}")
        else:
            print("No GROQ_API_KEY found — running in web-search fallback mode.")
            print("Set GROQ_API_KEY in your .env file for full AI responses.")

    def generate_response(self, prompt: str, context: str = "") -> str:
        """Generates a spoken response, optionally grounded in web search context."""
        if context:
            full_prompt = (
                f"Use the following real-time web search results to help answer the question.\n\n"
                f"Search results:\n{context}\n\n"
                f"User question: {prompt}"
            )
        else:
            full_prompt = prompt

        if self.ready:
            try:
                # Append user message to rolling history (for follow-up awareness)
                self.history.append({"role": "user", "content": full_prompt})

                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=self.history,
                    max_tokens=300,
                    temperature=0.7,
                )
                reply = response.choices[0].message.content.strip()

                # Append assistant reply to history
                self.history.append({"role": "assistant", "content": reply})

                # Keep history from growing too large (last 20 messages + system prompt)
                if len(self.history) > 21:
                    self.history = [self.history[0]] + self.history[-20:]

                return reply
            except Exception as e:
                print(f"Groq error: {e}")
                return self._fallback_answer(context)
        else:
            return self._fallback_answer(context)

    def _fallback_answer(self, context: str) -> str:
        """When no LLM is available, read the first search snippet aloud."""
        if not context:
            return (
                "I don't have an AI model configured. "
                "Please add a GROQ_API_KEY to the .env file so I can answer properly."
            )
        lines = [l for l in context.splitlines() if l.strip()]
        if lines:
            first = lines[0]
            if first.startswith("[Result"):
                first = first.split("]", 1)[-1].strip()
            return f"Based on what I found online: {first}"
        return "I found some results but couldn't parse them. Please try again."


if __name__ == "__main__":
    brain = AIBrain()
    if brain.ready:
        answer = brain.generate_response("Hello Friday, are you online and ready?")
        print("FRIDAY:", answer)
