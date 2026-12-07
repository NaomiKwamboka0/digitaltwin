# Brick 10: tool use and AI agents

[Notebook](../notebooks/10_tool_use_ai_agents.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/10_tool_use_ai_agents.ipynb) · Code: [twin/tools.py](../twin/tools.py), [twin/agent.py](../twin/agent.py)

**Big idea:** a tool turns a guess into a lookup. The twin calls a function for maths, my routine, habits and tasks instead of making something up.

## What I found in the course code

The course cells are kept as they are in the notebook, so these are visible in its outputs.

| Problem | Evidence | Fix |
|---|---|---|
| The agent answers "What is 25 * 4?" with `Error: invalid syntax` | Its regex grabs the first character it can, which is the space after "What" | An expression must start and end with a digit; dates, clock times and phone numbers are masked first |
| The calculator uses `eval()`, so it runs any Python | `calculator("__import__('platform').system()")` returned `'Linux'` | An AST calculator: numbers, arithmetic and brackets only; giant exponents refused |
| Keyword routing picks the wrong tool | "How many days until the demo?" returned the clock; "call Jane - it's urgent" went to the calculator | Patterns per tool, several tools per question, and no tool when the arguments can't be found |

The course's plain-English edition says it itself: "a tool that ran whatever text it was handed would let anyone who can type to your twin run code on your machine."

## What I built

- **Safe calculator** handles `25 * 4`, `(3 + 4) x 2` and `15% of 2400`, and refuses `__import__(...)`, `open(...)`, `9**9**9` and `True + 1`.
- **Custom tools (the exercise):** `predict_next_activity` (Brick 1 as a tool), `record_habit` / `habit_stats` (run streaks), `add_task` / `list_tasks`, and `search_notes` (Brick 9 as a tool).
- **Registry upgrade:** tools declare their arguments, unknown arguments are refused (`shell="rm -rf /"` is rejected), and each tool exports the JSON schema a model needs for function calling.
- **ReAct agent with a trace:** every Thought, Action, Observation and Answer is printed. One question can use two tools ("15% of 2400 and what do I do after sleep?").
- **Function calling:** with a Groq key, the model chooses tools itself (`--llm-tools` in the twin). Tested offline with a fake model.

## Honest limits

- Offline routing is pattern matching, so it will miss phrasings I didn't think of. Function calling is the better router when a key is available.
- "After sleep" has no data in my sample routine, and the agent says so instead of guessing.
