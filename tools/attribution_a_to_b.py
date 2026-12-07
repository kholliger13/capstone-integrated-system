"""Attribute the frozen A-to-B base valuation change across all driver orderings."""
import json
import sys
from dataclasses import replace
from datetime import timedelta
from itertools import permutations
from math import fsum
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from corporate import COST_project1_revised as model
from corporate.edition_b import load_edition_b
from corporate.implied_return import implied_annual_return
from corporate.risk_free import load_risk_free_rate

DRIVERS = ("rate", "price", "base", "timing")


def attribute():
    b_date, _, b_config = load_edition_b()
    editions = (model.EDITION_A_CONFIG, b_config)
    dates = (model.EDITION_A_DATE, b_date)
    rates = [load_risk_free_rate(date).decimal for date in dates]
    prices = [config.valuation["price"] for config in editions]
    elapsed_days = [(date - config.base_date).days for date, config in zip(dates, editions, strict=True)]
    evaluated = {}

    def value(state):
        if state not in evaluated:
            config = editions["base" in state]
            price = prices["price" in state]
            trial = replace(config, valuation={**config.valuation, "price": price})
            date = config.base_date + timedelta(days=elapsed_days["timing" in state])
            rate = rates["rate" in state]
            wacc = model.calculate_wacc(date, risk_free_override=rate, config=trial)
            equity = model.calculate_cost_of_equity(rate, config=trial)
            intrinsic = model.dcf(wacc=wacc, valuation_date=date, config=trial,
                                  terminal_method="continuity", **model.SCENARIOS["base"])["per_share"]
            evaluated[state] = {"value": intrinsic, "compound": implied_annual_return(intrinsic, price, equity, 5)}
        return evaluated[state]

    orders = []
    for order in permutations(DRIVERS):
        state = frozenset()
        changes = {}
        for driver in order:
            next_state = state | {driver}
            changes[driver] = {metric: value(next_state)[metric] - value(state)[metric]
                               for metric in ("value", "compound")}
            state = next_state
        orders.append({"order": order, "marginals": changes})

    parts = {driver: {metric: fsum(row["marginals"][driver][metric] for row in orders) / len(orders)
                      for metric in ("value", "compound")} for driver in DRIVERS}
    before, after = value(frozenset()), value(frozenset(DRIVERS))
    return {"before": before, "after": after, "parts": parts, "orders": orders}


if __name__ == "__main__":
    print(json.dumps(attribute(), indent=2))
