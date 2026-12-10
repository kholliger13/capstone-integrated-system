import hashlib
import json
import re

import pandas as pd
import streamlit as st

from ai.genai_client import api_key
from ai.margin_evidence import LATEST, check_margin_evidence, frozen_question_inputs, load_replay
from corporate.COST_project1_revised import MODEL_ASSUMPTIONS
from corporate.decision_map import CACHE, input_hashes, map_reading
from corporate.entry_price import build_entry_results
from corporate.reverse_dcf import edition_b_reverse_dcf
from corporate.trigger_monitor import evaluate_triggers, monitor_defaults
from corporate.valuation_output import ROOT
from investment.decision_cushions import return_cushion
from investment.satellite import CAP, OBJECTIVE, TICKERS, run_comparison
from tools.analyst_words import analyst_sections
from tools.source_fingerprint import source_fingerprint

DATA = ROOT / "data"
QUALITY = DATA / "committee"


def read_evidence(name):
    path = QUALITY / name
    content = path.read_bytes()
    sidecar = json.loads((QUALITY / f"{name}.json").read_text())
    if hashlib.sha256(content).hexdigest() != sidecar["sha256"]:
        raise ValueError(f"Committee evidence checksum mismatch for {name}.")
    return content.decode(), sidecar["as_of"]


def price_label(boundary):
    if boundary["status"] != "solved":
        return boundary["status"]
    return f"${boundary['highest_cent']:,.2f}"


st.title("Committee")
for statement in (ROOT / "README.md").read_text().split("\n\n", 2)[:2]:
    st.caption(statement)
st.header("Decision question")
st.write("Should the committee add a 5% Costco satellite to the six-fund core, and should it approve, revise, defer or reject this system for decision use?")

st.header("Evidence summary")
try:
    portfolio = run_comparison("B", "base", "0", "5")
    values = portfolio["valuation"]
    entries = build_entry_results()
    b_reverse = edition_b_reverse_dcf()["endpoints"]
    quality, quality_date = read_evidence("COST_numbers.md")
    reverse, reverse_date = read_evidence("costco_project1_reverse_dcf.md")
    margin_level = re.search(r"\| 0 million \| ([\d.]+)%", reverse)
    if margin_level is None:
        raise ValueError("Edition A reverse-DCF margin is missing from the frozen report.")
    a_reverse_margin = float(margin_level.group(1))
    b_reverse_margin = b_reverse["0"]["solution"]
    actuals = json.loads((DATA / "edition_b" / "fy2026_actuals.json").read_text())
except (ValueError, OSError, KeyError) as error:
    st.error(str(error))
    st.stop()

decision = values["decision_date"]
price = values["price"]
risk_free = values["risk_free"]
dcf = portfolio["portfolios"]["DCF-implied"]
historical = portfolio["portfolios"]["Historical"]
base = values["scenarios"]["base"]["0"]["value_per_share"]
st.caption(
    f"Edition B decision {decision}. Yahoo Finance unadjusted close ${price:,.2f} USD/share "
    f"on {values['price_date']}. Values and compound returns come from the frozen valuation handoff."
)
st.table([
    {
        "Scenario": case.title(),
        "Value at allocation 0 (USD/share)": f"${endpoints['0']['value_per_share']:,.2f}",
        "Value at allocation 63 (USD/share)": f"${endpoints['63']['value_per_share']:,.2f}",
        "5-year compound return, allocation 0": f"{endpoints['0']['implied_annual_returns']['5']:.2%}",
        "5-year compound return, allocation 63": f"{endpoints['63']['implied_annual_returns']['5']:.2%}",
    }
    for case, endpoints in values["scenarios"].items()
])
st.caption(
    f"Portfolio as of {decision}, Edition B base, zero allocation, five-year DCF horizon. "
    f"Frozen Yahoo history supplies {portfolio['monthly_returns']} monthly returns through September 2026."
)
st.table([
    {"Return source": mode, "Direct COST": f"{row['direct']:.2%}",
     "Annual portfolio volatility": f"{row['volatility']:.4%}"}
    for mode, row in portfolio["portfolios"].items()
])
st.table([{
    "Portfolio": "Recommended portfolio (DCF-implied, 0% direct COST)",
    **{ticker: f"{dcf['weights'][ticker]:.2%}" for ticker in TICKERS},
    "Annual return": f"{dcf['return']:.4%}",
    "Annual volatility": f"{dcf['volatility']:.4%}",
    "Mandate": "Pass" if dcf["mandate_pass"] else "Fail",
}])
surplus, cut = return_cushion(dcf)
st.caption(
    f"Return cushion above the {OBJECTIVE:.0%} objective: {100 * surplus:.4f} percentage points. "
    f"A uniform cut greater than the {100 * cut:.4f}-percentage-point boundary puts "
    "the fixed mix below the objective. The displayed boundary is rounded."
)
st.write(f"Annual volatility difference, Historical minus DCF-implied: {100 * (historical['volatility'] - dcf['volatility']):+.4f} percentage points.")
st.caption(
    f"Entry-price solver as of {decision}. USD/share, allocation 0, five-year horizon. "
    f"The simplified comparison holds WACC at the frozen Edition B market-price value of {entries['market_wacc']:.6%}."
)
st.table([
    {"Scenario": case.title(),
     "8% hurdle, full loop": price_label(row["full"]["hurdle"]),
     "8% hurdle, fixed WACC": price_label(row["fixed"]["hurdle"]),
     "5% optimizer entry, full loop": price_label(row["full"]["optimizer"]),
     "5% optimizer entry, fixed WACC": price_label(row["fixed"]["optimizer"])}
    for case, row in entries["scenarios"].items()
])

