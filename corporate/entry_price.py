"""Edition B price thresholds under the fixed operating and portfolio assumptions."""

from dataclasses import asdict, dataclass, replace
from math import floor
from typing import Callable

from corporate import COST_project1_revised as model
from corporate.edition_b import load_edition_b
from corporate.implied_return import implied_annual_return
from corporate.risk_free import load_risk_free_rate
from investment.entry_check import build_entry_grid
from investment.satellite import CAP, OBJECTIVE

LOWER_PRICE = 50
SCAN_STEP = 5
SCENARIOS = ("downside", "base", "upside")


@dataclass(frozen=True)
class Boundary:
    status: str
    highest_cent: float | None
    next_cent: float | None
    at_cent: float | None
    above_cent: float | None
    root: float | None
    at_root: float | None
    scan_points: int
    first_value: float
    last_value: float
    scan_bracket: tuple | None
    monotonic: bool


def solve_boundary(metric: Callable[[float], float], threshold, maximum, *, continuous):
    """Scan ascending prices and solve a monotone pass-to-fail transition."""
    upper_cents = floor(maximum * 100 + 0.5)
    cents = list(range(LOWER_PRICE * 100, upper_cents, SCAN_STEP * 100)) + [upper_cents]
    values = [metric(price / 100) for price in cents]
    summary = (len(cents), values[0], values[-1])
    monotonic = all(right <= left + 1e-12 for left, right in zip(values, values[1:]))
    if not monotonic:
        return Boundary("non-monotonic", *([None] * 6), *summary, None, False)
    if values[0] < threshold or values[-1] >= threshold:
        return Boundary("unbracketed", *([None] * 6), *summary, None, True)

    upper = next(i for i, value in enumerate(values) if value < threshold)
    low, high = cents[upper - 1], cents[upper]
    bracket = (low / 100, high / 100)
    while high - low > 1:
        mid = (low + high) // 2
        if metric(mid / 100) >= threshold:
            low = mid
        else:
            high = mid
    root = at_root = None
    if continuous:
        left, right = low / 100, high / 100
        while right - left > 1e-9:
            mid = (left + right) / 2
            if metric(mid) >= threshold:
                left = mid
            else:
                right = mid
        root = left
        at_root = metric(root)
    return Boundary(
        "solved", low / 100, high / 100, metric(low / 100), metric(high / 100),
        root, at_root, *summary, bracket, True,
    )


def trial_dcf(config, decision, risk_free, price, valuation_args):
    """Recompute WACC weights and continuity value at a candidate share price."""
    trial = replace(config, valuation={**config.valuation, "price": price})
    wacc = model.calculate_wacc(decision, risk_free_override=risk_free, config=trial)
    return model.dcf(wacc=wacc, config=trial, **valuation_args)


def build_entry_results(*, risk_free_override=None, terminal_growth_override=None):
    decision, price_date, config = load_edition_b()
    risk_free = load_risk_free_rate(decision).decimal if risk_free_override is None else risk_free_override
    cost_of_equity = model.calculate_cost_of_equity(risk_free, config=config)
    market_price = config.valuation["price"]
    market_wacc = model.calculate_wacc(decision, risk_free_override=risk_free, config=config)
    optimizer = build_entry_grid()
    growth = config.valuation['terminal_growth'] if terminal_growth_override is None else terminal_growth_override

    def run(scenario, horizon, fixed_wacc=None, *, include_entry=True):
        assumptions = model.SCENARIOS[scenario]
        valuation_args = dict(valuation_date=decision, lease_interest_in_costs=0,
                              terminal_method="continuity", growth=growth, **assumptions)
        fixed_value = (
            model.dcf(wacc=fixed_wacc, config=config, **valuation_args)["per_share"]
            if fixed_wacc is not None else None
        )

        def compound(price):
            if fixed_value is None:
                value = trial_dcf(config, decision, risk_free, price, valuation_args)["per_share"]
            else:
                value = fixed_value
            return implied_annual_return(value, price, cost_of_equity, horizon)

        result = {"hurdle": asdict(solve_boundary(compound, OBJECTIVE, market_price, continuous=True))}
        if include_entry:
            result["optimizer"] = asdict(solve_boundary(
                lambda price: optimizer.direct_weight(compound(price)), CAP, market_price, continuous=False,
            ))
        return result

    scenarios = {
        case: {"full": run(case, 5), "fixed": run(case, 5, market_wacc)}
        for case in SCENARIOS
    }
    sensitivity = {
        "horizons": {
            str(horizon): (scenarios["base"]["full"]["hurdle"] if horizon == 5
                           else run("base", horizon, include_entry=False)["hurdle"])
            for horizon in (3, 5, 10)
        },
        "fixed_wacc": {
            label: {
                "wacc": wacc,
                "hurdle": (scenarios["base"]["fixed"]["hurdle"] if label == "Edition B"
                           else run("base", 5, wacc, include_entry=False)["hurdle"]),
            }
            for label, wacc in (("−1 pp", market_wacc - 0.01), ("Edition B", market_wacc),
                                ("+1 pp", market_wacc + 0.01))
        },
    }
    terminal_share = {
        case: model.dcf(wacc=market_wacc, valuation_date=decision, config=config,
                        terminal_method="continuity", growth=growth, **model.SCENARIOS[case])["terminal_share"]
        for case in SCENARIOS
    }
    return {
        "decision_date": str(decision), "price_date": str(price_date), "market_price": market_price,
        "market_wacc": market_wacc, "scenarios": scenarios, "sensitivity": sensitivity,
        "terminal_share": terminal_share,
    }
