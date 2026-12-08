"""Reproduce the submitted Edition B terminal-growth changed-input record."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from corporate.edition_b import load_edition_b
from corporate.risk_free import load_risk_free_rate
from tools.run_locked_record import run_case

STRESS_GROWTH = 0.025


def run_locked_record_2():
    decision, _, config = load_edition_b()
    rate = load_risk_free_rate(decision).decimal
    growth = config.valuation["terminal_growth"]
    if (str(decision), rate, growth) != ("2026-10-29", 0.0499, 0.03):
        raise ValueError("Frozen Edition B date, DGS10 or terminal growth differs from the prediction.")
    rows = {label: run_case(decision, config, rate, trial_growth)
            for label, trial_growth in (("before", growth), ("stress", STRESS_GROWTH))}
    for row in rows.values():
        if not row["wacc"] > row["growth"] or not row["terminal_roic"] > row["growth"]:
            raise ValueError("Terminal-growth guard failed at the frozen closing price.")
    return rows


if __name__ == "__main__":
    print(json.dumps(run_locked_record_2(), indent=2))
