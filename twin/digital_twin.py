"""
Naomi's digital twin, built brick by brick.

Week 1 (LLM foundations)
    Brick 1  probability      routine -> P(activity) and P(next | current)
    Brick 2  anatomy          profile text the model tokenizes and embeds
    Brick 3  attention        the model attends over everything in the prompt
    Brick 4  prompting        system instruction: role, knowledge, constraints, tone
    Brick 5  API              Groq chat completions (OpenAI-compatible)
Week 2 (working memory)
    Brick 6  text processing  notes split into chunks by section
    Brick 7  context window   token budget + memory policy (pinned, recent, summary)
    Brick 8  embeddings       TF-IDF vectors compared by cosine similarity
    Brick 9  RAG              retrieve relevant notes, answer only from them

Usage:
    export GROQ_API_KEY=...                       # free key from https://console.groq.com
    python twin/digital_twin.py                   # chat; /reset starts over, /memory shows it, /quit leaves
    python twin/digital_twin.py --ask "What is HatuaCare?"
    python twin/digital_twin.py --offline --ask "What is HatuaCare?"   # no API call: shows notes + prompt
    python twin/digital_twin.py --show-prompt     # print the system instruction

Edit twin/profile.json (routine) and twin/notes.md (what the twin knows).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import requests

HERE = Path(__file__).parent
BASE_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "llama-3.3-70b-versatile"
ACTIVITY = {0: "Sleep", 1: "Work", 2: "Exercise", 3: "Social", 4: "Leisure"}


# ---------------------------------------------------------------- Brick 5: API
class GroqClient:
    """The five universal API components in one small class."""

    def __init__(self, api_key: str, base_url: str = BASE_URL, default_model: str = MODEL_NAME):
        self.api_key = api_key
        self.base_url = base_url
        self.default_model = default_model

    def chat(self, messages: list[dict], model: str | None = None, temperature: float = 0) -> str:
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {"model": model or self.default_model, "messages": messages, "temperature": temperature}
        response = requests.post(self.base_url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]


# ---------------------------------------------------------------- Brick 1: probability
def routine_summary(routine: list[int]) -> str:
    counts = Counter(routine)
    share = ", ".join(f"{ACTIVITY[a]} {c / len(routine):.0%}" for a, c in counts.most_common())
    transitions: dict[int, Counter] = {}
    for cur, nxt in zip(routine, routine[1:]):
        transitions.setdefault(cur, Counter())[nxt] += 1
    likely = ", ".join(
        f"after {ACTIVITY[c]} usually {ACTIVITY[n.most_common(1)[0][0]]}" for c, n in transitions.items()
    )
    return f"Activity share over {len(routine)} days: {share}. Transitions: {likely}."


# ---------------------------------------------------------------- Brick 4: prompting
def build_system_instruction(name: str, profile: str, routine: list[int]) -> str:
    return (
        f"ROLE: You are the digital twin of {name}. Act as her assistant who knows her well.\n"
        f"KNOWLEDGE:\n- Profile: {profile.strip()}\n- Routine data: {routine_summary(routine)}\n"
        "- NOTES: relevant notes are added to the user's message under CONTEXT when available.\n"
        "CONSTRAINTS: Base every answer on the profile, the routine data and the CONTEXT notes. If they "
        "don't cover something, say you don't know yet and ask one question. Never invent events, people or numbers.\n"
        "TONE: Warm, direct, short. Plain sentences, no long lists unless asked."
    )


# ---------------------------------------------------------------- Brick 6: text processing
def split_notes(text: str, max_words: int = 60) -> list[dict]:
    """One chunk per '## ' section; long sections are cut by sentence with one sentence of overlap."""
    chunks: list[dict] = []
    for block in re.split(r"\n(?=## )", text):
        lines = block.strip().splitlines()
        if not lines or not lines[0].startswith("## "):
            continue
        section = lines[0][3:].strip()
        sentences = re.split(r"(?<=[.!?])\s+", " ".join(" ".join(lines[1:]).split()))
        current: list[str] = []
        for s in sentences:
            if current and len(" ".join(current + [s]).split()) > max_words:
                chunks.append({"section": section, "text": " ".join(current)})
                current = current[-1:]
            current.append(s)
        if current:
            chunks.append({"section": section, "text": " ".join(current)})
    return chunks


# ---------------------------------------------------------------- Brick 8: embeddings
STOP = {"the", "a", "an", "and", "or", "but", "is", "are", "was", "were", "in", "on", "at", "to", "for", "of",
        "with", "by", "i", "my", "me", "it", "this", "that", "as", "from", "so", "be", "there", "which", "what",
        "do", "does", "did", "how", "since", "who", "about", "am", "m", "s", "ve", "when", "where", "you",
        "your", "she", "her", "naomi"}
SYNONYMS = {
    "maths": "mathematics", "math": "mathematics", "uni": "university", "postgraduate": "post graduate",
    "programme": "program", "masters": "post graduate program", "start": "co-founded founded",
    "started": "co-founded founded", "company": "co-founded", "job": "work engineer", "employer": "work",
    "exercise": "run", "jogging": "run",
}


def stem(word: str) -> str:
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)]
            if len(word) > 3 and word[-1] == word[-2]:
                word = word[:-1]
            break
    return word


def tokens(text: str) -> list[str]:
    return [stem(t) for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]


class NotesIndex:
    """TF-IDF vectors for each chunk, compared to the question by cosine similarity."""

    def __init__(self, chunks: list[dict]):
        self.chunks = chunks
        docs = [tokens(f"{c['section']}. {c['text']}") for c in chunks]
        df = Counter(w for d in docs for w in set(d))
        self.idf = {w: math.log((1 + len(docs)) / (1 + n)) + 1 for w, n in df.items()}
        self.vectors = [self._vector(d) for d in docs]

    def _vector(self, words: list[str]) -> dict[str, float]:
        v = {w: (1 + math.log(n)) * self.idf[w] for w, n in Counter(words).items() if w in self.idf}
        norm = math.sqrt(sum(x * x for x in v.values()))
        return {w: x / norm for w, x in v.items()} if norm else {}

    def search(self, query: str, k: int = 3) -> list[tuple[float, dict]]:
        extra = [SYNONYMS[w] for w in re.findall(r"[a-z]+", query.lower()) if w in SYNONYMS]
        q = self._vector(tokens(query + " " + " ".join(extra)))
        scored = [(sum(q.get(w, 0) * x for w, x in v.items()), c) for v, c in zip(self.vectors, self.chunks)]
        return sorted(scored, key=lambda p: -p[0])[:k]


# ---------------------------------------------------------------- Brick 7: context window
def count_tokens(text: str) -> int:
    """Rule of thumb: about 4 characters per token."""
    return max(1, round(len(text) / 4)) if text else 0


FACT_CUES = re.compile(
    r"\b(\d+|monday|tuesday|wednesday|thursday|friday|saturday|sunday|today|tomorrow|tonight|am|pm|"
    r"remind|remember|deadline|due|need|needs|must|want|goal|demo|meeting|call|exam)\b")


def fact_summary(texts: list[str], max_sentences: int = 4) -> str:
    """Keep the sentences that look like facts (days, times, numbers, 'remind me'), skip near-duplicates."""
    sentences = [s.strip() for t in texts for s in re.split(r"(?<=[.!?])\s+", t) if len(s.split()) >= 4]
    ranked = sorted(range(len(sentences)), key=lambda i: (-len(FACT_CUES.findall(sentences[i].lower())), -i))
    chosen: list[int] = []
    for i in ranked:
        w = set(sentences[i].lower().split())
        if all(len(w & set(sentences[j].lower().split())) / len(w | set(sentences[j].lower().split())) < 0.6
               for j in chosen):
            chosen.append(i)
        if len(chosen) == max_sentences:
            break
    return " ".join(sentences[i] for i in sorted(chosen))


@dataclass
class MemoryPolicy:
    """What is kept word for word, what is summarised, and what may slide out."""
    window: int = 131_072            # Llama 3.3 on Groq
    reserve_for_reply: int = 1_024
    notes_budget: int = 1_200        # tokens of retrieved notes per question
    keep_recent_turns: int = 6       # sliding window
    summarise_older: bool = True     # False = older turns simply slide out


# ---------------------------------------------------------------- the twin (Brick 9: RAG)
class DigitalTwin:
    def __init__(self, client: GroqClient | None, name: str, profile: str, routine: list[int],
                 notes: str = "", policy: MemoryPolicy | None = None, temperature: float = 0.3,
                 k: int = 3, min_score: float = 0.12):
        self.client = client
        self.system_instruction = build_system_instruction(name, profile, routine)
        self.policy = policy or MemoryPolicy()
        self.index = NotesIndex(split_notes(notes)) if notes.strip() else None
        self.temperature, self.k, self.min_score = temperature, k, min_score
        self.turns: list[dict] = []
        self.summary = ""

    # Brick 9: retrieve, within the notes budget
    def retrieve(self, question: str) -> list[tuple[float, dict]]:
        if not self.index:
            return []
        kept, used = [], 0
        for score, chunk in self.index.search(question, self.k):
            cost = count_tokens(chunk["text"])
            if score >= self.min_score and used + cost <= self.policy.notes_budget:
                kept.append((score, chunk))
                used += cost
        return kept

    # Brick 7: apply the memory policy
    def _system(self) -> str:
        if self.summary:
            return self.system_instruction + f"\n\nEARLIER IN THIS CONVERSATION (summary): {self.summary}"
        return self.system_instruction

    def build_messages(self, question: str) -> tuple[list[dict], list[tuple[float, dict]]]:
        hits = self.retrieve(question)
        content = question
        if hits:
            context = "\n\n".join(f"[{c['section']}] {c['text']}" for _, c in hits)
            content = f"CONTEXT (from my notes):\n{context}\n\nQUESTION: {question}"
        recent = self.turns[-self.policy.keep_recent_turns * 2:]
        messages = [{"role": "system", "content": self._system()}, *recent, {"role": "user", "content": content}]
        budget = self.policy.window - self.policy.reserve_for_reply
        while sum(count_tokens(m["content"]) + 4 for m in messages) > budget and len(messages) > 2:
            messages.pop(1)                                   # drop the oldest recent turn if still too big
        return messages, hits

    def _remember(self, question: str, reply: str) -> None:
        self.turns += [{"role": "user", "content": question}, {"role": "assistant", "content": reply}]
        older = self.turns[:-self.policy.keep_recent_turns * 2]
        if older and self.policy.summarise_older:
            self.summary = fact_summary([t["content"] for t in older if t["role"] == "user"])

    def ask(self, question: str) -> str:
        if self.client is None:
            raise RuntimeError("No API client. Set GROQ_API_KEY, or use --offline.")
        messages, _ = self.build_messages(question)
        reply = self.client.chat(messages, temperature=self.temperature)
        self._remember(question, reply)
        return reply

    def start_over(self) -> None:
        """Clear memory; the system instruction and the notes stay."""
        self.turns, self.summary = [], ""

    def memory_report(self) -> str:
        msgs = [{"role": "system", "content": self._system()}] + self.turns[-self.policy.keep_recent_turns * 2:]
        used = sum(count_tokens(m["content"]) + 4 for m in msgs)
        return (f"{len(self.turns) // 2} turns so far, last {self.policy.keep_recent_turns} kept word for word, "
                f"summary: {self.summary or '(none yet)'}\nPrompt before notes: ~{used:,} tokens of "
                f"{self.policy.window - self.policy.reserve_for_reply:,} usable.")


def load_twin(client: GroqClient | None, **kwargs) -> DigitalTwin:
    with open(HERE / "profile.json", encoding="utf-8") as f:
        data = json.load(f)
    notes_path = HERE / "notes.md"
    notes = notes_path.read_text(encoding="utf-8") if notes_path.exists() else ""
    return DigitalTwin(client, data["name"], data["profile"], data["routine"], notes=notes, **kwargs)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ask", help="ask one question and exit")
    parser.add_argument("--offline", action="store_true", help="no API call: show retrieved notes and the prompt")
    parser.add_argument("--show-prompt", action="store_true", help="print the system instruction and exit")
    parser.add_argument("--temperature", type=float, default=0.3)
    args = parser.parse_args()

    key = os.environ.get("GROQ_API_KEY")
    twin = load_twin(GroqClient(key) if key and not args.offline else None, temperature=args.temperature)

    if args.show_prompt:
        print(twin.system_instruction)
        return 0
    if args.offline:
        question = args.ask or "What is HatuaCare?"
        messages, hits = twin.build_messages(question)
        print("Retrieved notes:")
        for score, c in hits:
            print(f"  {score:.2f}  [{c['section']}] {c['text'][:90]}...")
        if not hits:
            print("  (none above the threshold: the twin would say it doesn't know)")
        print("\nUser message that would be sent:\n" + messages[-1]["content"])
        return 0
    if not key:
        print("Set GROQ_API_KEY first (free at https://console.groq.com), or use --offline / --show-prompt.")
        return 1
    if args.ask:
        print(twin.ask(args.ask))
        return 0

    print("Naomi's digital twin. /reset starts over, /memory shows the memory, /quit leaves.\n")
    while True:
        try:
            msg = input("you > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not msg:
            continue
        if msg == "/quit":
            return 0
        if msg == "/reset":
            twin.start_over()
            print("twin > Fresh conversation started.\n")
            continue
        if msg == "/memory":
            print(twin.memory_report() + "\n")
            continue
        try:
            print(f"twin > {twin.ask(msg)}\n")
        except requests.RequestException as err:
            print(f"API error: {err}\n")


if __name__ == "__main__":
    sys.exit(main())