st.header("Quality vs price")
checks = quality.split("## Buffett panel checks\n", 1)[1].split("\n## ", 1)[0]
left, right = st.columns(2)
with left:
    st.subheader("Buffett checks")
    st.markdown(checks.strip())
    st.caption(f"Frozen Project 2 COST_numbers.md report dated {quality_date}, covering FY2022–FY2026. The report postdates the decision. Its underlying filing dates are recorded in the source table.")
with right:
    st.subheader("Valuation gap")
    st.write(f"Edition B base value at zero allocation is ${base:,.2f} USD/share, or ${price - base:,.2f} below the {values['price_date']} close.")
    if b_reverse_margin is None:
        st.write("Edition B reverse DCF did not bracket the market price at zero allocation.")
    else:
        st.write(f"Edition B reverse DCF requires {b_reverse_margin:.4%} gross margin at zero allocation, versus the {MODEL_ASSUMPTIONS['gross_margin']:.4%} base assumption.")
    other_margin = b_reverse["63"]["solution"]
    if other_margin is None:
        st.write("The USD 63 million allocation did not bracket the market price.")
    else:
        st.write(f"The USD 63 million allocation requires {other_margin:.4%}.")
    st.caption(f"Edition B reverse DCF as of {decision}. Edition A comparison: {a_reverse_margin:.4f}% at zero allocation, Project 1 reverse-DCF report as of {reverse_date}.")

st.header("AI evidence check")
st.write("Does Costco management describe drivers that could move merchandise gross margin materially toward the Edition B reverse-DCF requirement?")
st.caption("Source: Costco FY2026 10-K Item 7, EDGAR accession 0000909832-26-000093, filed October 7, 2026.")
assessment = None
try:
    mdna_inputs = frozen_question_inputs()
    _, required, reported = mdna_inputs
    st.caption(f"FY2026 reported margin {reported:.4%} · Edition B required margin {required:.4%} at zero allocation.")
    if api_key() and st.button("Re-run live", key="margin_evidence_live"):
        try:
            check_margin_evidence(*mdna_inputs)
        except (ValueError, OSError, KeyError) as error:
            st.error(str(error))
    if LATEST.is_file():
        evidence = load_replay(*mdna_inputs)
        st.caption(f"Guarded replay · {evidence['model']} · {evidence['timestamp_utc']}")
        st.write(f"{evidence['agreement_count']} of {evidence['run_count']} runs agreed on the most common effective label.")
        for index, run in enumerate(evidence["runs"], 1):
            label = run["final_assessment"] or "insufficient_evidence (rejected run)"
            with st.expander(f"Run {index} · {label}", expanded=index == 1):
                for claim in run["claims"]:
                    st.text(f"{claim['verdict']} · {claim['direction']} · {claim['driver']}")
                    st.text(f"“{claim['quote']}”")
                    st.caption(claim["reason"])
                st.caption(run["reason"])
        assessment = evidence["final_assessment"]
        st.write(f"Guard verdict {evidence['status']} · Conservative final assessment {assessment}")
    else:
        st.info("No guarded replay is available.")
except (ValueError, OSError, KeyError) as error:
    st.error(str(error))
st.caption(
    "Decision rule: BASE is the decision scenario. A guarded supports_material_expansion finding "
    "also adds UPSIDE as a credible case. The AI does not change model inputs or values."
)
st.write("Decision scenario: BASE.")
if assessment == "supports_material_expansion":
    upside = values["scenarios"]["upside"]["0"]
    st.write(f"Additional credible case under the rule: UPSIDE, ${upside['value_per_share']:,.2f} USD/share at zero allocation.")

