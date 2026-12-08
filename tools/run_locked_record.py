"""Reproduce the Edition B locked DGS10 experiment with a transient handoff."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from corporate import COST_project1_revised as model
from corporate.edition_b import load_edition_b
from corporate.entry_price import build_entry_results
from corporate.implied_return import implied_annual_return
from corporate.risk_free import load_risk_free_rate
from investment.satellite import run_comparison
from investment.valuation_handoff import HANDOFF

STRESS_RATE = 0.0399


def run_locked_record():
    decision, _, config = load_edition_b()
    baseline = load_risk_free_rate(decision).decimal
    if str(decision) != "2026-10-29" or baseline != 0.0499:
        raise ValueError("The frozen Edition B date or starting DGS10 differs from the prediction.")
    growth = config.valuation["terminal_growth"]
    return {label: run_case(decision, config, rate, growth)
            for label, rate in (("before", baseline), ("stress", STRESS_RATE))}


def run_case(decision, config, rate, growth):
    """Run the valuation, handoff, allocator and entry solver at explicit inputs."""
    equity = model.calculate_cost_of_equity(rate, config=config)
    wacc = model.calculate_wacc(decision, risk_free_override=rate, config=config)
    valuation = model.dcf(wacc=wacc, valuation_date=decision, config=config,
                          growth=growth, terminal_method="continuity", **model.SCENARIOS["base"])
    value = valuation["per_share"]
    compound = implied_annual_return(value, config.valuation["price"], equity, 5)
    handoff = json.loads(HANDOFF.read_text())
    row = handoff["editions"]["B"]
    row.update(cost_of_equity=equity, wacc=wacc)
    row["risk_free"]["value_percent"] = rate * 100
    endpoint = row["scenarios"]["base"]["0"]
    endpoint["value_per_share"] = value
    endpoint["implied_annual_returns"]["5"] = compound
    with TemporaryDirectory() as directory:
        path = Path(directory) / "locked_handoff.json"
        path.write_text(json.dumps(handoff))
        portfolio = run_comparison("B", "base", "0", "5", handoff_path=path)
    entry = build_entry_results(risk_free_override=rate, terminal_growth_override=growth)["scenarios"]["base"]["full"]
    dcf = portfolio["portfolios"]["DCF-implied"]
    return dict(risk_free=rate, growth=growth, cost_of_equity=equity, wacc=wacc, value=value, compound=compound,
                terminal_roic=valuation["terminal_roic"], pv_terminal=valuation["pv_terminal"],
                pv_explicit=valuation["pv_explicit"], terminal_fcff=valuation["terminal_fcff"],
                      cost_weight=dcf["direct"], portfolio_return=dcf["return"],
                      portfolio_volatility=dcf["volatility"], arithmetic=portfolio["arithmetic"],
                      hurdle=entry["hurdle"]["highest_cent"], optimizer_entry=entry["optimizer"]["highest_cent"],
                      mandates={key: item["mandate_pass"] for key, item in {
                          **portfolio["portfolios"], "core": portfolio["core"],
                          "equal": portfolio["equal"], "inverse_vol": portfolio["inverse_vol"],
                      }.items()})

if __name__ == "__main__":
    print(json.dumps(run_locked_record(), indent=2))
