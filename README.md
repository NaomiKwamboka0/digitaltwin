# Digital twin, brick by brick

I'm building a digital twin of myself: a model that knows my routine and my work, predicts what I'm likely to do next, and answers the way I would. Each week of the [ATF Challenge](https://learn.atfchallenge.org) adds a brick. This repo holds my completed notebooks, my notes, and the twin itself.

**Week 1 (Module 1: LLM Foundations)** is done: five notebooks, every exercise and challenge project completed.

## The five bricks

| # | Brick | What the twin gains | Notebook | Notes |
|---|---|---|---|---|
| 1 | Probability & neural networks | Learns my routine and predicts my next activity | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/01_probability_neural_networks.ipynb) | [docs/01](docs/01-probability-neural-networks.md) |
| 2 | LLM anatomy: tokens & embeddings | Turns my description into vectors it can compare | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/02_llm_architecture_anatomy.ipynb) | [docs/02](docs/02-llm-anatomy.md) |
| 3 | Transformer & attention | Uses context to work out meaning (bank = river) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/03_transformer_attention.ipynb) | [docs/03](docs/03-transformer-attention.md) |
| 4 | Prompt engineering | Gets a system instruction: role, knowledge, constraints, tone | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/04_prompting_techniques.ipynb) | [docs/04](docs/04-prompt-engineering.md) |
| 5 | Universal API components | Talks through a real LLM (Groq), with memory | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/05_universal_api_components.ipynb) | [docs/05](docs/05-universal-api-components.md) |

Notebooks 1 to 4 are saved with their outputs and charts, so you can read them on GitHub without running anything. Notebook 5 calls the Groq API, so it needs a key (see below).

## How the bricks fit together

```
my routine ──► Brick 1: P(activity), P(next | current) ─┐
my profile ──► Brick 2: tokens ─► embeddings ───────────┤
                                                        ├─► Brick 4: system instruction ─► Brick 5: Groq API ─► reply
conversation ► Brick 3: attention over the context ─────┘        (role, knowledge,           (+ history = memory)
                                                                  constraints, tone)
```

## Try the twin

In Colab: open notebook 5, click the key icon (Secrets), add `GROQ_API_KEY` with a free key from [console.groq.com](https://console.groq.com), then run all cells.

On your own machine:

```bash
pip install -r requirements.txt
export GROQ_API_KEY=your_key_here
python twin/digital_twin.py                 # chat; /reset starts over, /quit leaves
python twin/digital_twin.py --show-prompt   # see the system instruction, no key needed
```

The twin reads its profile and routine from [`twin/profile.json`](twin/profile.json). The routine there is a sample two-week pattern, so swap in real days to make the predictions mine.

## Repo layout

```
notebooks/   the five completed Colab notebooks
docs/        what each notebook teaches, what I built, and my answers
twin/        the standalone twin (digital_twin.py + profile.json)
```

## Credits

The original notebooks come from [techatatf/weekOne](https://github.com/techatatf/weekOne) (ATF Challenge, Week 1: LLM Foundations for Digital Twins). The completed exercises, challenge projects, extra sections and the `twin/` script are my own work on top of them.

Never commit an API key. Keys belong in Colab Secrets or an environment variable, and `.env` is in `.gitignore`.
