"""Validate the offline valuation interface without importing valuation code."""

import hashlib
import json
import math
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HANDOFF = ROOT / "data" / "handoff" / "valuation_output.json"
MODEL = ROOT / "corporate" / "COST_project1_revised.py"
DECISION_DATES = {"A": date(2025, 10, 8), "B": date(2026, 10, 29)}
SCENARIOS = ("downside", "base", "upside")
ALLOCATIONS = ("0", "63")
HORIZONS = ("3", "5", "10")


def finite_number(value, label):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f"Valuation handoff {label} must be a finite number.")
    return value


def load_valuation(edition, *, path=HANDOFF):
    if edition not in DECISION_DATES:
        raise ValueError("Valuation handoff edition must be A or B.")
    try:
        payload = json.loads(path.read_text())
        record = payload["editions"][edition]
        if record["edition"] != edition:
            raise ValueError("Valuation handoff edition does not match its selected key.")
        decision = date.fromisoformat(record["decision_date"])
        if decision != DECISION_DATES[edition]:
            raise ValueError(f"Valuation handoff decision date is incorrect for Edition {edition}.")
        if date.fromisoformat(record["price_date"]) > decision:
            raise ValueError("Valuation handoff price date is after the decision date.")
        if finite_number(record["price"], "price") <= 0:
            raise ValueError("Valuation handoff price must be positive.")
        if not isinstance(record["price_source"], str) or not record["price_source"].strip():
            raise ValueError("Valuation handoff price source is empty.")
        finite_number(record["cost_of_equity"], "cost of equity")
        if record["horizon_years"] != 5:
            raise ValueError("Valuation handoff default horizon must be 5 years.")
        if hashlib.sha256(MODEL.read_bytes()).hexdigest() != record["model_file_sha256"]:
            raise ValueError("Valuation handoff model SHA256 does not match the current model file.")
        input_hashes = record["input_hashes"]
        if not isinstance(input_hashes, dict) or not input_hashes or any(
            not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
            for digest in input_hashes.values()
        ):
            raise ValueError("Valuation handoff input hashes must be recorded as SHA256 digests.")
        for case in SCENARIOS:
            for allocation in ALLOCATIONS:
                row = record["scenarios"][case][allocation]
                label = f"{case} allocation {allocation}"
                if finite_number(row["value_per_share"], f"{label} value per share") <= 0:
                    raise ValueError(f"Valuation handoff {label} value per share must be positive.")
                for horizon in HORIZONS:
                    finite_number(row["implied_annual_returns"][horizon], f"{label} {horizon}-year implied return")
    except KeyError as error:
        raise ValueError(f"Valuation handoff is missing required field {error.args[0]!r}.") from error
    except (OSError, TypeError, json.JSONDecodeError) as error:
        raise ValueError(f"Valuation handoff cannot be read or has invalid structure: {error}") from error
    return record
