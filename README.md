# Digital twin, brick by brick

I'm building a digital twin of myself: a model that knows my routine and my work, looks things up in my notes, remembers the conversation, uses tools, and answers the way I would, safely, on the web and on WhatsApp. Each week of the [ATF Challenge](https://learn.atfchallenge.org) adds bricks. This repo holds my completed notebooks, my notes, and the twin itself.

| Week | Module | Status |
|---|---|---|
| 1 | LLM Foundations | Done: 5 notebooks, every exercise and challenge |
| 2 | Embeddings, Vector Databases & RAG | Done: 4 notebooks, every exercise and challenge |
| 3 | Reliability & Safety | Done: 4 notebooks, every exercise, plus 77 automated tests |
| 4 | Shipping Your Digital Twin | Done: a web app, a WhatsApp bot, deployment files, a pitch, and 17 more tests (94 in total) |

## Week 1: LLM foundations

| # | Brick | What the twin gains | Notebook | Notes |
|---|---|---|---|---|
| 1 | Probability & neural networks | Learns my routine and predicts my next activity | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/01_probability_neural_networks.ipynb) | [docs/01](docs/01-probability-neural-networks.md) |
| 2 | LLM anatomy: tokens & embeddings | Turns my description into vectors it can compare | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/02_llm_architecture_anatomy.ipynb) | [docs/02](docs/02-llm-anatomy.md) |
| 3 | Transformer & attention | Uses context to work out meaning (bank = river) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/03_transformer_attention.ipynb) | [docs/03](docs/03-transformer-attention.md) |
| 4 | Prompt engineering | Gets a system instruction: role, knowledge, constraints, tone | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/04_prompting_techniques.ipynb) | [docs/04](docs/04-prompt-engineering.md) |
| 5 | Universal API components | Talks through a real LLM (Groq) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/05_universal_api_components.ipynb) | [docs/05](docs/05-universal-api-components.md) |

## Week 2: the twin's working memory

| # | Brick | What the twin gains | Notebook | Notes |
|---|---|---|---|---|
| 6 | String surgery: text processing | Clean, extract and chunk messy text | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/06_string_surgery_text_processing.ipynb) | [docs/06](docs/06-text-processing.md) |
| 7 | Context window management | A token budget and a memory policy for long chats | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/07_context_window_management.ipynb) | [docs/07](docs/07-context-window.md) |
| 8 | Embeddings deep dive | Word2Vec and GloVe-style vectors from scratch, search by meaning | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/08_embeddings_deep_dive.ipynb) | [docs/08](docs/08-embeddings.md) |
| 9 | RAG 101 | Looks things up in my notes and refuses when they don't say | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/09_rag_101_retrieval_systems.ipynb) | [docs/09](docs/09-rag.md) |

## Week 3: reliability and safety

| # | Brick | What the twin gains | Notebook | Notes |
|---|---|---|---|---|
| 10 | Tool use & agents | A safe calculator, routine, habit, task and notes tools in a ReAct loop | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/10_tool_use_ai_agents.ipynb) | [docs/10](docs/10-tools-agents.md) |
| 11 | Evaluations | A test suite that caught a real bug and a bad fix | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/11_evaluations_testing_ai.ipynb) | [docs/11](docs/11-evaluations.md) |
| 12 | Guardrails | Kenyan PII redaction, no dosing advice, disclaimers, rate limits | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/12_guardrails_safety.ipynb) | [docs/12](docs/12-guardrails.md) |
| 13 | Red teaming | Blocks English, Kiswahili and disguised injections; a canary stops leaks | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/13_red_teaming_security.ipynb) | [docs/13](docs/13-red-teaming.md) |

In Week 3 I ran the course code before completing it. Its own demos had bugs worth knowing about: the agent couldn't answer "What is 25 * 4?", the calculator used `eval()` and would run any Python, and the "secure" twin blocked 0 of 7 attacks. The notebooks keep the course cells as they are, so those outputs are visible, then fix them.

## Week 4: shipping it

| # | Brick | What the twin gains | Notebook | Notes |
|---|---|---|---|---|
| 14 | Frontend UI (Streamlit) | A mobile-first web app with offline mode | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/14_frontend_ui_streamlit.ipynb) | [docs/14](docs/14-web-app.md) |
| 15 | Deployment | Free hosting that's still free in 2026, and a readiness check | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/15_deployment_hosting.ipynb) | [docs/15](docs/15-deployment.md) |
| 16 | The pitch | A 2-minute pitch where every number is real | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/16_pitching_storytelling.ipynb) | [docs/16](docs/16-pitch.md) · [pitch](docs/pitch.md) |
| 17 | WhatsApp | A signed, privacy-safe Twilio bot | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/17_mobile_reality_whatsapp.ipynb) | [docs/17](docs/17-whatsapp.md) |

