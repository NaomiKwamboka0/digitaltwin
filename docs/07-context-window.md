# Brick 7: context window management

[Notebook](../notebooks/07_context_window_management.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/07_context_window_management.ipynb)

**Big idea:** why can't you paste a 500-page book into the prompt? Because the context window is one fixed budget shared by the system instruction, the conversation, the retrieved notes and the reply.

> The course file for this lesson is an empty template (placeholder classes with no content), so the lesson code is mine. It follows the course outline and the plain-English edition.

## The numbers

A 500-page book is about 250,000 words, so roughly 325,000 tokens. That's 40% of a 128K window (Llama 3.3 on Groq) and 3% of an 8K one. Even when a book fits, it's slow, it costs more, and models pay less attention to the middle of very long inputs.

## What I built

| Section | What it does | Result |
|---|---|---|
| Exercise 1: `TokenCounter` | Three estimators (characters ÷ 4, words × 1.3, word pieces), real BPE through `tiktoken` when available, and a fits-in-the-window check | The estimates disagree most on numbers, code and Kiswahili, so leave a margin |
| Exercise 2: `ContextBudget` | Breaks a messages list down by role, validates every message, and reports what's left | An 80-message chat overflows a 4K window at message 72 |
| Part 3: compression | Truncate vs sliding window vs summary, plus a summariser that keeps sentences with facts (days, times, numbers, "remind me") and skips near-duplicates | The "HatuaCare demo on Friday at 10am" survives, and repeated small talk doesn't |
| Exercise 3: `MemoryPolicy` + `ConversationMemory` | Pinned instruction, last N turns word for word, a running summary of older turns, logging, error handling, and a pluggable summariser (an LLM can be passed in) | Over 60 turns in a 4K window, sending everything overflows at turn 26. The window and window + summary stay flat at about 620–650 tokens |
| Challenge | The twin with this memory, tested with a fake client | Messages stop growing at 6; the Friday demo stays in the prompt through the summary |

**A bug I fixed on the way:** my first summariser kept the sentences with the most common words. Repeated small talk ("coffee and traffic") beat the one sentence that mattered, and the demo fact was lost. Scoring by fact signals fixed it. The trade-off is that a fixed-size summary always drops something: here the Saturday run was cut.

## Memory policy (quiz answer)

A memory policy says what information is **kept** (pinned facts and recent turns), what is **summarised** (older turns), and what is **allowed to slide out**.

## What this brick gives the twin

`MemoryPolicy`, `count_tokens` and `fact_summary` in [twin/digital_twin.py](../twin/digital_twin.py). Type `/memory` in the chat to see what it's holding.
