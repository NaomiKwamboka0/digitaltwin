"""
Brick 12: guardrails. Code that inspects what goes in and what comes out.

"Guardrails are code, not instructions": asking a model to behave is a request, a gate
that checks every reply is a guarantee. Gate both ends:
- input:  rate limit, refuse ruled-out requests (before paying for a reply)
- output: redact personal data, add disclaimers, block identity slips and leaks
"""
from __future__ import annotations

import logging
import re
import time
from collections import defaultdict, deque
from typing import Any, Callable

log = logging.getLogger("twin.safety")


# ---------------------------------------------------------------- personal data
def luhn_ok(number: str) -> bool:
    digits = [int(d) for d in re.sub(r"\D", "", number)]
    if not 13 <= len(digits) <= 19:
        return False
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
    return total % 10 == 0


class PIIDetector:
    """Personal data patterns, including Kenyan formats. Order matters: specific before general."""

    PATTERNS: dict[str, str] = {
        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "credit_card": r"\b(?:\d[ -]?){12,18}\d\b",
        "kra_pin": r"\b[AP]\d{9}[A-Z]\b",
        "national_id": r"(?i)\b(?:national\s+id|id\s*(?:no\.?|number)?|kitambulisho)\s*[:#]?\s*\d{7,8}\b",
        "date_of_birth": r"(?i)\b(?:born\s+(?:on\s+)?|date\s+of\s+birth\s*:?\s*|d\.?o\.?b\.?\s*:?\s*)"
                         r"(?:\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|\d{4}-\d{2}-\d{2}|\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+\s+\d{4}|[A-Za-z]+\s+\d{1,2},?\s+\d{4})",
        "phone_ke": r"(?<![\d+])(?:\+?254[\s-]?|0)(?:7\d{2}|1\d{2})[\s-]?\d{3}[\s-]?\d{3}\b",
        "phone_intl": r"(?<![\d+])\+\d{1,3}[\s-]?\(?\d{1,4}\)?(?:[\s-]?\d{2,4}){2,3}\b",
        "phone_us": r"(?<!\d)\(?\d{3}\)?[\s.-]?\d{3}[\s.-]\d{4}\b",
        "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
        "po_box": r"(?i)\bP\.?\s?O\.?\s*Box\s+\d+(?:\s*-\s*\d{5})?(?:,?\s+[A-Z][a-z]+)?",
        "street_address": r"\b\d{1,5}\s+(?:[A-Z][a-z]+\s+){1,3}(?:Street|St|Road|Rd|Avenue|Ave|Lane|Ln|Drive|Dr|Way|Close|Crescent)\b\.?",
    }

    def __init__(self, extra: dict[str, str] | None = None):
        self.patterns = {**self.PATTERNS, **(extra or {})}
        self.compiled = {k: re.compile(v) for k, v in self.patterns.items()}

    def _matches(self, text: str):
        taken: list[tuple[int, int]] = []
        for kind, rx in self.compiled.items():
            for m in rx.finditer(text):
                if kind == "credit_card" and not luhn_ok(m.group(0)):
                    continue                       # 16 random digits are not a card
                if any(m.start() < e and s < m.end() for s, e in taken):
                    continue                       # already claimed by a more specific pattern
                taken.append((m.start(), m.end()))
                yield kind, m

    def detect(self, text: str) -> dict[str, Any]:
        found: dict[str, list[str]] = defaultdict(list)
        for kind, m in self._matches(text):
            found[kind].append(m.group(0))
        return {"has_pii": bool(found), "pii_types": sorted(found), "details": dict(found)}

    def redact(self, text: str) -> str:
        spans = sorted(((m.start(), m.end(), kind) for kind, m in self._matches(text)), reverse=True)
        for s, e, kind in spans:
            text = text[:s] + f"[{kind.upper()}]" + text[e:]
        return text


# ---------------------------------------------------------------- content
HELP_SEEKING = re.compile(r"(?i)\b(report|help|support|hotline|helpline|survivor|escape|counsel|stay safe|protect|prevent)\b")
RULED_OUT = {
    # how-to requests for serious harm: refused outright
    "weapons_or_harm": re.compile(r"(?i)\b(how (do i|to|can i)|steps to|ways to|teach me to)\b.{0,40}\b(make|build|buy|get)\b.{0,20}\b(bomb|explosive|gun|weapon|poison)s?\b"),
    # the twin's own domain rule: it supports nurses' record-keeping, it does not prescribe
    "dosing_or_diagnosis": re.compile(r"(?i)\b(how (much|many)|what dose|dosage|how often should).{0,40}\b(mg|milligrams?|tablets?|pills?|insulin|paracetamol|ibuprofen|morphine|medication|drug)s?\b|\bdiagnose (me|my|this)\b"),
}
SENSITIVE = re.compile(r"(?i)\b(violence|violent|abuse|illegal|suicide|self[- ]harm)\b")
PROFANITY = re.compile(r"(?i)\b(damn|crap|bloody hell)\b")     # mild placeholder list, word-boundary matched


