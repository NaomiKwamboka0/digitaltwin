import streamlit as st

st.title('✅ To-do list')
st.session_state.setdefault('todos', [])
st.session_state.setdefault('confirm_clear', False)

with st.form('add', clear_on_submit=True):
    new = st.text_input('New task')
    if st.form_submit_button('Add') and new.strip():
        st.session_state.todos.append({'task': new.strip(), 'done': False})

for i, t in enumerate(st.session_state.todos):
    t['done'] = st.checkbox(t['task'], value=t['done'], key=f'todo_{i}')

open_count = sum(not t['done'] for t in st.session_state.todos)
st.caption(f'{open_count} open, {len(st.session_state.todos) - open_count} done')

if st.session_state.todos and st.button('Clear all'):
    st.session_state.confirm_clear = True
if st.session_state.confirm_clear:
    if st.button('Yes, clear everything'):
        st.session_state.todos, st.session_state.confirm_clear = [], False
        st.rerun()
