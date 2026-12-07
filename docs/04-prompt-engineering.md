# Brick 4: prompt engineering

[Notebook](../notebooks/04_prompting_techniques.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/04_prompting_techniques.ipynb)

**Big idea:** move from chat to system instructions. A chat prompt lasts one message. A system instruction sets rules for every message after it, and that is what turns a general model into my twin.

## Techniques

| Technique | What it is | When I'd use it |
|---|---|---|
| Zero-shot | Just the question | Simple, clear tasks |
| Few-shot | 2 or 3 worked examples first, the model copies the pattern | Fixed formats, classification, replying in my voice |
| Chain-of-thought | Ask for step-by-step reasoning before the answer | Planning my evening, maths, trade-offs |
| System instruction | Standing rules: role, knowledge, constraints, tone | The twin's personality and limits |

## What I built

- **Exercise 1.1:** five prompts for my twin, one or more per technique: predict my next activity, pull my likes and dislikes out as JSON, reply in my voice, plan a 3-hour evening, and a twin persona.
- **Prompt builders (extra):** `zero_shot`, `few_shot`, `chain_of_thought` and `system_instruction` return the messages list the API expects, so notebook 5 can use them directly. The few-shot demo sorts messages into WORK, SOCIAL or ADMIN.
- **Prompt checklist (extra):** checks a prompt for a task, context, constraints and an output format. "Tell me about my day" scores 0/4. The twin's system instruction scores 4/4.

The original notebook stops after Exercise 1.1, so the builders, the system instruction section and the checklist are my additions.

## The twin's system instruction template

```
ROLE:         You are the digital twin of Naomi.
KNOWLEDGE:    her profile + her routine as probabilities (brick 1)
CONSTRAINTS:  only use that knowledge; if it isn't covered, say "I don't know yet"; never invent
TONE:         warm, direct, short
```

## What this brick gives the twin

The system instruction. In brick 5 it's the first message in every API call, so it guides how the twin responds to every future prompt.
