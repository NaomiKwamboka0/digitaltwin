"""
Brick 10: tools. Functions the twin can call instead of guessing.

Every tool takes plain arguments, returns a dict, and never raises: errors come back as
{"error": "..."} so the agent can report them. Tools are deliberately narrow: the
calculator does arithmetic and nothing else, because a tool is a door into the system.
"""
from __future__ import annotations

import ast
import json
import operator
import re
from collections import Counter
from datetime import date, datetime, timedelta
from typing import Any, Callable

ACTIVITY = {0: "Sleep", 1: "Work", 2: "Exercise", 3: "Social", 4: "Leisure"}
NAME_TO_CODE = {v.lower(): k for k, v in ACTIVITY.items()}


# ---------------------------------------------------------------- safe calculator
_BIN_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
            ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
            ast.Pow: operator.pow}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def safe_calculate(expression: str) -> dict[str, Any]:
    """
    Arithmetic only: numbers, + - * / // % ** and brackets. Anything else is refused.
    Replaces eval(), which would run any Python code it was handed.
    """
    if not isinstance(expression, str) or not expression.strip():
        return {"error": "empty expression"}
    if len(expression) > 200:
        return {"error": "expression too long"}
    expr = (expression.replace("×", "*").replace("÷", "/").replace("^", "**")
            .replace(",", ""))
    expr = re.sub(r"(?<=[\d)])\s*[xX]\s*(?=[\d(])", "*", expr)

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and (abs(right) > 100 or abs(left) > 1e6):
                raise ValueError("exponent too large")
            return _BIN_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
            return _UNARY_OPS[type(node.op)](ev(node.operand))
        raise ValueError(f"not allowed: {type(node).__name__}")

    try:
        result = ev(ast.parse(expr.strip(), mode="eval"))
    except ZeroDivisionError:
        return {"error": "division by zero", "expression": expression}
    except (ValueError, SyntaxError, TypeError) as err:
        return {"error": f"I only do arithmetic ({err})", "expression": expression}
    if isinstance(result, float):
        result = round(result, 10)
        if result.is_integer():
            result = int(result)
    return {"result": result, "expression": expression.strip()}


_PERCENT_OF = re.compile(r"(\d+(?:\.\d+)?)\s*%\s*of\s*(\d+(?:\.\d+)?)", re.I)
_EXPR = re.compile(r"[-(]*\d[\d.,]*\)*(?:\s*[-+*/x×÷^%]\s*[(]*\s*\d[\d.,]*\)*)+", re.I)


# Things that look like arithmetic but aren't: dates, clock times, phone numbers.
_NOT_MATHS = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}:\d{2}\b|\+?\d{2,4}[-\s]\d{3}[-\s]\d{3,4}\b")


def mask_non_maths(text: str) -> str:
    return _NOT_MATHS.sub(" ", text)


def extract_expression(text: str) -> str | None:
    """Find the arithmetic inside a sentence: '25 * 4', '15% of 47.50', '(3 + 4) x 2'."""
    text = mask_non_maths(text)
    m = _PERCENT_OF.search(text)
    if m:
        return f"{m.group(1)} / 100 * {m.group(2)}"
    m = _EXPR.search(text)
    return m.group(0).strip() if m else None


# ---------------------------------------------------------------- time
def get_time(now: datetime | None = None) -> dict[str, Any]:
    now = now or datetime.now()
    return {"time": now.strftime("%H:%M"), "date": now.strftime("%Y-%m-%d"), "day": now.strftime("%A")}


# ---------------------------------------------------------------- routine (brick 1 as a tool)
def predict_next_activity(routine: list[int], current: str) -> dict[str, Any]:
    code = NAME_TO_CODE.get(current.strip().lower())
    if code is None:
        return {"error": f"unknown activity {current!r}; use one of {list(ACTIVITY.values())}"}
    nxt = Counter(b for a, b in zip(routine, routine[1:]) if a == code)
    if not nxt:
        return {"error": f"no data on what follows {ACTIVITY[code]} in the routine"}
    total = sum(nxt.values())
    ranked = [(ACTIVITY[k], round(v / total, 2)) for k, v in nxt.most_common()]
    return {"after": ACTIVITY[code], "most_likely": ranked[0][0], "distribution": ranked,
            "based_on_days": len(routine)}


