import streamlit as st

st.set_page_config(page_title='Twin progress', layout='centered')
WEEKS = {
    'Week 1': {'notebooks': 5, 'bricks': 'probability, anatomy, attention, prompting, API', 'tests': 0},
    'Week 2': {'notebooks': 4, 'bricks': 'text, context window, embeddings, RAG', 'tests': 0},
    'Week 3': {'notebooks': 4, 'bricks': 'tools, evals, guardrails, red teaming', 'tests': 77},
    'Week 4': {'notebooks': 4, 'bricks': 'web app, deployment, pitch, WhatsApp', 'tests': 17},
}

with st.sidebar:
    chosen = st.multiselect('Weeks', list(WEEKS), default=list(WEEKS))
picked = {w: WEEKS[w] for w in chosen}

st.title('📊 Digital twin progress')
c1, c2, c3 = st.columns(3)
c1.metric('Notebooks', sum(v['notebooks'] for v in picked.values()))
c2.metric('Tests added', sum(v['tests'] for v in picked.values()))
c3.metric('Weeks', len(picked))

overview, detail = st.tabs(['Overview', 'Details'])
with overview:
    st.bar_chart({w: v['notebooks'] for w, v in picked.items()})
with detail:
    for w, v in picked.items():
        with st.expander(w):
            st.write(f"Bricks: {v['bricks']}")
            st.write(f"Tests added: {v['tests']}")
