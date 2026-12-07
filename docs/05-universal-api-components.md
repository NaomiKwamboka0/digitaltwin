# Brick 5: universal API components

[Notebook](../notebooks/05_universal_api_components.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/05_universal_api_components.ipynb) · [Standalone twin](../twin/digital_twin.py)

**Big idea:** use a fast, free inference engine (Groq) and put every brick together into one working twin.

## The 5 parts of any LLM API call

| # | Part | In this code |
|---|---|---|
| 1 | Base URL | `https://api.groq.com/openai/v1/chat/completions` |
| 2 | Auth key | `GROQ_API_KEY` from Colab Secrets or an environment variable |
| 3 | Auth header | `Authorization: Bearer <key>` |
| 4 | Model string | `llama-3.3-70b-versatile` |
| 5 | Messages list | `[{"role": "system" / "user" / "assistant", "content": ...}]` |

Switching to another OpenAI-compatible provider is mostly a change to parts 1 and 4.

## What I built

- **Key handling:** the first cell reads the key from Colab Secrets, or from an environment variable when run locally. The key never appears in a cell or in this repo.
- **`DigitalTwin` class:** builds the system instruction from my profile (brick 2) and my routine probabilities (brick 1) in the role / knowledge / constraints / tone format (brick 4), then calls Groq through `GroqClient`.
- **Memory:** the model has no memory between calls. The twin keeps a `history` list and re-sends it with each prompt, so a follow-up like "top 3 priorities only" knows what came before.
- **Start over:** `start_over()` clears the history and a fresh conversation begins. The system instruction stays, so it's still my twin.
- **Temperature check:** the same question at 0, 0.7 and 1.2 shows how sampling changes the answers.
- **[twin/digital_twin.py](../twin/digital_twin.py):** the same twin as a terminal chat, with `/reset` and `/quit`.

I tested the class against a fake API that reports how many messages it received. The count goes 2 → 4 → 6 as the conversation grows and drops back to 2 after `start_over()`, which confirms the memory works. Real replies need a key.

## Run it

**Colab:** key icon → add `GROQ_API_KEY` (free at [console.groq.com](https://console.groq.com)) → Runtime → Run all.

**Locally:**

```bash
export GROQ_API_KEY=your_key_here
python twin/digital_twin.py
```

## Quiz points in my own words

- **System instructions** guide how the twin responds to future prompts.
- The twin **remembers** because earlier conversation history is included in the next prompt.
- **Start over** begins a fresh conversation.
