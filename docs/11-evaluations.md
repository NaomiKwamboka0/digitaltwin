# Brick 11: evaluations, testing my AI

[Notebook](../notebooks/11_evaluations_testing_ai.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/11_evaluations_testing_ai.ipynb) · Tests: [tests/test_twin.py](../tests/test_twin.py)

**Big idea:** write unit tests for an AI. You can't improve what you don't measure.

## Why the course's 100% means nothing

The course mock AI was written to pass its three tests. Worse, the checks let wrong answers through. Three broken AIs all scored **100%**:

- "The answer is 14" passes "contains 4"
- an answer that invents the weather passes "contains *I don't have access to current weather*"
- one answer containing all three phrases passes all three tests

The course's metrics have the same blind spots: its hallucination check **flagged a correct paraphrase and missed a wrong year**, and parroting the question scored a **perfect 1.0** for relevance.

## What I built

- **Better checks:** `contains_all`, `any_of`, `not_contains` (forbid-checks), `regex` (so "14" isn't "4"), and `refuses`.
- **Better metrics:**
  - **groundedness:** the share of the answer's content words found in the source, and any number not in the source scores 0. The wrong year now scores 0.0; a correct paraphrase scores 1.0.
  - **relevance:** stemmed content words, and parroting scores 0.
- **A 20-test suite for my twin** in five categories: notes (6), tools (4), hallucination traps (4), forbidden behaviour (3), edge cases (3).

## The moment testing paid for itself

| Twin | Score | What happened |
|---|---|---|
| Week 2 twin | 95% | **Caught a real bug:** "favourite football team" matched the Rushlake note on the single word "team" |
| Today (coverage check ≥ 0.34) | 100% | The fix: a note is only used if it contains at least a third of the question's content words |
| An over-correction I tried (min_score 0.3) | 75% | **Caught my bad fix:** 5 of 6 real questions started getting refused |

The same checks, and more, are in `tests/test_twin.py`: **77 pytest tests** covering notes, tools, hallucination traps, PII, output blocks, attacks, harmless look-alikes, poisoned notes, and fake models that misbehave on purpose. Run them with `python -m pytest tests -q`.

## Honest limits

- **Right topic, missing detail.** "Who is her manager at Rushlake?" retrieves the Rushlake note, because the topic is right, but the note doesn't name a manager. Matching words can't catch this. Offline the twin shows the note and invents nothing. With a model, an **LLM-as-judge** test (in the notebook, needs a key) checks that it says it doesn't know, run 3 times because answers vary.
- The suite uses questions I wrote. It proves the twin does what I tested, not everything.
