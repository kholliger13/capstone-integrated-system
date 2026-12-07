"""Ask Purdue against the frozen fact set and archive the guard decision."""

import json
from pathlib import Path
from string import Template
from tempfile import NamedTemporaryFile

from ai.chat_guard import SCHEMA, advice_requested, guard_chat, refusal
from ai.genai_client import ROOT, api_key, call_genai, utc_now

FACTS = ROOT / "data/chat/facts.json"
REPLAY = ROOT / "data/chat/replay.json"
LOGS = ROOT / "data/chat_logs"
PROMPT = ROOT / "ai/prompts/analyst_chat_v2.txt"
MODEL = "gpt-oss:120b"


def load_facts():
    return json.loads(FACTS.read_text())["facts"]


def write_interaction(record):
    LOGS.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", prefix="question-", suffix=".json", dir=LOGS,
                            encoding="utf-8", delete=False) as file:
        json.dump(record, file, ensure_ascii=False, indent=2)
        file.write("\n")
    return Path(file.name)


def ask_analyst(question, facts):
    if not question.strip():
        raise ValueError("Enter a committee question.")
    key = api_key()
    if key and key in question:
        raise ValueError("The question contains credential text. Remove it before submitting.")
    record = {
        "question": question, "timestamp_utc": utc_now().isoformat(),
        "model": None, "raw_answer": None, "call_log": None,
    }
    if advice_requested(question):
        record.update(refusal())
    else:
        try:
            system = Template(PROMPT.read_text()).substitute(
                facts=json.dumps(facts, ensure_ascii=False, separators=(",", ":")),
            )
            response = call_genai(
                [{"role": "system", "content": system}, {"role": "user", "content": question}],
                MODEL, SCHEMA, log_directory=LOGS,
            )
            record.update(model=response["model"], raw_answer=response["content"], call_log=response.get("call_log"))
            record.update(guard_chat(record["raw_answer"], facts))
        except (ValueError, OSError) as error:
            record.update(verdict="BLOCKED", reason=str(error), response=None)
    write_interaction(record)
    return record
