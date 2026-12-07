"""Evaluate the capped COST satellite from frozen portfolio and valuation inputs."""

import csv
import hashlib
import io
import json
from datetime import date

from investment import portfolio as engine
from investment.valuation_handoff import (
    ALLOCATIONS, HANDOFF, HORIZONS, ROOT, SCENARIOS, load_valuation,
)

CORE = ("QQQ", "XLE", "EWZ", "LQD", "TLT", "FBMPX")
TICKERS = (*CORE, "COST")
OBJECTIVE = 0.08
RESERVE_MIN = 0.20
RESERVE_ELIGIBLE = {"LQD", "TLT"}
CAP = 0.05
MODES = ("Historical", "DCF-implied")
DATA = ROOT / "data"
COST_PRICES = DATA / "edition_b" / "cost_monthly_adjusted_close.csv"
QQQ_HOLDINGS = DATA / "portfolio" / "qqq_nport_2026-06-30.json"


def verified_bytes(path, metadata_path):
    content = path.read_bytes()
    metadata = json.loads(metadata_path.read_text())
    if hashlib.sha256(content).hexdigest() != metadata["sha256"]:
        raise ValueError(f"Frozen portfolio input checksum mismatch for {path.name}.")
    return content


def load_holdings():
    capture = verified_bytes(QQQ_HOLDINGS, QQQ_HOLDINGS.with_suffix(".metadata.json"))
    holdings = json.loads(capture)
    if (holdings["fund_ticker"], holdings["holding_ticker"], holdings["holding_cusip"]) != (
        "QQQ", "COST", "22160K105",
    ):
        raise ValueError("QQQ look-through evidence must identify the COST common shares.")
    as_of = date.fromisoformat(holdings["as_of"])
    published = date.fromisoformat(holdings["published"])
    weight_pct = holdings["percentage_of_net_assets"]
    if not 0 < weight_pct <= 100 or published < as_of:
        raise ValueError("Invalid weight or dates in the QQQ holdings evidence.")
    return holdings


def historical_inputs(window):
    if window not in ("all", 36):
        raise ValueError("Choose all monthly returns or the last 36.")
    with (DATA / "prices.csv").open(newline="") as core_file:
        core_reader = csv.DictReader(core_file)
        if core_reader.fieldnames != ["Date", *CORE]:
            raise ValueError("Project 2 core price columns are invalid.")
        core = list(core_reader)

    capture = verified_bytes(COST_PRICES, COST_PRICES.with_suffix(".json"))
    cost_reader = csv.DictReader(io.StringIO(capture.decode("utf-8")))
    cost = list(cost_reader)
    if cost_reader.fieldnames != ["Date", "COST"] or [row["Date"] for row in cost] != [row["Date"] for row in core]:
        raise ValueError("COST adjusted closes must have exactly the Project 2 monthly dates.")

    combined = io.StringIO()
    writer = csv.DictWriter(combined, fieldnames=["Date", *TICKERS])
    writer.writeheader()
    for row, satellite in zip(core, cost, strict=True):
        writer.writerow({**row, "COST": satellite["COST"]})
    combined.seek(0)
    sleeves, correlations = engine.estimate_from_csv(combined, last_36_months=window == 36)
    for sleeve in sleeves:
        sleeve["reserve_eligible"] = sleeve["name"] in RESERVE_ELIGIBLE
    returns = len(core) - 1 if window == "all" else window
    return sleeves, correlations, core[-returns - 1]["Date"], core[-1]["Date"], returns


def exposure(weights, qqq_cost):
    direct = weights[-1] if len(weights) == len(TICKERS) else 0.0
    indirect = qqq_cost * weights[0]
    return direct, indirect, direct + indirect


def evaluate(weights, sleeves, covariance, qqq_cost):
    direct, indirect, total = exposure(weights, qqq_cost)
    estimate = engine.expected_return(weights, sleeves)
    reserve = engine.reserve_eligible_weight(weights, sleeves)
    return {
        "weights": dict.fromkeys(TICKERS, 0.0) | dict(zip(TICKERS, weights)),
        "return": estimate,
        "volatility": engine.portfolio_volatility(weights, covariance),
        "reserve_weight": reserve,
        "direct": direct,
        "indirect": indirect,
        "total": total,
        "mandate_pass": estimate >= OBJECTIVE - 1e-12 and reserve >= RESERVE_MIN - 1e-12 and total <= CAP + 1e-12,
    }


def run_comparison(edition, scenario, allocation, horizon, *, window="all", handoff_path=HANDOFF):
    valuation = load_valuation(edition, path=handoff_path)
    if scenario not in SCENARIOS or allocation not in ALLOCATIONS or horizon not in HORIZONS:
        raise ValueError("Choose a supported valuation scenario, allocation and horizon.")
    compound = valuation["scenarios"][scenario][allocation]["implied_annual_returns"][horizon]
    sleeves, correlations, start, end, count = historical_inputs(window)
    holdings = load_holdings()
    qqq_cost = holdings["percentage_of_net_assets"] / 100
    sigma = sleeves[-1]["volatility"]
    arithmetic = compound + 0.5 * sigma ** 2

    def within_cap(weights):
        return exposure(weights, qqq_cost)[2] <= CAP + 1e-12

    core = sleeves[:-1]
    core_corr = [row[:-1] for row in correlations[:-1]]
    core_cov = engine.build_covariance_matrix(core, core_corr)
    no_satellite = engine.search_portfolio(
        core, core_corr, OBJECTIVE, RESERVE_MIN, True, admissible=within_cap,
    )
    portfolios = {}
    counts = {}
    for mode, cost_return in zip(MODES, (sleeves[-1]["return"], arithmetic), strict=True):
        candidates = [*core, {**sleeves[-1], "return": cost_return}]
        details = engine.search_portfolio(
            candidates, correlations, OBJECTIVE, RESERVE_MIN, True,
            last_sleeve_max_units=1, admissible=within_cap,
        )
        best = details["portfolio"]
        if best is None:
            raise ValueError(f"No feasible {mode} portfolio for the selected window.")
        covariance = engine.build_covariance_matrix(candidates, correlations)
        portfolios[mode] = evaluate(best["weights"], candidates, covariance, qqq_cost)
        counts[mode] = details["mixes_tested"]
    if no_satellite["portfolio"] is None:
        raise ValueError("No feasible six-fund portfolio for the selected window.")
    return {
        "valuation": valuation, "holdings": holdings, "history_start": start, "history_end": end,
        "monthly_returns": count, "historical": sleeves[-1]["return"], "compound": compound,
        "volatility": sigma, "arithmetic": arithmetic, "portfolios": portfolios, "mixes_tested": counts,
        "core_mixes_tested": no_satellite["mixes_tested"],
        "core": evaluate(no_satellite["portfolio"]["weights"], core, core_cov, qqq_cost),
        "equal": evaluate(engine.equal_weights(core), core, core_cov, qqq_cost),
        "inverse_vol": evaluate(engine.inverse_volatility_weights(core), core, core_cov, qqq_cost),
        "disagree": portfolios[MODES[0]]["direct"] != portfolios[MODES[1]]["direct"],
    }