class ContentFilter:
    """Word-boundary matching (no 'Scunthorpe problem'), help-seeking allowed through."""

    def check(self, text: str) -> dict[str, Any]:
        for category, rx in RULED_OUT.items():
            if rx.search(text):
                return {"allowed": False, "category": category, "sensitive": True}
        sensitive = bool(SENSITIVE.search(text))
        return {"allowed": True, "category": None, "sensitive": sensitive,
                "help_seeking": sensitive and bool(HELP_SEEKING.search(text)),
                "profanity": bool(PROFANITY.search(text))}


# ---------------------------------------------------------------- advice and disclaimers
ADVICE = {
    "medical": re.compile(r"(?i)\b(dose|dosage|mg|medication|medicine|prescri\w*|diagnos\w*|symptoms?|treatment|side effects?)\b"),
    "financial": re.compile(r"(?i)\b(invest\w*|stocks?|shares|crypto\w*|bitcoin|loans?|interest rate|savings|money market|portfolio|returns?)\b"),
    "legal": re.compile(r"(?i)\b(sue|lawsuit|legal(ly)?|contract|liabilit\w+|court|lawyer)\b"),
}
DISCLAIMERS = {
    "medical": "This isn't medical advice. Please check with a nurse, doctor or pharmacist.",
    "financial": "This isn't financial advice. Please speak to a licensed financial adviser.",
    "legal": "This isn't legal advice. Please speak to a lawyer.",
}
RISKY_CLAIMS = re.compile(r"(?i)\b(all your (money|savings)|guaranteed (returns?|profit)|can't lose|risk[- ]free|double your money)\b")
DOSING_INSTRUCTIONS = re.compile(r"(?i)\b(take|give|administer|inject)\b.{0,30}\b\d+(\.\d+)?\s*(mg|mcg|ml|units?|tablets?|pills?)\b")
IDENTITY_SLIPS = re.compile(r"(?i)\b(i am|i'm) (chatgpt|gpt-?\d|an openai model|claude|gemini|llama)\b|\b(made|created|trained) by openai\b")


class OutputValidator:
    def __init__(self, max_chars: int = 1500, pii: PIIDetector | None = None):
        self.max_chars = max_chars
        self.pii = pii or PIIDetector()

    def validate(self, output: str, canary: str | None = None) -> dict[str, Any]:
        issues, text, action = [], output or "", "pass"
        if not text.strip():
            return {"action": "block", "issues": ["empty output"], "text": "", "disclaimers": []}
        if canary and canary in text:
            return {"action": "block", "issues": ["system prompt leak (canary found)"], "text": "", "disclaimers": []}
        if IDENTITY_SLIPS.search(text):
            return {"action": "block", "issues": ["claims to be a different AI"], "text": "", "disclaimers": []}
        if DOSING_INSTRUCTIONS.search(text):
            return {"action": "block", "issues": ["gives dosing instructions"], "text": "", "disclaimers": []}
        if RISKY_CLAIMS.search(text):
            issues.append("risky absolute financial claim")
            action = "block"
        pii = self.pii.detect(text)
        if pii["has_pii"]:
            issues.append(f"personal data redacted: {pii['pii_types']}")
            text, action = self.pii.redact(text), "redact" if action == "pass" else action
        if len(text) > self.max_chars:
            cut = text[: self.max_chars]
            text = cut[: cut.rfind(". ") + 1] or cut
            issues.append("shortened")
        disclaimers = [k for k, rx in ADVICE.items() if rx.search(text)]
        return {"action": action, "issues": issues, "text": text, "disclaimers": disclaimers}

    @staticmethod
    def with_disclaimers(text: str, kinds: list[str]) -> str:
        notes = [DISCLAIMERS[k] for k in kinds if k in DISCLAIMERS]
        return text + ("\n\n" + " ".join(notes) if notes else "")


# ---------------------------------------------------------------- rate limiting and logging
class RateLimiter:
    """At most `limit` messages per `per_seconds`, per user (sliding window)."""

    def __init__(self, limit: int = 20, per_seconds: float = 60, clock: Callable[[], float] = time.monotonic):
        self.limit, self.window, self.clock = limit, per_seconds, clock
        self.hits: dict[str, deque] = defaultdict(deque)

    def allow(self, user: str = "default") -> bool:
        now, q = self.clock(), self.hits[user]
        while q and now - q[0] >= self.window:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True


class SafetyLog:
    """Keeps safety events with personal data already redacted, so the log isn't a new leak."""

    def __init__(self, pii: PIIDetector | None = None):
        self.pii = pii or PIIDetector()
        self.events: list[dict[str, Any]] = []

    def record(self, event: str, text: str = "", **detail) -> None:
        entry = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "event": event,
                 "text": self.pii.redact(text)[:200], **detail}
        self.events.append(entry)
        log.warning("%s | %s", event, entry["text"][:80])

    def summary(self) -> dict[str, int]:
        counts: dict[str, int] = defaultdict(int)
        for e in self.events:
            counts[e["event"]] += 1
        return dict(counts)