st.header("Trust scorecard")
st.caption("The Locked Changed-Input Record tests terminal growth. The supporting changed-input test covers DGS10.")

scorecard_file = DATA / "scorecard.json"
stale_message = "Scorecard is stale — rerun tools/build_scorecard.py"
try:
    scorecard = json.loads(scorecard_file.read_text())
    current = scorecard.get("source_sha256") == source_fingerprint()
except (OSError, ValueError):
    st.warning(stale_message)
else:
    if not current:
        st.warning(stale_message)
    elif scorecard["suite_passed"]:
        st.success(f"All {len(scorecard['tests'])} tests passed for the current code and inputs.")
    else:
        st.error("The current test suite has failures.")
    st.caption(f"Recorded run {scorecard['completed_at_utc']} · Tested commit {scorecard['git_commit'][:12]}")
    audit_report = ROOT / "docs" / "numbers-audit-report.md"
    if audit_report.is_file():
        audit_total = re.search(r"^\| \*\*Total\*\* \|.*\| ([\d.]+%) \|$", audit_report.read_text(), flags=re.M)
        if audit_total:
            st.caption(f"Latest numbers audit on record: {audit_total[1]} financial coverage.")
    for group in sorted({row["group"] for row in scorecard["tests"]}):
        group_rows = [row for row in scorecard["tests"] if row["group"] == group]
        with st.expander(f"{group.title()} · {len(group_rows)} tests"):
            st.table([{
                "Test": row["test"],
                "Result": row["status"].title() if current else f"Stale · recorded {row['status']}",
                "UTC": row["timestamp_utc"],
            } for row in group_rows])

st.header("What this system cannot establish")
holdings = portfolio["holdings"]
st.markdown(
    f"- Edition B carries over Edition A beta and ERP. It also reapplies the same operating assumptions to the new base year.\n"
    f"- Terminal value accounts for {entries['terminal_share']['base']:.2%} of modeled enterprise value "
    f"in the Edition B base case at zero allocation as of {decision}.\n"
    f"- The QQQ look-through uses holdings as of {holdings['as_of']}, filed {holdings['published']}. "
    "Actual holdings at the decision date remain unverified.\n"
    f"- Portfolio estimates use {portfolio['monthly_returns']} monthly returns through September 2026. "
    "Historical means and covariance describe that sample. Future returns and correlations are unknown.\n"
    "- The Buffett checks summarize filed financial ratios and cash flow. The persistence of those results and the durability of a moat remain unverified.\n"
    "- The 10-K evidence check verifies that quotes and numbers are real, not how much weight they deserve. Example: a verified 15 bp core-margin gain is small relative to the ~703 bp gap to the market-implied margin (see docs/ai-challenge-kayla.md)."
)

st.header("Reversal triggers")
income = actuals["income_statement"]
reported_margin = 100 * (income["sales"] - income["merchandise_costs"]) / income["sales"]
base_price_thresholds = entries["scenarios"]["base"]["full"]
base_hurdle = base_price_thresholds["hurdle"]
st.table([
    {"Signal": "COST price", "Current": f"${price:,.2f} USD/share on {values['price_date']}",
     "In my recommendation": (f"Review near {price_label(base_hurdle)}. Reconsider at or below "
                             f"{price_label(base_price_thresholds['optimizer'])} per share after a fresh run.")},
    {"Signal": "Reported merchandise gross margin",
     "Current": f"{reported_margin:.4f}% for FY2026 ended {actuals['fiscal_year_end']}",
     "In my recommendation": (f"New 10-K shows merchandise gross margin near {b_reverse_margin:.1%}"
                   if b_reverse_margin is not None else "Unavailable: Edition B reverse DCF was unbracketed")},
    {"Signal": f"{risk_free['series']} yield",
     "Current": f"{risk_free['value_percent']:.2f}% on {risk_free['observation_date']}, vintage {risk_free['vintage_date']}",
     "In my recommendation": f"Move greater than 1 pp from baseline, below {risk_free['value_percent'] - 1:.2f}% or above {risk_free['value_percent'] + 1:.2f}%"},
    {"Signal": "Total COST issuer exposure",
     "Current": f"{historical['total']:.4%} Historical and {dcf['total']:.4%} DCF-implied as of {decision}",
     "In my recommendation": f"Proposed direct plus QQQ exposure above {CAP:.0%}"},
])
st.caption("Sources are the Edition B entry solver, FY2026 10-K income statement, Edition B reverse DCF, ALFRED DGS10 vintage, and Portfolio issuer check.")