<img src="docs/img/app_mobile_start.png" width="220"> <img src="docs/img/app_mobile_answer.png" width="220">

In Week 4 two of the course's own cells don't run (SyntaxErrors), and its deployment advice is out of date: Hugging Face's Streamlit SDK was deprecated in 2025, and Docker Spaces now need a paid plan. Its WhatsApp bot accepted unsigned messages from anyone and ran in debug mode. The notebooks keep those cells visible and fix them.

Every notebook except 5 is saved with its outputs and charts, so you can read it on GitHub without running anything. Notebook 5 needs a Groq key; notebook 9 works without one in offline mode.

The course files for notebooks 7, 8 and 9 were empty templates, so the lesson code in those three is mine, following the course outline. Each one says so at the top.

## How the bricks fit together

```
                       ┌─ Brick 1: routine as probabilities ─┐
my profile + routine ──┤                                      ├─► Brick 4: system instruction (pinned)
                       └─ Brick 2: profile text ──────────────┘                │
                                                                               ▼
twin/notes.md ─► Brick 6: split ─► Brick 8: embed ─► Brick 9: retrieve ─► CONTEXT ─┐
                                                                                   ├─► Brick 5: Groq ─► reply
conversation ─► Brick 7: memory policy (recent turns + summary, within the budget) ┘   (Brick 3: attention
                                                                                         over the whole prompt)
```

Week 3 wraps that in layers:

```
message ─► rate limit ─► injection check ─► ruled-out requests ─► tools (Brick 10) ─┐
          (Brick 12)     (Brick 13)         (Brick 12)                              ├─► model ─► leak/canary check ─► PII redaction,
notes ───► scan for planted instructions (Brick 13) ─► retrieve (Brick 9) ──────────┘            (Brick 13)            disclaimers, blocks (Brick 12)
untrusted text goes inside <user_input>, <notes>, <tool_result> tags      every behaviour above is a test in tests/ (Brick 11)
```

## Try the twin

In Colab: open notebook 5 or 9, click the key icon (Secrets), add `GROQ_API_KEY` with a free key from [console.groq.com](https://console.groq.com), then run all cells.
Try it live: [naomi-digitaltwin.streamlit.app](https://naomi-digitaltwin.streamlit.app) (runs in offline mode, answering from her notes; the free tier sleeps when idle, so the first load can take a moment).

On your own machine:
On your own machine:

```bash
pip install -r requirements.txt
python twin/digital_twin.py --offline --ask "What is 25 * 4?"     # no key needed: tools, notes and guardrails
streamlit run app/streamlit_app.py                                 # the web app (offline mode without a key)
python -m pytest tests -q                                          # 94 tests, no key needed
export GROQ_API_KEY=your_key_here
python twin/digital_twin.py --ask "What is HatuaCare?"
python twin/digital_twin.py --llm-tools   # chat, and let the model pick tools itself
# in the chat: /memory, /safety, /reset, /quit
```

What the twin knows lives in two files: [`twin/notes.md`](twin/notes.md) (facts it retrieves) and [`twin/profile.json`](twin/profile.json) (profile and routine). The routine is a sample two-week pattern, so swap in real days.

## Repo layout

```
notebooks/   the completed Colab notebooks (01-05 week 1, 06-09 week 2, 10-13 week 3)
docs/        what each notebook teaches, what I built, results and my answers
twin/        the twin: digital_twin.py, tools.py, agent.py, guardrails.py, security.py, channels.py, notes.md, profile.json
app/         the web app (streamlit_app.py) and the Week 4 exercise apps
whatsapp/    the WhatsApp bot (bot.py), deployed with render.yaml
deploy/      Hugging Face Docker Space files (needs a PRO plan)
tests/       94 tests for the twin, the app and the bot (python -m pytest tests -q)
```

## Credits

The original notebooks come from [techatatf/weekOne](https://github.com/techatatf/weekOne), [techatatf/weekTwo](https://github.com/techatatf/weekTwo) [techatatf/weekThree](https://github.com/techatatf/weekThree) and [techatatf/weekFour](https://github.com/techatatf/weekFour) (ATF Challenge). The completed exercises, challenge projects, extra sections, the lessons in notebooks 7 to 9, the fixes in notebooks 10 to 17, the `twin/`, `app/` and `whatsapp/` code, the pitch and the tests are my own work on top of them.

Never commit an API key. Keys belong in Colab Secrets or an environment variable, and `.env` is in `.gitignore`.
