import streamlit as st
from datetime import datetime

st.title('💬 Chat')
st.session_state.setdefault('messages', [])

with st.sidebar:
    if st.button('Clear chat'):
        st.session_state.messages = []

def bot_reply(text: str) -> str:
    words = text.lower().split()            # whole words, not substrings
    if words and words[0] in {'hi', 'hello', 'hey', 'habari'}:
        return 'Hi! Ask me anything.'
    return f'You said {len(words)} word(s). The twin comes in Exercise 5.'

for m in st.session_state.messages:
    with st.chat_message(m['role']):
        st.write(m['content'])
        st.caption(m['time'])

if prompt := st.chat_input('Type a message'):
    now = datetime.now().strftime('%H:%M')
    st.session_state.messages.append({'role': 'user', 'content': prompt, 'time': now})
    st.session_state.messages.append({'role': 'assistant', 'content': bot_reply(prompt), 'time': now})
    st.rerun()
