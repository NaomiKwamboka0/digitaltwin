# Brick 14: the web app (Streamlit)

[Notebook](../notebooks/14_frontend_ui_streamlit.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/14_frontend_ui_streamlit.ipynb) · Code: [app/streamlit_app.py](../app/streamlit_app.py), [twin/channels.py](../twin/channels.py)

**Big idea:** turn a Python script into a web app with no HTML or CSS.

<img src="img/app_mobile_start.png" width="250"> <img src="img/app_mobile_answer.png" width="250">

*The twin at phone width, captured with a headless browser against the running app.*

## What I found in the course code

I tested the course's apps with Streamlit's own test harness (`AppTest`), which types and clicks like a user.

| Problem | Evidence |
|---|---|
| The main "Digital Twin Chat" cell crashes | It stores the app in a `'''` string that also contains a `'''` docstring: SyntaxError |
| Replies come from substring matching | Once the quotes are fixed, "I sometimes run late" gets the current time ("sometimes" contains "time") |
| "Clear Chat" also deletes the welcome message | 0 messages after clearing |
| The "confirm before delete" tip can never delete | Ticking "Are you sure?" reruns the script, and on that rerun the button is no longer clicked: "not deleted" |

The confirmation fix is to remember the first click in `st.session_state`. My version deletes when asked.

## What I built

**Exercises 1 to 4,** each saved in [app/exercises/](../app/exercises) and tested with `AppTest`:

- calculator, including a friendly divide-by-zero error
- to-do list with session state and a confirmation that works
- chat with timestamps and a sidebar clear button, matching whole words so "What is this?" isn't a greeting
- dashboard of my own course progress: 17 notebooks, 94 tests, with filters, tabs and expanders

**Exercise 5, the twin as a web app:**

| Requirement | How |
|---|---|
| Chat | `st.chat_message` + `st.chat_input`, timestamps, and which tools each answer used |
| Profile, history, settings | sidebar profile, per-visitor history, **Start over**, **Download chat**, memory and safety log |
| Stats | questions, tools used, messages blocked |
| Errors and loading | a spinner, and a friendly message instead of a stack trace; if the live model fails, it falls back to offline answers |
| Mobile | centered layout, starter questions as big buttons, tested at 390 px |
| Languages | Kiswahili greetings and questions; security checks run on the original message before any words are stripped |
| No key | offline mode: notes, tools and guardrails still work |

The web app and the WhatsApp bot share one layer, `channels.py`, so both give the same answers and run the same safety checks.

## Run it

```bash
pip install -r app/requirements.txt
streamlit run app/streamlit_app.py
```
