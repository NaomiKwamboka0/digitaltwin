"""
Naomi's digital twin, as a web app (Week 4, brick 14).

Run locally:   streamlit run app/streamlit_app.py
Live answers:  put GROQ_API_KEY in .streamlit/secrets.toml (never commit it) or in the host's
               secrets settings. Without a key the app runs in offline mode: tools, notes and
               guardrails still work, answers just come straight from the notes.
"""
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "twin"))
import channels  # noqa: E402

st.set_page_config(page_title="Naomi's digital twin", page_icon="🪞", layout="centered")


def api_key() -> str | None:
    """Host secrets first (Streamlit Cloud / Hugging Face), then the environment. Never asks the visitor."""
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:            # no secrets file at all
        pass
    return os.environ.get("GROQ_API_KEY")


@st.cache_data
def profile() -> dict:
    return json.loads((ROOT / "twin" / "profile.json").read_text(encoding="utf-8"))


@st.cache_data
def notes() -> str:
    return (ROOT / "twin" / "notes.md").read_text(encoding="utf-8")


def new_session() -> channels.ChatSession:
    return channels.ChatSession(api_key(), user="web", rate_limit=20)


if "chat" not in st.session_state:
    st.session_state.chat = new_session()
chat: channels.ChatSession = st.session_state.chat

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("About")
    st.write(profile()["profile"])
    st.caption("Mode: " + ("🟢 live (Groq, Llama 3.3)" if chat.live else "⚪ offline (notes and tools only)"))

    stats = chat.stats()
    c1, c2, c3 = st.columns(3)
    c1.metric("Questions", stats["questions"])
    c2.metric("Tools used", stats["tools_used"])
    c3.metric("Blocked", sum(stats["safety_events"].values()))

    if st.button("🔄 Start over", use_container_width=True, help="Clears this conversation. The notes stay."):
        st.session_state.chat = new_session()
        st.rerun()

    transcript = "\n\n".join(f"[{datetime.fromtimestamp(m['time']):%H:%M}] {m['role']}: {m['content']}" for m in chat.history)
    st.download_button("⬇️ Download chat", transcript or "No messages yet.", file_name="twin_chat.txt",
                       use_container_width=True, disabled=not chat.history)

    with st.expander("🛡️ Safety log"):
        st.write(chat.twin.safety_log.summary() or "Nothing blocked or redacted yet.")
    with st.expander("🧠 Memory"):
        st.write(chat.twin.memory_report())

# ---------------------------------------------------------------- main
st.title("🪞 Naomi's digital twin")
chat_tab, notes_tab, how_tab = st.tabs(["Chat", "What I know", "How it works"])

with chat_tab:
    if not chat.live:
        st.info("Running in offline mode: answers come straight from Naomi's notes and tools.", icon="ℹ️")

    with st.chat_message("assistant", avatar="🪞"):
        st.write(channels.TEXT["en"]["welcome"])

    for m in chat.history:
        with st.chat_message(m["role"], avatar="🪞" if m["role"] == "assistant" else "🙂"):
            st.write(m["content"])
            meta = datetime.fromtimestamp(m["time"]).strftime("%H:%M")
            if m.get("tools"):
                meta += " · used " + ", ".join(m["tools"])
            st.caption(meta)

    starters = ["What is HatuaCare?", "What do I usually do after work?", "What's 15% of 2400?", "Habari! TriqFlow ni nini?"]
    picked = None
    if not chat.history:
        cols = st.columns(2)
        for i, q in enumerate(starters):
            if cols[i % 2].button(q, key=f"starter_{i}", use_container_width=True):
                picked = q

    prompt = st.chat_input("Ask about Naomi's work, projects or routine…") or picked
    if prompt:
        with st.chat_message("user", avatar="🙂"):
            st.write(prompt)
        with st.chat_message("assistant", avatar="🪞"):
            with st.spinner("Thinking…"):
                try:
                    answer = chat.reply(prompt)
                except Exception as err:          # never show a stack trace to a visitor
                    answer = "Something went wrong on my side. Please try again in a moment."
                    st.session_state.last_error = repr(err)
            st.write(answer)
        st.rerun()

with notes_tab:
    st.caption("The twin only knows what's written here. It refuses anything else.")
    st.markdown(notes())

with how_tab:
    st.markdown(
        "- **Notes:** your question is matched against Naomi's notes, and only close matches are used.\n"
        "- **Tools:** maths, her routine, run streaks and a to-do list are handled by code, not guessed.\n"
        "- **Guardrails:** personal data is redacted, and dosing advice and false identities are blocked.\n"
        "- **Security:** prompt-injection attempts (English and Kiswahili) are blocked, and a canary catches leaks.\n"
        "- **Memory:** recent turns are kept; older ones are summarised.\n\n"
        "Code and tests: [github.com/NaomiKwamboka0/digitaltwin](https://github.com/NaomiKwamboka0/digitaltwin)"
    )
