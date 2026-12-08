import hashlib
import json

import streamlit as st

from ai.analyst_chat import FACTS, ask_analyst, load_facts
from ai.genai_client import api_key

st.title("Ask the analyst")
st.caption("Ask about the system’s evidence, assumptions, or limits. The committee decision belongs to the analyst.")


def show(record):
    response = record["response"]
    if record["verdict"] == "BLOCKED":
        st.error(f"Answer blocked by guard. {record['reason']}")
        if record["raw_answer"] is not None:
            with st.expander("Raw answer"):
                st.code(record["raw_answer"], language="json")
    else:
        st.text(response["answer"])
        ids = response["fact_ids"]
        st.caption(f"{record['verdict']} · {record['reason']}")
        if ids:
            st.caption(f"Cited facts: {', '.join(ids)}")
    if note := record.get("replay_review"):
        st.warning(note)


if not api_key():
    st.info("Live chat needs GENAI_API_KEY. The evaluation replay is available without a key.")
    try:
        archive = json.loads(FACTS.with_name("eval_results.json").read_text())
        history = "Guard v1 history"
        version = st.radio("Replay version", ("Guard v2", history), horizontal=True)
        chosen = archive if version == history else archive["v2"]
        if chosen["facts_sha256"] != hashlib.sha256(FACTS.read_bytes()).hexdigest():
            st.caption("This replay used the fact snapshot held fixed across both guard versions.")
        st.markdown("[Guard v1 evaluation history](https://github.com/kholliger13/capstone-integrated-system/blob/main/docs/chat-eval.md#guard-v1-history)")
        entries = {item["id"]: item for item in chosen["live"]}
        selected = st.selectbox("Replay question", entries, format_func=lambda id_: entries[id_]["question"])
        row = entries[selected]
        st.caption(f"{version} · {row['outcome']}")
        show(row["interaction"])
    except (OSError, ValueError, KeyError) as error:
        st.error(f"Frozen chat replay unavailable. {error}")
    st.stop()

for record in st.session_state.get("analyst_chat_history", []):
    with st.chat_message("user"):
        st.text(record["question"])
    with st.chat_message("assistant"):
        show(record)

if question := st.chat_input("Ask a committee question"):
    try:
        with st.spinner("Checking the frozen facts…"):
            record = ask_analyst(question, load_facts())
        st.session_state.setdefault("analyst_chat_history", []).append(record)
        with st.chat_message("user"):
            st.text(record["question"])
        with st.chat_message("assistant"):
            show(record)
    except (ValueError, OSError, KeyError) as error:
        st.error(f"Answer blocked by guard. {error}")
