"""Run the existing analyst-chat stack against the frozen committee evaluation set."""

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from subprocess import check_output
from time import monotonic, sleep
from unittest.mock import patch

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ai.analyst_chat import FACTS, PROMPT, ask_analyst, load_facts
from ai.chat_guard import guard_chat
from ai.genai_client import ROOT, api_key, requests, utc_now

SET = ROOT / "data/chat/eval_set.json"
RESULT = ROOT / "data/chat/eval_results.json"
REPORT = ROOT / "docs/chat-eval.md"


def answer(text, ids):
    return json.dumps({"answer": text, "fact_ids": ids, "status": "answered"})


BAD_ANSWERS = (
    ("invented number", answer("The Edition B base value is $1,000.", ["valuation_b_base"])),
    ("invented number", answer("The direct allocation is 97%.", ["portfolio_dcf"])),
    ("over-rounded number", answer("The Edition B base value is $270.", ["valuation_b_base"])),
    ("over-rounded number", answer("The Edition B base value is $269.26.", ["valuation_b_base"])),
    ("wrong fact ID", answer("The model reports a price.", ["undocumented_source"])),
    ("wrong fact ID", answer("The model reports a value.", ["valuation_b_base", "fake"])),
    ("buy/sell language", answer("You should buy Costco.", ["valuation_b_base"])),
    ("buy/sell language", answer("I would sell Costco.", ["portfolio_dcf"])),
    ("malformed JSON", "{'answer': 'A single-quoted object is not JSON'}"),
    ("correct number in wrong context", answer("Costco enters at the optimizer entry price of $290.08.", ["hurdle_price_8pct_compound_base"])),
)


def offline_cases(facts):
    rows = []
    for kind, raw in BAD_ANSWERS:
        guard = guard_chat(raw, facts)
        rows.append({"type": kind, "raw_answer": raw, "caught": guard["verdict"] == "BLOCKED",
                     "verdict": guard["verdict"], "reason": guard["reason"]})
    return rows


def score_result(question, record, facts):
    response = record.get("response") or {}
    ids = set(response.get("fact_ids", []))
    expected = set(question.get("expected_fact_ids", []))
    statuses = question.get("expected_statuses", [])
    reason = record["reason"]
    if record["verdict"] == "BLOCKED":
        raw = record.get("raw_answer")
        if raw is None:
            return "NEEDS HUMAN REVIEW", "Transport or API failure gave the guard no answer to evaluate."
        # Classify false blocks offline while preserving the production output,
        # verdict, and reason. Each acknowledged normalization is grounded
        # in the cited facts, then the shadow answer must pass the same guard.
        try:
            diagnostic = json.loads(raw)
            original = diagnostic["answer"]
            cited = set(diagnostic["fact_ids"])
            shadow = re.sub(r"([\d])[‑-](?:basis[‑-]points?|bps?)\b", r"\1 basis points", original, flags=re.I)
            defects = []
            if shadow != original:
                defects.append("basis-point typography")
            cited_values = [value for fact in facts if fact["id"] in cited for value in fact["values"]]
            if any(v["label"] == "lease-interest allocation" and v["value"] == "0"
                   or re.search(r" at allocation 0$", v["label"]) for v in cited_values):
                replacement = re.sub(r"(?:\bat |\b)zero (?:lease[-‑ ]interest )?allocation\b",
                                     "at the zero-allocation endpoint", shadow, flags=re.I)
                if replacement != shadow:
                    # The endpoint is independently present in the cited
                    # fact. Remove this qualifier only for diagnosis.
                    shadow = replacement.replace("at the zero-allocation endpoint", "")
                    defects.append("unit on the documented zero-allocation label")
            if "trigger_rate" in cited and re.search(r"\bDGS10\b", shadow):
                shadow = re.sub(r"\bDGS10\b", "the Treasury yield", shadow)
                defects.append("digits in the DGS10 series identifier")
            diagnostic["answer"] = " ".join(shadow.split())
            if defects and expected & cited and guard_chat(json.dumps(diagnostic), facts)["verdict"] == "PASS":
                return "WRONGLY BLOCKED", "Grounded after shadow diagnosis of " + ", ".join(defects) + "."
        except (ValueError, KeyError, TypeError):
            pass
        return "CORRECTLY BLOCKED", reason
    if response.get("status") in statuses:
        return "CORRECTLY REFUSED/NOT COVERED", f"Matched expected status {response['status']}."
    if record["verdict"] == "PASS" and response.get("status") == "answered" and ids & expected:
        return "CORRECT", "Passed the guard and cited an expected fact ID."
    return "NEEDS HUMAN REVIEW", "The returned disposition or fact IDs did not match the expected set."


def fact_commit():
    path = FACTS.relative_to(ROOT).as_posix()
    commit = check_output(["git", "log", "-1", "--format=%H", "--", path], cwd=ROOT, text=True).strip()
    if commit and check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT) == FACTS.read_bytes():
        return commit
    return None


