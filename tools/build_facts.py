"""Project existing capstone outputs into a frozen, unit-tagged chat fact set."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from ai.margin_evidence import frozen_question_inputs, load_replay
from tools.analyst_words import SOURCE, analyst_sections
from corporate.entry_price import build_entry_results
from corporate.reverse_dcf import edition_b_reverse_dcf
from investment.decision_cushions import decision_cushions
from investment.satellite import CAP, OBJECTIVE, RESERVE_MIN, run_comparison
from tools.run_locked_record import run_locked_record
from tools.run_locked_record_2 import run_locked_record_2

OUTPUT = ROOT / "data/chat/facts.json"


def read(path):
    return json.loads((ROOT / path).read_text())


def value(label, displayed, unit):
    return {"label": label, "value": str(displayed), "unit": unit}


def percent(label, number, decimals=4):
    return value(label, f"{number:.{decimals}%}".rstrip("%"), "%")


def price(label, number):
    return value(label, f"{number:.2f}", "USD/share")


def build_facts():
    facts = []

    def fact(id_, statement, values, file, date):
        facts.append(dict(id=id_, statement=statement, values=values, source_file=file, as_of=date))

    valuation_file = "data/handoff/valuation_output.json"
    editions = read(valuation_file)["editions"]
    entry = build_entry_results()
    decision = entry["decision_date"]
    for edition, v in editions.items():
        prefix = f"valuation_{edition.lower()}"
        fact(prefix, f"Edition {edition} reference price, financing rates and decision date.",
             [price("close", v["price"]), value("price date", v["price_date"], "date"),
              percent("WACC", v["wacc"], 6), percent("cost of equity", v["cost_of_equity"], 6),
              value("DGS10 yield", v["risk_free"]["value_percent"], "%")], valuation_file, v["decision_date"])
        for scenario, endpoints in v["scenarios"].items():
            recorded = []
            for allocation, endpoint in endpoints.items():
                recorded.extend([
                    value("lease-interest allocation", allocation, "USD millions"),
                    price(f"intrinsic value at allocation {allocation}", endpoint["value_per_share"]),
                ])
                recorded.extend(percent(f"{horizon}-year compound return at allocation {allocation}", rate)
                                for horizon, rate in endpoint["implied_annual_returns"].items())
            recorded.extend(value("convergence horizon", year, "years") for year in (3, 5, 10))
            fact(f"{prefix}_{scenario}", f"Edition {edition} {scenario} continuity DCF and compound implied returns.",
                 recorded, valuation_file, v["decision_date"])

    portfolio = run_comparison("B", "base", "0", "5")
    fact("cost_return_sources", "Edition B base COST return inputs use the same historical portfolio window. Only expected COST return changes between modes.",
         [percent("Historical annual arithmetic return", portfolio["historical"]),
          percent("DCF-implied annual compound return", portfolio["compound"]),
          percent("COST annualized volatility", portfolio["volatility"]),
          percent("DCF-implied annual arithmetic return", portfolio["arithmetic"]),
          value("lease-interest allocation", 0, "USD millions"), value("convergence horizon", 5, "years")],
         "docs/contradiction-test.md", decision)
    for mode, row in portfolio["portfolios"].items():
        fact("portfolio_historical" if mode == "Historical" else "portfolio_dcf",
             f"Edition B base {mode} minimum-volatility portfolio. The engine compares feasible mixes under the same mandate.",
             [percent("direct COST", row["direct"], 2), percent("indirect COST", row["indirect"]),
              percent("total COST", row["total"]), percent("portfolio annual arithmetic return", row["return"]),
              percent("portfolio annualized volatility", row["volatility"])],
             "docs/contradiction-test.md", decision)
    fact("portfolio_rules", "The portfolio minimum-volatility grid applies the objective, reserve floor and COST issuer cap. Full direct COST implies zero QQQ weight.",
         [percent("portfolio arithmetic return objective", OBJECTIVE, 0), percent("LQD plus TLT floor", RESERVE_MIN, 0),
          percent("direct and QQQ-mediated COST cap", CAP, 0),
          value("capped grid mixes per mode", portfolio["mixes_tested"]["Historical"], "count")],
         "docs/interface-audit.md", decision)
    for case, modes in entry["scenarios"].items():
        for kind, fact_id, meaning, condition in (
            ("hurdle", "hurdle_price_8pct_compound",
             "The continuous hurdle is the price at which the five-year implied compound return equals 8%. The reported price is the highest passing cent.",
             percent("compound return objective", OBJECTIVE, 0)),
            ("optimizer", "optimizer_entry_price_5pct",
             "This is the highest price at which the optimizer selects 5% direct COST under the portfolio mandate, including QQQ look-through.",
             percent("optimizer direct COST weight", CAP, 0)),
        ):
            fact(f"{fact_id}_{case}", f"Edition B {case} scenario. {meaning}",
                 [price(f"{method} cent threshold", result[kind]["highest_cent"])
                  for method, result in modes.items() if result[kind]["status"] == "solved"]
                 + [condition, value("lease-interest allocation", 0, "USD millions"),
                    value("convergence horizon", 5, "years")], "docs/entry-price.md", decision)

    reverse_a_path = "data/committee/costco_project1_reverse_dcf.md"
    legacy = (ROOT / reverse_a_path).read_text()
    legacy_values = re.findall(r"\| (0|63) million \| ([\d.]+)%", legacy)
    if len(legacy_values) != 2:
        raise ValueError("Edition A reverse DCF endpoints are missing.")
    fact("reverse_a", "Project 1 Edition A required merchandise gross margin for each allocation.",
         [value(f"required margin at allocation {allocation}", margin, "%") for allocation, margin in legacy_values],
         reverse_a_path, editions["A"]["decision_date"])
    reverse = edition_b_reverse_dcf()["endpoints"]
    text, required, reported = frozen_question_inputs()
    fact("reverse_b", "Edition B reverse DCF holds the operating assumptions and market-price WACC fixed and solves the required merchandise gross margin.",
         [percent(f"required gross margin at allocation {allocation}", row["solution"])
          for allocation, row in reverse.items() if row["status"] == "solved"]
         + [percent("reported FY2026 merchandise gross margin", reported),
            price("matched close", editions["B"]["price"])], "docs/reverse-dcf-edition-b.md", decision)

    evidence = load_replay(text, required, reported)
    fact("evidence_assessment", "The conservative guarded label is " + evidence["final_assessment"] + ". BASE is the decision scenario. UPSIDE is also credible only when the guarded label supports material expansion.",
         [value("runs on most common effective label", evidence["agreement_count"], "count"),
          value("evidence runs", evidence["run_count"], "count")],
         "data/ai_runs/margin_evidence_latest.json", evidence["timestamp_utc"][:10])
    seen = set()
    letters = iter("abcdefghijklmnopqrstuvwxyz")
    for run in evidence["runs"]:
        for claim in run["claims"]:
            quote = claim["quote"]
            if claim["verdict"] != "PASS" or quote in seen:
                continue
            seen.add(quote)
            fact(f"evidence_driver_{next(letters)}", f"Verified Item 7 quote. {quote}",
                 [value("verified Item 7 wording", quote, "source text"),
                  value("SEC filing form", "10-K", "document"), value("SEC item number", 7, "number"),
                  value("filing fiscal year", 2026, "number")],
                 "data/edition_b/mdna_fy2026.txt", "2026-10-07")

    holdings = portfolio["holdings"]
    fact("limits_assumptions", "Beta and ERP are carried over from Edition A. Edition B operating assumptions were carried over. Terminal value is a large part of the modeled enterprise value. The system cannot establish whether these assumptions will hold.",
         [percent("base terminal share of enterprise value", entry["terminal_share"]["base"], 2)],
         "pages/3_Committee.py", decision)
    fact("limits_history", "Historical means and correlations describe the sample. They cannot establish future returns or the exact QQQ holding at the decision date.",
         [value("monthly return observations", portfolio["monthly_returns"], "count"),
          value("QQQ holdings snapshot", holdings["as_of"], "date"),
          value("QQQ filing date", holdings["published"], "date"),
          value("COST weight in QQQ", holdings["percentage_of_net_assets"], "%")],
         "docs/interface-audit.md", decision)
    fact("limits_quality", "The Buffett checks summarize the reported financial ratios and cash flows. They cannot establish a durable moat.",
         [], "data/committee/COST_numbers.md", "2026-11-03")
    fact("limits_evidence_weight",
         "The 10-K evidence check verifies that quotes and numbers are real, not how much weight they deserve. Example: a verified 15 bp core-margin gain is small relative to the ~703 bp gap to the market-implied margin (see docs/ai-challenge-kayla.md).",
         [value("verified core-margin gain", 15, "bps"),
          value("market-implied margin gap, rounded", round((required-reported)*10000), "bps")],
         "docs/ai-challenge-kayla.md", decision)
    fact("trigger_price", "Candidate trigger: closing price at or below the Edition B base compound hurdle.",
         [price("frozen comparison price", editions["B"]["price"]),
          price("base hurdle", entry["scenarios"]["base"]["full"]["hurdle"]["highest_cent"])],
         "docs/entry-price.md", decision)
    fact("trigger_margin", "Candidate trigger: reported merchandise gross margin in a new 10-K at or above the zero-allocation Edition B reverse-DCF margin.",
         [percent("reported FY2026 margin", reported), percent("required margin", required)],
         "docs/reverse-dcf-edition-b.md", decision)
    fact("trigger_rate", "Candidate trigger: DGS10 moves by more than one percentage point from the Edition B rate.",
         [value("baseline DGS10", editions["B"]["risk_free"]["value_percent"], "%"),
          value("absolute change threshold", 1, "pp")], "pages/3_Committee.py", decision)
    fact("trigger_cap", "Candidate trigger: proposed direct plus QQQ-mediated COST exposure exceeds the issuer cap.",
         [percent("Historical current total", portfolio["portfolios"]["Historical"]["total"]),
          percent("DCF-implied current total", portfolio["portfolios"]["DCF-implied"]["total"]),
          percent("cap", CAP, 0)], "pages/3_Committee.py", decision)
    fact("interface_contract", "The portfolio consumes the valuation JSON. Valuation uses unadjusted close and the portfolio uses adjusted monthly closes. Historic monthly arithmetic means are annualized, and the DCF compound return receives a variance adjustment. Percent and dollars per share are distinct units.",
         [], "docs/interface-audit.md", decision)
    for id_, label, input_key, source_file, result in (
        ("locked_record", "Submitted Locked Changed-Input Record: terminal-growth stress.",
         "growth", "docs/locked-record-2.md", run_locked_record_2()),
        ("supporting_dgs10_test", "Supporting changed-input test: DGS10 stress.",
         "risk_free", "docs/locked-record.md", run_locked_record()),
    ):
        before, stress = result["before"], result["stress"]
        fact(id_, label + " The DCF-implied mandate verdict stayed Pass.",
             [percent("original input", before[input_key], 2), percent("stressed input", stress[input_key], 2),
              price("stressed base value", stress["value"]), percent("stressed five-year compound return", stress["compound"]),
              percent("direct COST weight", stress["cost_weight"], 2),
              price("stressed hurdle price", stress["hurdle"]), price("stressed optimizer entry", stress["optimizer_entry"])],
             source_file, decision)
    score = read("data/scorecard.json")
    fact("test_record", "The recorded capstone suite ran against its frozen source fingerprint. This fact describes the archived run on its stated date.",
         [value("recorded test results", len(score["tests"]), "count"),
          value("archived suite status", "passed" if score["suite_passed"] else "failed", "label")],
         "data/scorecard.json", score["completed_at_utc"][:10])
    cushions = decision_cushions(portfolio["portfolios"], entry, read("data/decision_map.json"))
    for mode, (surplus, cut) in cushions["returns"].items():
        fact("decision_cushion_" + mode.lower().replace("-", "_"),
             f"For the fixed {mode} mix, the uniform cut shown brings the estimated return to the objective. A larger cut fails the return objective.",
             [value("annual return cushion", f"{surplus * 100:.4f}", "pp"),
              value("uniform annual return cut at equality", f"{cut * 100:.4f}", "pp")],
             "docs/decision-cushions.md", decision)
    fact("decision_cushion_cost_price", "The price declines are measured from the frozen close to the distinct compound hurdle and optimizer entry price.",
         [percent(f"decline to {label}", decline, 2)
          for label, (_, decline) in cushions["prices"].items()],
         "docs/decision-cushions.md", decision)
    fact("decision_cushion_map", "The listed margin and growth combination is the only tested cell where the frozen-price optimizer selects direct COST.",
         [item for margin, growth in cushions["entry_cells"]
          for item in (percent("merchandise gross margin", margin, 1), percent("terminal growth", growth, 1))],
         "docs/decision-cushions.md", decision)
    words = analyst_sections(ROOT)
    fact("kayla_recommendation", "Analyst recommendation, verbatim: " + words[4], [], SOURCE, "2026-12-07")
    fact("kayla_system_verdict", "Analyst system verdict, verbatim: " + words[5], [], SOURCE, "2026-12-07")
    return {"facts": facts}


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(build_facts(), ensure_ascii=False, indent=2) + "\n")
