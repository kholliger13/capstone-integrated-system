"""Evaluate Committee candidate triggers and the resulting counterfactual mix."""

from math import isfinite

from corporate.COST_project1_revised import SCENARIOS
from corporate.decision_map import evaluate_cell, frozen_inputs, optimizer_grid
from corporate.entry_price import build_entry_results
from investment.satellite import CAP, exposure, load_holdings
from investment.valuation_handoff import load_valuation


def validate_inputs(price, rate, margin, qqq_cost):
    if not all(isfinite(item) for item in (price, rate, margin, qqq_cost)):
        raise ValueError("All trigger inputs must be finite.")
    if price <= 0:
        raise ValueError("COST price must be positive.")
    if not 0 <= rate <= 0.15:
        raise ValueError("DGS10 must be between 0% and 15%.")
    if not 0.05 <= margin <= 0.25:
        raise ValueError("Merchandise gross margin must be between 5% and 25%.")
    if not 0 <= qqq_cost <= 0.15:
        raise ValueError("QQQ's COST weight must be between 0% and 15%.")


def evaluate_triggers(price, rate, margin, qqq_cost):
    validate_inputs(price, rate, margin, qqq_cost)
    decision, _, config, frozen_rate, _, implied = frozen_inputs()
    ceiling = config.valuation["price"]
    hurdle = build_entry_results()["scenarios"]["base"]["full"]["hurdle"]["highest_cent"]
    if hurdle is None or implied is None:
        raise ValueError("A frozen candidate threshold is unavailable.")
    grid = optimizer_grid(qqq_cost)
    case = evaluate_cell(config, decision, rate, margin, config.valuation["terminal_growth"],
                         price, grid, ceiling)
    if case["status"] != "valid":
        raise ValueError(case["reason"])
    compound = case["compound_return"]
    frozen_return = load_valuation("B")["scenarios"]["base"]["0"]["implied_annual_returns"]["5"]
    frozen_grid = optimizer_grid()
    frozen_weight = frozen_grid.direct_weight(frozen_return)
    # Screen the frozen allocation under the new holdings before applying the
    # portfolio cap. The optimized scenario is reported separately.
    frozen_mix_exposure = exposure(frozen_grid.select_weights(frozen_return), qqq_cost)[2]
    result_exposure = exposure(grid.select_weights(compound), qqq_cost)[2]
    signals = [
        {"signal": "COST price", "threshold": f"At or below ${hurdle:,.2f}", "value": f"${price:,.2f}",
         "fired": price <= hurdle},
        {"signal": "Merchandise gross margin", "threshold": f"At or above {implied:.4%}",
         "value": f"{margin:.4%}", "fired": margin >= implied},
        {"signal": "DGS10", "threshold": f"Below {frozen_rate - .01:.2%} or above {frozen_rate + .01:.2%}",
         "value": f"{rate:.2%}", "fired": abs(rate - frozen_rate) > .01 + 1e-12},
        {"signal": "COST exposure in frozen mix", "threshold": f"Above {CAP:.0%}",
         "value": f"{frozen_mix_exposure:.4%}", "fired": frozen_mix_exposure > CAP + 1e-12},
    ]
    return {**case, "signals": signals, "scenario_exposure": result_exposure,
            "decision_changes": case["cost_weight"] != frozen_weight, "ceiling": ceiling,
            "frozen_hurdle_price": hurdle}


def monitor_defaults():
    _, _, config, rate, _, _ = frozen_inputs()
    margin = SCENARIOS["base"]["assumption_overrides"]["gross_margin"]
    return config.valuation["price"], rate, margin, load_holdings()["percentage_of_net_assets"] / 100