st.header("Decision Map")
try:
    decision_map = json.loads(CACHE.read_text())
    st.caption(f"Cache built {decision_map['built_at_utc']} · Edition B decision {decision_map['decision_date']}.")
    if decision_map["input_hashes"] != input_hashes():
        st.error("Decision Map is stale. Rebuild it with python tools/build_decision_map.py.")
    else:
        st.caption("Input and model hashes match the cache. AT CLOSE marks a cell selecting direct COST at the frozen quote.")
        columns = [f"{growth:.1%}" for growth in decision_map["growths"]]
        display, colors = [], []
        ceiling = decision_map["frozen_price"]
        for row in decision_map["rows"]:
            texts, styles = [], []
            for cell in row["cells"]:
                entry_price = cell.get("entry_price")
                if cell["status"] == "invalid":
                    text, color = "invalid: " + cell["reason"], "#f3e5e5"
                elif entry_price is None:
                    text, color = f"none ≤ ${ceiling:.2f}", "#e9edf2"
                else:
                    text = f"${entry_price:.2f}"
                    color = f"hsl(175, 53%, {96 - 44 * entry_price / ceiling:.0f}%)"
                if cell.get("cost_weight") == CAP:
                    text += " · AT CLOSE"
                    color = "#73cbb0"
                texts.append(text)
                styles.append(f"background-color: {color}; color: #10251e")
            display.append(texts)
            colors.append(styles)
        margins = [row["label"] for row in decision_map["rows"]]
        grid = pd.DataFrame(display, index=margins, columns=columns)
        grid.index.name = "Merchandise gross margin"
        grid.columns.name = "Terminal growth"
        styling = pd.DataFrame(colors, index=margins, columns=columns)
        st.table(grid.style.apply(lambda _: styling, axis=None))
        st.write(map_reading(decision_map))
        st.caption("A cell marked AT CLOSE with no bracket stays eligible at the scan ceiling. The exact entry boundary is outside the tested interval.")
except (ValueError, OSError, KeyError) as error:
    st.error(f"Decision Map unavailable: {error}")

st.header("Trigger monitor")
st.caption("Counterfactual Edition B inputs. The exposure trigger screens the frozen allocation under the entered QQQ weight. The optimizer then applies the issuer cap to the new mix.")
default_price, default_rate, default_margin, default_qqq = monitor_defaults()
margin_key = "trigger_margin_percent"
if margin_key not in st.session_state:
    st.session_state[margin_key] = default_margin * 100
base_preset, reported_preset = st.columns(2)
base_preset.button(f"Model base ({default_margin:.4%})",
                   on_click=st.session_state.__setitem__, args=(margin_key, default_margin * 100))
reported_preset.button(f"Reported FY2026 ({reported_margin:.4f}%)",
                       on_click=st.session_state.__setitem__, args=(margin_key, reported_margin))
with st.form("trigger_monitor"):
    price_in = st.number_input("COST price (USD/share)", value=default_price, format="%.2f")
    rate_in = st.number_input("DGS10 (%)", value=default_rate * 100, format="%.4f")
    margin_in = st.number_input("Merchandise gross margin from new 10-K (%)", key=margin_key, format="%.4f")
    qqq_in = st.number_input("COST weight in QQQ (%)", value=default_qqq * 100, format="%.6f")
    evaluate_monitor = st.form_submit_button("Evaluate")
if evaluate_monitor:
    try:
        outcome = evaluate_triggers(price_in, rate_in / 100, margin_in / 100, qqq_in / 100)
    except (ValueError, OSError, KeyError) as error:
        st.error(f"Trigger monitor: {error}")
    else:
        st.table([{"Trigger": row["signal"], "Threshold": row["threshold"], "New value": row["value"],
                   "Status": "FIRED" if row["fired"] else "NOT FIRED"} for row in outcome["signals"]])
        st.write(f"Direct COST {outcome['cost_weight']:.0%} · Total COST {outcome['scenario_exposure']:.4%} · "
                 f"Five-year compound implied return {outcome['compound_return']:.2%}.")
        monitor_entry = outcome["entry_price"]
        st.write(f"Optimizer entry price: ${monitor_entry:,.2f}" if monitor_entry is not None
                 else f"Optimizer entry boundary: none ≤ ${outcome['ceiling']:,.2f} in the scan.")
        st.write("Decision changes: " + ("yes" if outcome["decision_changes"] else "no") + " (direct COST weight).")

st.header("My recommendation")
words = analyst_sections(ROOT)
st.info("**My recommendation**\n\n" + words[4].replace("$", r"\$"))
st.subheader("System verdict")
st.info("**My system verdict**\n\n" + words[5].replace("$", r"\$"))
