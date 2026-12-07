"""
Naomi's digital twin, built from the five Week 1 bricks.

    Brick 1  probability      routine -> P(activity) and P(next | current)
    Brick 2  anatomy          profile text the model tokenizes and embeds
    Brick 3  attention        the model attends over the whole conversation
    Brick 4  prompting        system instruction: role, knowledge, constraints, tone
    Brick 5  API              Groq chat completions (OpenAI-compatible)

Usage:
    export GROQ_API_KEY=...            # free key from https://console.groq.com
    python twin/digital_twin.py        # chat in the terminal
    python twin/digital_twin.py --show-prompt   # print the system instruction, no API call

In the chat, type /reset to start over (clears memory) and /quit to leave.
Edit twin/profile.json to change the profile or routine.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

import requests

BASE_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "llama-3.3-70b-versatile"
ACTIVITY = {0: "Sleep", 1: "Work", 2: "Exercise", 3: "Social", 4: "Leisure"}
PROFILE_FILE = Path(__file__).with_name("profile.json")


class GroqClient:
    """Brick 5: the five universal API components in one small class."""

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


def routine_summary(routine: list[int]) -> str:
    """Brick 1: turn the routine into probabilities the model can read."""
    counts = Counter(routine)
    share = ", ".join(
        f"{ACTIVITY[a]} {c / len(routine):.0%}" for a, c in counts.most_common()
    )
    transitions: dict[int, Counter] = {}
    for cur, nxt in zip(routine, routine[1:]):
        transitions.setdefault(cur, Counter())[nxt] += 1
    likely = ", ".join(
        f"after {ACTIVITY[c]} usually {ACTIVITY[n.most_common(1)[0][0]]}" for c, n in transitions.items()
    )
    return f"Activity share over {len(routine)} days: {share}. Transitions: {likely}."


def build_system_instruction(name: str, profile: str, routine: list[int]) -> str:
    """Brick 4: the standing rules for every reply."""
    return (
        f"ROLE: You are the digital twin of {name}. Act as her assistant who knows her well.\n"
        f"KNOWLEDGE:\n- Profile: {profile.strip()}\n- Routine data: {routine_summary(routine)}\n"
        "CONSTRAINTS: Base every recommendation on the profile and routine data. If the data doesn't "
        "cover something, say you don't know yet and ask one question. Never invent events, people or numbers.\n"
        "TONE: Warm, direct, short. Plain sentences, no long lists unless asked."
    )


class DigitalTwin:
    def __init__(self, client: GroqClient | None, name: str, profile: str, routine: list[int], temperature: float = 0.3):
        self.client = client
        self.system_instruction = build_system_instruction(name, profile, routine)
        self.temperature = temperature
        self.history: list[dict] = []  # Brick 3 works over everything in here

    def ask(self, message: str) -> str:
        if self.client is None:
            raise RuntimeError("No API client. Set GROQ_API_KEY.")
        messages = [{"role": "system", "content": self.system_instruction}, *self.history,
                    {"role": "user", "content": message}]
        reply = self.client.chat(messages, temperature=self.temperature)
        self.history += [{"role": "user", "content": message}, {"role": "assistant", "content": reply}]
        return reply

    def start_over(self) -> None:
        """Clear memory; the system instruction stays."""
        self.history = []


def load_profile(path: Path = PROFILE_FILE) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--show-prompt", action="store_true", help="print the system instruction and exit")
    parser.add_argument("--temperature", type=float, default=0.3)
    args = parser.parse_args()

    data = load_profile()
    key = os.environ.get("GROQ_API_KEY")
    twin = DigitalTwin(GroqClient(key) if key else None, data["name"], data["profile"], data["routine"],
                       temperature=args.temperature)

    if args.show_prompt:
        print(twin.system_instruction)
        return 0
    if not key:
        print("Set GROQ_API_KEY first (free at https://console.groq.com), or run with --show-prompt.")
        return 1

    print(f"{data['name']}'s digital twin. /reset to start over, /quit to leave.\n")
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
        try:
            print(f"twin > {twin.ask(msg)}\n")
        except requests.HTTPError as err:
            print(f"API error: {err}\n")


if __name__ == "__main__":
    sys.exit(main())
