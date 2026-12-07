import hashlib
import json

import streamlit as st

from ai.analyst_chat import FACTS, REPLAY, ask_analyst, load_facts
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
    st.info("Live chat needs GENAI_API_KEY. These recorded questions use the frozen facts and guard.")
    try:
        replay = json.loads(REPLAY.read_text())
        latest_hash = replay.get("v2_fact_sha256", replay["fact_sha256"])
        if latest_hash != hashlib.sha256(FACTS.read_bytes()).hexdigest():
            st.caption("The latest replay used an earlier frozen fact snapshot.")
        revisions = {item["question_number"]: item for item in replay.get("revisions", [])}
        for number, record in enumerate(replay["interactions"], 1):
            st.subheader(record["question"])
            revision = revisions.get(number)
            if revision:
                st.caption("Latest replay · v2")
                show(revision["interaction"])
                st.caption("Original replay · v1 · earlier fact snapshot")
            show(record)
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
