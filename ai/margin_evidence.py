"""Run or replay the margin evidence check against the verified frozen Item 7."""

import hashlib
import json
import os
from string import Template
from tempfile import NamedTemporaryFile

from ai.genai_client import MODELS, ROOT, RUNS, call_genai, utc_now
from ai.guard import SCHEMA, guard_evidence

PROMPT = ROOT / "ai" / "prompts" / "margin_evidence_v1.txt"
MDNA = ROOT / "data" / "edition_b" / "mdna_fy2026.txt"
LATEST = RUNS / "margin_evidence_latest.json"
SYSTEM = "Extract evidence from the supplied filing excerpt and return only the requested JSON object."
BASE_ROUND = "0"


def frozen_question_inputs():
    from corporate.reverse_dcf import edition_b_reverse_dcf

    raw = MDNA.read_bytes()
    metadata = json.loads(MDNA.with_suffix(".json").read_text())
    if hashlib.sha256(raw).hexdigest() != metadata["sha256"]:
        raise ValueError("Frozen Item 7 does not match its source sidecar hash.")
    estimates = edition_b_reverse_dcf()["endpoints"]
    margin = estimates[BASE_ROUND]["solution"]
    if margin is None:
        raise ValueError("Edition B reverse DCF has no bracketed required gross margin.")
    statements = json.loads((MDNA.parent / "fy2026_actuals.json").read_text())
    income = statements["income_statement"]
    reported = (income["sales"] - income["merchandise_costs"]) / income["sales"]
    return raw.decode("utf-8"), margin, reported


def build_messages(mdna_text, required_margin, reported_margin):
    prompt = Template(PROMPT.read_text()).substitute(
        mdna_text=mdna_text, required_margin=f"{required_margin:.4%}",
        reported_margin=f"{reported_margin:.4%}",
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]


def prompt_sha256(messages):
    return hashlib.sha256(json.dumps(messages, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def freeze_guarded(response, mdna_text):
    raw = response["content"]
    record = {
        "model": response["model"], "timestamp_utc": response["timestamp_utc"],
        "prompt_sha256": response["prompt_sha256"], "call_log": response.get("call_log"),
        "source_sha256": hashlib.sha256(mdna_text.encode()).hexdigest(),
        "raw_output": raw, **guard_evidence(raw, mdna_text),
    }
    RUNS.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=RUNS, delete=False) as temp:
        json.dump(record, temp, ensure_ascii=False, indent=2)
        temp.write("\n")
    os.replace(temp.name, LATEST)
    return record


def check_margin_evidence(mdna_text, required_margin, reported_margin):
    model = json.loads(MODELS.read_text())["selected_model"]
    if not model:
        raise ValueError("Run Purdue model discovery before the live evidence check.")
    response = call_genai(build_messages(mdna_text, required_margin, reported_margin), model, SCHEMA)
    return freeze_guarded(response, mdna_text)


def load_replay(mdna_text, required_margin, reported_margin):
    record = json.loads(LATEST.read_text())
    if record["source_sha256"] != hashlib.sha256(mdna_text.encode()).hexdigest():
        raise ValueError("Cached AI evidence refers to a different Item 7 source.")
    if record["prompt_sha256"] != prompt_sha256(build_messages(mdna_text, required_margin, reported_margin)):
        raise ValueError("Cached AI evidence refers to different margin inputs or prompt.")
    return {**record, **guard_evidence(record["raw_output"], mdna_text)}


def guard_manual(raw, model, mdna_text, required_margin, reported_margin):
    return freeze_guarded({
        "content": raw, "model": model, "timestamp_utc": utc_now().isoformat(),
        "prompt_sha256": prompt_sha256(build_messages(mdna_text, required_margin, reported_margin)),
    }, mdna_text)
