"""Streamlit chat UI. One file. Do not spend time styling it.

Run:
    make ui
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agent import AskHabilelabsAgent  # noqa: E402
from app.vector_store import VectorStore  # noqa: E402

st.set_page_config(page_title="Ask Habilelabs", layout="wide")
st.title("Ask Habilelabs")
st.caption("Week 3 RAG bot — cited answers over the Habilelabs corpus.")


@st.cache_resource
def get_agent() -> AskHabilelabsAgent:
    store = VectorStore()
    return AskHabilelabsAgent(store=store)


agent = get_agent()

with st.sidebar:
    st.header("Status")
    st.metric("Chunks in store", agent.store.count())
    if st.button("Reset conversation memory"):
        agent.memory.clear()
        st.toast("Memory cleared")
    st.divider()
    st.markdown(
        "Run `make ingest` first if chunk count is 0.\n\n"
        "Make sure `ollama serve` is running in another terminal."
    )

if "history" not in st.session_state:
    st.session_state.history = []

for turn in st.session_state.history:
    with st.chat_message(turn["role"]):
        st.markdown(turn["content"])
        if turn.get("citations"):
            st.caption("Sources: " + ", ".join(turn["citations"]))

if q := st.chat_input("Ask a question grounded in the Habilelabs corpus..."):
    st.session_state.history.append({"role": "user", "content": q})
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                r = agent.answer(q)
            except NotImplementedError as e:
                st.error(f"Not wired up yet: {e}")
                st.stop()
        st.markdown(r.answer)
        if r.citations:
            st.caption("Sources: " + ", ".join(r.citations))
        if r.tool_calls:
            with st.expander("Tool calls"):
                st.json(r.tool_calls)
    st.session_state.history.append(
        {"role": "assistant", "content": r.answer, "citations": r.citations}
    )
