"""
Brick 14-17: one twin, several front doors.

The web app (app/streamlit_app.py) and the WhatsApp bot (whatsapp/bot.py) both talk to the
twin through ChatSession, so commands, language handling and live/offline mode behave the
same everywhere. Only the interface changes.
"""
from __future__ import annotations

import os
import re
import time
from typing import Any

import digital_twin as dt

SWAHILI_WORDS = {
    "habari", "mambo", "sasa", "jambo", "asante", "tafadhali", "naomba", "nini", "wewe", "mimi",
    "ndiyo", "hapana", "karibu", "kazi", "leo", "kesho", "saidia", "nisaidie", "nani", "wapi",
    "lini", "gani", "vipi", "shikamoo", "sawa", "pole", "nina", "unaweza", "kwa", "na", "ya",
    "ni", "msaada", "unisaidie", "niambie", "kuhusu", "yake", "yako", "huyu", "hii", "je", "anafanya",
}
GREETINGS = {"hi", "hello", "hey", "habari", "mambo", "sasa", "jambo", "niaje", "hujambo", "shikamoo"}

TEXT = {
    "en": {
        "welcome": "Hi! I'm Naomi's digital twin. Ask me about her work, projects, education or routine. "
                   "I can also do sums, keep a to-do list and track runs.",
        "help": "You can ask:\n1. What is HatuaCare?\n2. What do I usually do after work?\n3. Remind me to ...\n"
                "4. What's 15% of 2400?\nSend *reset* to start over.",
        "reset": "Fresh conversation started.",
        "offline": "(Offline mode: answers come straight from my notes and tools.)",
        "media": "I can only read text for now. Could you type your question?",
    },
    "sw": {
        "welcome": "Habari! Mimi ni pacha wa kidijitali wa Naomi. Niulize kuhusu kazi yake, miradi, masomo au ratiba yake.",
        "help": "Unaweza kuuliza:\n1. HatuaCare ni nini?\n2. Naomi hufanya nini baada ya kazi?\n3. Nikumbushe ...\n"
                "Tuma *reset* kuanza upya.",
        "reset": "Tumeanza mazungumzo mapya.",
        "offline": "(Hali ya nje ya mtandao: majibu yanatoka moja kwa moja kwenye maelezo yangu.)",
        "media": "Kwa sasa nasoma maandishi tu. Tafadhali andika swali lako.",
        "notes_in_english": "Kutoka kwenye maelezo yangu (yameandikwa kwa Kiingereza):",
    },
}
MENU = {"1": "What is HatuaCare?", "2": "What do I usually do after work?", "4": "What's 15% of 2400?"}


def detect_language(text: str) -> str:
    """'sw' if the message looks like Kiswahili, else 'en'. A word list is enough to pick a reply language."""
    words = re.findall(r"[a-z]+", text.lower())
    if not words:
        return "en"
    hits = sum(w in SWAHILI_WORDS for w in words)
    return "sw" if hits >= max(1, len(words) // 3) else "en"


def split_for_whatsapp(text: str, limit: int = 1500) -> list[str]:
    """Twilio rejects WhatsApp bodies over 1,600 characters; split on paragraph or sentence breaks."""
    parts, current = [], ""
    for piece in re.split(r"(?<=\n\n)|(?<=[.!?] )", text):
        if len(current) + len(piece) > limit and current:
            parts.append(current.strip())
            current = ""
        while len(piece) > limit:
            parts.append(piece[:limit])
            piece = piece[limit:]
        current += piece
    if current.strip():
        parts.append(current.strip())
    return parts or [""]


def get_api_key() -> str | None:
    try:                                            # Colab
        from google.colab import userdata
        return userdata.get("GROQ_API_KEY")
    except Exception:
        return os.environ.get("GROQ_API_KEY")


class ChatSession:
    """One person's conversation with the twin, on any channel."""

    def __init__(self, api_key: str | None = None, user: str = "web", **twin_kwargs):
        self.live = bool(api_key)
        self.twin = dt.load_twin(dt.GroqClient(api_key) if api_key else None, **twin_kwargs)
        self.user = user
        self.created = self.last_active = time.time()
        self.history: list[dict[str, Any]] = []

    def reply(self, text: str) -> str:
        # last_active is set by whoever owns the session (the WhatsApp bot uses its own clock),
        # so it isn't touched here. Found by the 25-hour expiry test in notebook 17.
        text = (text or "").strip()
        lang = detect_language(text)
        lowered = text.lower().strip(" .!?")
        if lowered in {"reset", "start over", "anza upya"}:
            self.twin.start_over()
            self.history = []
            return TEXT[lang]["reset"]
        if lowered in {"help", "menu", "msaada"}:
            return TEXT[lang]["help"]
        if lowered in MENU:
            text = MENU[lowered]
        elif lowered.split() and lowered.split()[0] in GREETINGS and len(lowered.split()) <= 3:
            return TEXT[lang]["welcome"]         # "hi", "Habari yako?", "hello there"
        if self.live:
            question = text + ("\n\n(Reply in Kiswahili.)" if lang == "sw" else "")
            try:
                answer = self.twin.ask(question, user=self.user)
            except Exception as err:                  # network or API trouble: degrade, don't crash
                answer = self.twin.answer_offline(text, user=self.user) + f"\n\n(Live model unavailable: {type(err).__name__}.)"
        else:
            if lang == "sw":
                # Security checks run on the ORIGINAL message, before any words are removed.
                if self.twin.detector.detect(text)["is_injection"]:
                    self.twin.safety_log.record("injection_blocked", text)
                    return dt.BLOCKED_INPUT
                # The notes are in English: search with the Kiswahili function words removed.
                keywords = " ".join(w for w in re.findall(r"[\w%*+/.-]+", text) if w.lower() not in SWAHILI_WORDS)
                answer = self.twin.answer_offline(keywords or text, user=self.user)
                if answer not in (dt.REFUSAL, dt.BLOCKED_INPUT) and not answer.startswith("I can't"):
                    answer = TEXT["sw"]["notes_in_english"] + "\n" + answer
            else:
                answer = self.twin.answer_offline(text, user=self.user)
        self.history += [{"role": "user", "content": text, "time": time.time()},
                         {"role": "assistant", "content": answer, "time": time.time(),
                          "tools": [t["action"] for t in self.twin.last_trace]}]
        return answer

    def stats(self) -> dict[str, Any]:
        return {"questions": sum(m["role"] == "user" for m in self.history),
                "tools_used": sum(len(m.get("tools", [])) for m in self.history),
                "safety_events": self.twin.safety_log.summary(),
                "mode": "live (Groq)" if self.live else "offline"}