# ---------------------------------------------------------------- habits and tasks
class HabitTracker:
    """Log habits by date and report streaks. Kept in memory; save()/load() to persist as JSON."""

    def __init__(self, today: date | None = None):
        self.log: dict[str, set[str]] = {}
        self._today = today

    def today(self) -> date:
        return self._today or date.today()

    def record(self, habit: str, when: str | None = None) -> dict[str, Any]:
        habit = habit.strip().lower()
        if not habit:
            return {"error": "which habit?"}
        try:
            day = date.fromisoformat(when) if when else self.today()
        except ValueError:
            return {"error": f"dates look like 2026-12-07, got {when!r}"}
        self.log.setdefault(habit, set()).add(day.isoformat())
        return {"recorded": habit, "date": day.isoformat(), **self.stats(habit)}

    def stats(self, habit: str) -> dict[str, Any]:
        habit = habit.strip().lower()
        days = {date.fromisoformat(d) for d in self.log.get(habit, set())}
        if not days:
            return {"habit": habit, "total": 0, "streak": 0, "last_7_days": 0, "last": None}
        streak, d = 0, self.today()
        if d not in days:                      # a streak can still be alive if yesterday counts
            d -= timedelta(days=1)
        while d in days:
            streak += 1
            d -= timedelta(days=1)
        week = sum(1 for x in days if 0 <= (self.today() - x).days < 7)
        return {"habit": habit, "total": len(days), "streak": streak, "last_7_days": week,
                "last": max(days).isoformat()}

    def save(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump({h: sorted(d) for h, d in self.log.items()}, f, indent=2)

    def load(self, path: str) -> None:
        with open(path, encoding="utf-8") as f:
            self.log = {h: set(d) for h, d in json.load(f).items()}


class TaskList:
    def __init__(self):
        self.tasks: list[dict[str, Any]] = []

    def add(self, text: str, due: str | None = None) -> dict[str, Any]:
        text = text.strip()
        if not text:
            return {"error": "empty task"}
        task = {"id": len(self.tasks) + 1, "task": text, "due": due, "done": False}
        self.tasks.append(task)
        return {"added": task, "open": self.open_count()}

    def done(self, task_id: int) -> dict[str, Any]:
        for t in self.tasks:
            if t["id"] == task_id:
                t["done"] = True
                return {"completed": t["task"], "open": self.open_count()}
        return {"error": f"no task #{task_id}"}

    def list(self) -> dict[str, Any]:
        return {"open": [t for t in self.tasks if not t["done"]], "done": sum(t["done"] for t in self.tasks)}

    def open_count(self) -> int:
        return sum(not t["done"] for t in self.tasks)


# ---------------------------------------------------------------- registry
class ToolRegistry:
    """Tools the twin may use, with the JSON schema an LLM needs to call them."""

    def __init__(self):
        self.tools: dict[str, dict[str, Any]] = {}

    def register(self, name: str, func: Callable[..., dict], description: str,
                 parameters: dict[str, str] | None = None) -> None:
        if not re.fullmatch(r"[a-z_][a-z0-9_]{0,40}", name):
            raise ValueError(f"bad tool name {name!r}")
        self.tools[name] = {"function": func, "description": description, "parameters": parameters or {}}

    def call(self, name: str, **kwargs) -> dict[str, Any]:
        if name not in self.tools:
            return {"error": f"unknown tool {name!r}"}
        allowed = set(self.tools[name]["parameters"])
        extra = set(kwargs) - allowed
        if extra:
            return {"error": f"unexpected arguments {sorted(extra)} for {name}"}
        try:
            return self.tools[name]["function"](**kwargs)
        except Exception as err:                       # a tool must never crash the twin
            return {"error": f"{name} failed: {type(err).__name__}: {err}"}

    def list_tools(self) -> str:
        return "\n".join(f"- {n}: {t['description']}" for n, t in self.tools.items())

    def schemas(self) -> list[dict[str, Any]]:
        """OpenAI/Groq function-calling format."""
        return [{"type": "function", "function": {
            "name": n, "description": t["description"],
            "parameters": {"type": "object",
                           "properties": {p: {"type": "string", "description": d} for p, d in t["parameters"].items()},
                           "required": list(t["parameters"])}}}
            for n, t in self.tools.items()]


# ---------------------------------------------------------------- routing (the "Thought" step, offline)
INTENTS = [
    ("calculator", re.compile(r"\d\s*[-+*/x×÷^]\s*\(?\s*\d|\d+(\.\d+)?\s*%\s*of|\b(calculate|compute|how much is)\b", re.I)),
    ("predict_next_activity", re.compile(r"\b(after|next after)\s+(work|sleep|exercise|social|leisure)\b|\bnext activity\b", re.I)),
    ("habit_stats", re.compile(r"\b(streak|how (many|often) .*(run|ran|gym|habit)|did i (run|go))\b", re.I)),
    ("record_habit", re.compile(r"\b(i (just )?(ran|went running|did my run|exercised|went to the gym)|log (a |my )?(run|habit))\b", re.I)),
    ("add_task", re.compile(r"\b(remind me to|add (a )?task|to-?do:?)\b", re.I)),
    ("list_tasks", re.compile(r"\b(my tasks|to-?do list|what('s| is) on my list|open tasks)\b", re.I)),
    ("get_time", re.compile(r"\b(what time|what('s| is) the (time|date)|what day is (it|today)|today's date)\b", re.I)),
]


def route(query: str) -> list[str]:
    """Every tool whose pattern matches, in the order the request mentions them."""
    hits = []
    masked = mask_non_maths(query)
    for name, pattern in INTENTS:
        m = pattern.search(masked if name == "calculator" else query)
        if m:
            hits.append((m.start(), name))
    return [name for _, name in sorted(hits)]
