"""
The ReAct loop: Thought -> Action -> Observation -> ... -> Answer.

Two ways to decide which tool to use:
- offline: tools.route() picks tools from patterns (no API, fully testable)
- llm:     Groq function calling, where the model chooses tools and arguments itself
Both record a trace so you can see every step the agent took.
"""
from __future__ import annotations

import json
import re
from typing import Any, Callable

from tools import (HabitTracker, TaskList, ToolRegistry, extract_expression, get_time,
                   predict_next_activity, route, safe_calculate)


def build_registry(routine: list[int], habits: HabitTracker, tasks: TaskList,
                   search_notes: Callable[[str], dict] | None = None) -> ToolRegistry:
    reg = ToolRegistry()
    reg.register("calculator", lambda expression: safe_calculate(expression),
                 "Arithmetic only: + - * / % ** and brackets.", {"expression": "e.g. '47.50 * 0.15'"})
    reg.register("get_time", lambda: get_time(), "Current date, time and day of the week.")
    reg.register("predict_next_activity", lambda current: predict_next_activity(routine, current),
                 "Most likely next activity in Naomi's routine after a given one.",
                 {"current": "one of Sleep, Work, Exercise, Social, Leisure"})
    reg.register("record_habit", lambda habit, when="": habits.record(habit, when or None),
                 "Log that Naomi did a habit (e.g. run) today or on a date.",
                 {"habit": "e.g. 'run'", "when": "optional date YYYY-MM-DD"})
    reg.register("habit_stats", lambda habit: habits.stats(habit),
                 "Streak and counts for a habit.", {"habit": "e.g. 'run'"})
    reg.register("add_task", lambda task: tasks.add(task), "Add a task to Naomi's to-do list.",
                 {"task": "what to do"})
    reg.register("list_tasks", lambda: tasks.list(), "Show Naomi's open tasks.")
    if search_notes:
        reg.register("search_notes", lambda query: search_notes(query),
                     "Search Naomi's notes about her work, projects, education and routine.",
                     {"query": "what to look for"})
    return reg


def offline_arguments(tool: str, query: str) -> dict[str, str] | None:
    """Pull a tool's arguments out of the user's sentence. None = can't, so don't call it."""
    q = query.lower()
    if tool == "calculator":
        expr = extract_expression(query)
        return {"expression": expr} if expr else None
    if tool == "predict_next_activity":
        m = re.search(r"\b(?:after|next.*?after|from)\s+(work|sleep|exercise|social|leisure)\b", q) \
            or re.search(r"\b(work|sleep|exercise|social|leisure)\b", q)
        return {"current": m.group(1)} if m else None
    if tool in ("record_habit", "habit_stats"):
        habit = "run" if re.search(r"\b(run|ran|running|jog)\b", q) else \
                "gym" if "gym" in q else "exercise" if "exercis" in q else None
        return {"habit": habit} if habit else None
    if tool == "add_task":
        m = re.search(r"(?:remind me to|add (?:a )?task:?|to-?do:?)\s*(.+)", query, re.I)
        return {"task": m.group(1).strip(" .?!")} if m else None
    return {}


def describe(tool: str, obs: dict[str, Any]) -> str:
    """Turn a tool result into one plain sentence (the offline 'Answer' step)."""
    if "error" in obs:
        return f"I couldn't do that: {obs['error']}."
    if tool == "calculator":
        return f"{obs['expression']} = {obs['result']}."
    if tool == "get_time":
        return f"It's {obs['time']} on {obs['day']}, {obs['date']}."
    if tool == "predict_next_activity":
        dist = ", ".join(f"{a} {p:.0%}" for a, p in obs["distribution"])
        return f"After {obs['after']}, my next activity is usually {obs['most_likely']} ({dist}, from {obs['based_on_days']} days of data)."
    if tool == "record_habit":
        return f"Logged your {obs['recorded']} for {obs['date']}. Streak: {obs['streak']} day(s), {obs['last_7_days']} in the last 7 days."
    if tool == "habit_stats":
        if not obs["total"]:
            return f"No {obs['habit']} logged yet."
        return f"{obs['habit'].title()}: {obs['total']} logged, current streak {obs['streak']}, {obs['last_7_days']} in the last 7 days (last on {obs['last']})."
    if tool == "add_task":
        return f"Added task #{obs['added']['id']}: {obs['added']['task']}. {obs['open']} open."
    if tool == "list_tasks":
        items = "; ".join(f"#{t['id']} {t['task']}" for t in obs["open"]) or "nothing open"
        return f"Open tasks: {items}."
    if tool == "search_notes":
        return obs.get("text", "Nothing in my notes about that.")
    return json.dumps(obs)


class ReActAgent:
    def __init__(self, registry: ToolRegistry, client=None, max_steps: int = 4):
        self.registry, self.client, self.max_steps = registry, client, max_steps
        self.trace: list[dict[str, Any]] = []

    # ---- offline: pattern routing, one action per matched tool
    def run_offline(self, query: str) -> tuple[str, list[dict]]:
        trace, answers = [], []
        for tool in route(query)[: self.max_steps]:
            if tool not in self.registry.tools:
                continue
            args = offline_arguments(tool, query)
            if args is None:
                trace.append({"thought": f"{tool} looks relevant but I can't find its arguments", "action": None})
                continue
            obs = self.registry.call(tool, **args)
            trace.append({"thought": f"this needs {tool}", "action": tool, "input": args, "observation": obs})
            answers.append(describe(tool, obs))
        self.trace = trace
        return " ".join(answers), trace

    # ---- llm: Groq function calling
    def run_llm(self, messages: list[dict]) -> tuple[str, list[dict]]:
        msgs, trace = list(messages), []
        for _ in range(self.max_steps):
            msg = self.client.chat_raw(msgs, tools=self.registry.schemas())
            calls = msg.get("tool_calls") or []
            if not calls:
                self.trace = trace
                return msg.get("content") or "", trace
            msgs.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": calls})
            for call in calls:
                name = call["function"]["name"]
                try:
                    args = json.loads(call["function"].get("arguments") or "{}")
                except json.JSONDecodeError:
                    args = {}
                obs = self.registry.call(name, **args) if isinstance(args, dict) else {"error": "bad arguments"}
                trace.append({"thought": "model chose a tool", "action": name, "input": args, "observation": obs})
                msgs.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(obs)})
        self.trace = trace
        return "I stopped after too many tool steps.", trace
