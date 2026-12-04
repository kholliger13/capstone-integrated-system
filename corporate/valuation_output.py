"""Regenerate the offline valuation handoff with python -m corporate.valuation_output."""

import hashlib
import json
from pathlib import Path

from corporate import COST_project1_revised as model
from corporate.edition_b import load_edition_b
from corporate.implied_return import implied_annual_return
from corporate.risk_free import load_risk_free_rate

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "handoff" / "valuation_output.json"
HORIZONS = (3, 5, 10)


def sha256(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def build_output():
    b_date, b_price_date, b_config = load_edition_b()
    editions = {}
    model_path = "corporate/COST_project1_revised.py"
    for edition, decision, price_date, config in (
        ("A", model.EDITION_A_DATE, model.EDITION_A_DATE, model.EDITION_A_CONFIG),
        ("B", b_date, b_price_date, b_config),
    ):
        rate = load_risk_free_rate(decision)
        rate_prefix = f"data/rates_source_vintages/DGS10_2024-08-01_{decision}_{rate.vintage_date}"
        inputs = [rate_prefix + suffix for suffix in (".csv", ".json")]
        inputs.append("corporate/risk_free.py")
        if edition == "B":
            inputs.extend(f"data/edition_b/{name}" for name in (
                "inputs.json", "cost_dcf_close.csv", "cost_dcf_close.json",
                "fy2026_actuals.json", "cost-fy2026-filing-mirror.html", "cost-fy2026-filing-mirror.json",
            ))
            inputs.append("corporate/edition_b.py")
        wacc = model.calculate_wacc(decision, risk_free_override=rate.decimal, config=config)
        cost_of_equity = model.calculate_cost_of_equity(rate.decimal, config=config)
        price = config.valuation["price"]
        scenarios = {}
        for case, result in model.run_scenarios(decision, wacc=wacc, model_config=config).items():
            scenarios[case] = {}
            for allocation, endpoint in result["allocation_endpoints"].items():
                value = endpoint["valuation"]["per_share"]
                scenarios[case][allocation] = {
                    "value_per_share": value,
                    "implied_annual_returns": {
                        str(years): implied_annual_return(value, price, cost_of_equity, years)
                        for years in HORIZONS
                    },
                }
        editions[edition] = {
            "edition": edition,
            "decision_date": str(decision),
            "fiscal_base_date": str(config.base_date),
            "price": price,
            "price_date": str(price_date),
            "price_source": (
                f"{model_path} (Project 1 frozen comparison price)" if edition == "A"
                else "data/edition_b/cost_dcf_close.json (Yahoo Finance unadjusted close)"
            ),
            "risk_free": {
                "series": rate.series, "observation_date": str(rate.observation_date),
                "vintage_date": str(rate.vintage_date), "value_percent": rate.percent,
            },
            "beta": config.valuation["beta"],
            "erp": config.valuation["erp"],
            "shares_outstanding_millions": config.valuation["outstanding_shares"],
            "diluted_shares_proxy_millions": config.valuation["diluted_shares_proxy"],
            "debt_fair_value_millions": config.valuation["debt_fair_value_proxy"],
            "wacc": wacc,
            "cost_of_equity": cost_of_equity,
            "horizon_years": 5,
            "scenarios": scenarios,
            "input_hashes": {path: sha256(path) for path in inputs},
            "model_file_sha256": sha256(model_path),
        }
    return {"editions": editions}


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(build_output(), indent=2, allow_nan=False) + "\n")
