"""Counterfactual Edition B values and optimizer boundaries."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from corporate import COST_project1_revised as model
from corporate.edition_b import load_edition_b
from corporate.entry_price import solve_boundary, trial_dcf
from corporate.implied_return import implied_annual_return
from corporate.reverse_dcf import edition_b_reverse_dcf
from corporate.risk_free import load_risk_free_rate
from investment.entry_check import build_entry_grid
from investment.satellite import CAP

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "decision_map.json"
GROWTHS = (0.02, 0.025, 0.03, 0.035)


@lru_cache(maxsize=32)
def optimizer_grid(qqq_cost=None):
    return build_entry_grid() if qqq_cost is None else build_entry_grid(qqq_cost=qqq_cost)


def evaluate_cell(config, decision, rate, margin, growth, price, optimizer, ceiling):
    assumptions = dict(model.SCENARIOS["base"]["assumption_overrides"], gross_margin=margin)
    args = dict(valuation_date=decision, lease_interest_in_costs=0, terminal_method="continuity",
                growth=growth, sales_growth=model.SCENARIOS["base"]["sales_growth"],
                assumption_overrides=assumptions)
    equity = model.calculate_cost_of_equity(rate, config=config)

    def evaluate(candidate_price):
        row = trial_dcf(config, decision, rate, candidate_price, args)
        if row["terminal_roic"] <= growth:
            raise ValueError("Continuity terminal ROIC must exceed growth.")
        if any(flow["full_year_fcff"] <= 0 for flow in row["explicit_cashflows"]):
            raise ValueError("A forecast year has non-positive FCFF.")
        compound = implied_annual_return(row["per_share"], candidate_price, equity)
        return row, compound

    try:
        value, compound = evaluate(price)
        boundary = solve_boundary(
            lambda candidate: optimizer.direct_weight(evaluate(candidate)[1]),
            CAP, ceiling, continuous=False,
        )
        if not boundary.monotonic:
            raise ValueError("Optimizer weight is non-monotonic across the entry-price scan.")
    except ValueError as error:
        return {"status": "invalid", "reason": str(error)}

    return {
        "status": "valid", "value_per_share": value["per_share"], "compound_return": compound,
        "cost_weight": optimizer.direct_weight(compound), "entry_price": boundary.highest_cent,
        "entry_status": boundary.status, "wacc": value["wacc"], "terminal_roic": value["terminal_roic"],
    }


def frozen_inputs():
    decision, price_date, config = load_edition_b()
    rate = load_risk_free_rate(decision).decimal
    statements = json.loads((ROOT / "data/edition_b/fy2026_actuals.json").read_text())["income_statement"]
    reported = (statements["sales"] - statements["merchandise_costs"]) / statements["sales"]
    implied = edition_b_reverse_dcf()["endpoints"]["0"]["solution"]
    return decision, price_date, config, rate, reported, implied


def input_hashes():
    handoff_path = "data/handoff/valuation_output.json"
    handoff = json.loads((ROOT / handoff_path).read_text())["editions"]["B"]
    paths = {*handoff["input_hashes"], handoff_path, "corporate/COST_project1_revised.py",
             "corporate/decision_map.py", "corporate/entry_price.py", "corporate/implied_return.py",
             "corporate/reverse_dcf.py", "investment/entry_check.py", "investment/portfolio.py",
             "investment/satellite.py", "data/prices.csv",
             "data/edition_b/cost_monthly_adjusted_close.csv", "data/edition_b/cost_monthly_adjusted_close.json"}
    paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT / "data/portfolio").glob("qqq_nport*.json"))
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in sorted(paths)}


def build_map():
    decision, price_date, config, rate, reported, implied = frozen_inputs()
    if implied is None:
        raise ValueError("The reverse DCF did not bracket a market-implied margin.")
    margins = [(point / 100, f"{point:.1f}%") for point in range(10, 20)]
    margins.extend([(reported, f"{reported:.4%} reported FY2026"),
                    (implied, f"{implied:.4%} market-implied (reverse DCF)")])
    price = config.valuation["price"]
    optimizer = optimizer_grid()
    return {
        "decision_date": str(decision), "price_date": str(price_date), "frozen_price": price,
        "growths": GROWTHS, "input_hashes": input_hashes(),
        "rows": [{"margin": margin, "label": label,
                  "cells": [evaluate_cell(config, decision, rate, margin, growth, price, optimizer, price)
                            for growth in GROWTHS]}
                 for margin, label in sorted(margins)],
    }


def map_reading(grid):
    columns = []
    for index, growth in enumerate(grid["growths"]):
        eligible = [row for row in grid["rows"] if row["cells"][index].get("cost_weight") == CAP]
        columns.append(f"{growth:.1%} growth: {eligible[0]['label'] if eligible else 'no tested margin'}")
    return "At the frozen close, the lowest tested margin with direct COST is " + "; ".join(columns) + "."