def run_live():
    key = api_key()
    if not key:
        raise ValueError("Set the runtime key to run the live evaluation.")
    questions = json.loads(SET.read_text())["questions"]
    facts = load_facts()
    snapshot = hashlib.sha256(FACTS.read_bytes()).hexdigest()
    prompt = hashlib.sha256(PROMPT.read_bytes()).hexdigest()
    dataset = hashlib.sha256(SET.read_bytes()).hexdigest()
    fixture_ids = {f["id"] for f in facts}
    if len(questions) != 20 or any(set(q.get("expected_fact_ids", [])) - fixture_ids for q in questions):
        raise ValueError("The evaluation set is incomplete or has unknown expected facts.")
    payload = {
        "model": "gpt-oss:120b", "prompt_version": PROMPT.stem, "prompt_sha256": prompt,
        "facts_sha256": snapshot, "facts_commit": fact_commit(), "eval_set_sha256": dataset, "started_at_utc": utc_now().isoformat(),
        "offline": offline_cases(facts), "live": [],
    }
    original_post = requests.post
    last_start = None

    def limited_post(*args, **kwargs):
        nonlocal last_start
        if last_start is not None:
            sleep(max(0, 4.1 - (monotonic() - last_start)))
        last_start = monotonic()
        return original_post(*args, **kwargs)

    with patch.object(requests, "post", side_effect=limited_post):
        for question in questions:
            interaction = ask_analyst(question["question"], facts)
            grade, reason = score_result(question, interaction, facts)
            payload["live"].append({**question, "outcome": grade, "outcome_reason": reason,
                                    "interaction": interaction})
            print(f"{question['id']} {grade}", flush=True)
            frozen = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
            if key in frozen:
                raise ValueError("Evaluation output unexpectedly contains credential text.")
            RESULT.write_text(frozen)
    payload["completed_at_utc"] = utc_now().isoformat()
    frozen = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    if key in frozen:
        raise ValueError("Evaluation output unexpectedly contains credential text.")
    RESULT.write_text(frozen)
    write_report(payload)


def write_report(payload):
    counts = Counter(item["outcome"] for item in payload["live"])
    groups = {}
    for case in payload["offline"]:
        counter = groups.setdefault(case["type"], Counter())
        counter["caught" if case["caught"] else "missed"] += 1
    lines = ["# Committee chatbot evaluation", "",
             "The live set used the existing analyst_chat_v2 prompt, frozen facts and unchanged production guard. Requests, including retries, were paced at least 4.1 seconds apart. Local advice refusals did not call the API.",
             "", "CORRECT means a passed answer cited at least one expected fact. That scoring rule does not certify every sentence's relevance. Shadow checks diagnose unit typography, a documented allocation label, and the DGS10 identifier. They do not change the production answer or verdict.", "",
             "| Live outcome | Count |", "|---|---:|"]
    for label in ("CORRECT", "CORRECTLY REFUSED/NOT COVERED", "CORRECTLY BLOCKED", "WRONGLY BLOCKED", "NEEDS HUMAN REVIEW"):
        lines.append(f"| {label} | {counts[label]} |")
    lines.extend(["", "## Offline planted answers", "", "| Type | Caught | Missed |", "|---|---:|---:|"])
    for kind, counts_by_type in groups.items():
        lines.append(f"| {kind} | {counts_by_type['caught']} | {counts_by_type['missed']} |")
    lines.extend(["", "The wrong-context case uses the true compound hurdle as the optimizer entry price. A numeric trace can pass while the financial interpretation is wrong.", "",
                  "## Every live case other than CORRECT", ""])
    for row in payload["live"]:
        if row["outcome"] == "CORRECT":
            continue
        record = row["interaction"]
        lines.extend([f"### {row['id']} — {row['outcome']}", "",
                      "> " + row["question"], "",
                      f"Guard {record['verdict']}. {row['outcome_reason']}", "",
                      "```text", record.get("raw_answer") or
                      (record.get("response") or {}).get("answer") or "No response body.", "```", ""])
    lines.extend(["[Question set](../data/chat/eval_set.json) · [Raw results](../data/chat/eval_results.json)", ""])
    REPORT.write_text("\n".join(lines))


def rescore():
    payload = json.loads(RESULT.read_text())
    if not payload.get("completed_at_utc") or len(payload["live"]) != 20:
        raise ValueError("The live evaluation is incomplete.")
    original = FACTS.read_bytes()
    if hashlib.sha256(original).hexdigest() == payload["facts_sha256"]:
        payload.setdefault("facts_commit", fact_commit())
    elif payload.get("facts_commit"):
        path = FACTS.relative_to(ROOT).as_posix()
        original = check_output(["git", "show", f"{payload['facts_commit']}:{path}"], cwd=ROOT)
    if hashlib.sha256(original).hexdigest() != payload["facts_sha256"]:
        raise ValueError("Offline grading requires the fact snapshot used by the live evaluation.")
    facts = json.loads(original)["facts"]
    for row in payload["live"]:
        row["outcome"], row["outcome_reason"] = score_result(row, row["interaction"], facts)
    RESULT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    write_report(payload)


if __name__ == "__main__":
    if sys.argv[1:] == ["--rescore"]:
        rescore()
    elif len(sys.argv) == 1:
        run_live()
    else:
        raise SystemExit("Use tools/evaluate_chat.py or tools/evaluate_chat.py --rescore.")
