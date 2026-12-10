"""Adapt Project 2's citation audit and mutation self-test for the capstone."""
import argparse
import json
import re
import sys
from collections import Counter
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from corporate import COST_project1_revised as model
from corporate.edition_b import load_edition_b
from corporate.entry_price import LOWER_PRICE, SCAN_STEP, build_entry_results
from corporate.reverse_dcf import edition_b_reverse_dcf
from investment.decision_cushions import decision_cushions
from investment.satellite import CAP, OBJECTIVE, RESERVE_MIN, run_comparison
from tools.attribution_a_to_b import DRIVERS, attribute
from tools.run_locked_record import run_locked_record
from tools.run_locked_record_2 import run_locked_record_2

from tools.audit_coverage import (
    CLASSES, FIGURE, HUMAN, classify, counts_for, coverage, lookup_outputs, number, quote_normalize,
)

LOCKED = {"Cost of equity": ("cost_of_equity", 100), "WACC": ("wacc", 100),
          "Base value per share (alloc 0)": ("value", 1), "5-yr implied return, base": ("compound", 100),
          "COST weight, DCF-implied mode": ("cost_weight", 100), "Base hurdle price (8%)": ("hurdle", 1),
          "Base optimizer entry price": ("optimizer_entry", 1)}


def normalized(token):
    return Decimal(token.replace("−", "-").replace("$", "").replace(",", "").replace("+-", "-"))


@lru_cache(maxsize=None)
def portfolio(edition, case, allocation):
    return run_comparison(edition, case, allocation, "5")


def read_json(path):
    return json.loads((ROOT / path).read_text())


def forecast_rows():
    case = model.SCENARIOS["base"]
    forecast = model.project(**case)[0]
    flow = model.dcf(terminal_method="continuity", **case)["explicit_cashflows"][0]
    actuals = read_json("data/edition_b/fy2026_actuals.json")
    _, _, config = load_edition_b()
    income, cash = actuals["income_statement"], actuals["cash_flow_statement"]
    tax = model.MODEL_ASSUMPTIONS["tax"]
    sales = income["sales"]
    delta_wc = model.working_capital(config.model_base) - model.working_capital(model.MODEL_BASE)
    actual_fcff = (income["ebit"] * (1-tax) + cash["da"] - cash["cash_capex"]
                   - actuals["leases"]["additions"] - delta_wc
                   - model.VALUATION["operating_cash_ratio"] * (sales - model.MODEL_BASE["sales"]))
    pairs = {
        "Net sales": (forecast["sales"], sales),
        "Membership fees": (forecast["fees"], income["fees"]),
        "Gross margin / net sales": (100 * model.MODEL_ASSUMPTIONS["gross_margin"], 100 * (sales - income["merchandise_costs"]) / sales),
        "SG&A / net sales": (100 * model.MODEL_ASSUMPTIONS["sga_ratio"], 100 * income["sga"] / sales),
        "EBIT": (forecast["ebit"], income["ebit"]),
        "Net income": (forecast["net_income"], income["net_income"]),
        "Cash capex": (forecast["capex"], cash["cash_capex"]),
        "Full-year FCFF (calculated)": (flow["full_year_fcff"], actual_fcff),
    }
    return {label: [a, b, a-b, 100*(a-b)/b] for label,(a,b) in pairs.items()}


def references():
    locked = run_locked_record()
    locked_2 = run_locked_record_2()
    attribution = attribute()
    entry = build_entry_results()
    reverse = edition_b_reverse_dcf()["endpoints"]
    mappings = {}

    def row(file, anchor, values):
        mappings.setdefault(file, {})[anchor] = values

    for label, (key, scale) in LOCKED.items():
        row("locked-record.md", (label,), {1: [locked["before"][key]*scale], 3: [locked["stress"][key]*scale]})
        row("locked-record-prediction.md", (label,), {1: [locked["before"][key]*scale]})

    labels_2 = ("Cost of equity", "WACC", "Base value per share, allocation 0",
                "Five-year implied return, base", "Direct COST weight, DCF-implied mode",
                "Base hurdle price, 8% compound", "Base optimizer entry price")
    for label, (key, scale) in zip(labels_2, LOCKED.values(), strict=True):
        row("locked-record-2.md", (label,), {
            1: [locked_2["before"][key] * scale], 3: [locked_2["stress"][key] * scale],
        })
        row("locked-record-2-prediction.md", (label,), {1: [locked_2["before"][key] * scale]})

    labels = ("Risk-free rate", "Share price", "FY2026 base-year roll-forward", "Valuation timing")
    for label, driver in zip(labels, DRIVERS, strict=True):
        data = attribution["parts"][driver]
        row("driver-attribution-a-to-b.md", (label,), {1: [data["value"]], 2: [100*data["compound"]]})
    row("driver-attribution-a-to-b.md", ("**Total**",), {
        1: [attribution["after"]["value"] - attribution["before"]["value"]],
        2: [100*(attribution["after"]["compound"] - attribution["before"]["compound"])],
    })
    for item in attribution["orders"]:
        row("driver-attribution-a-to-b.md", (" → ".join(item["order"]),), {
            index: [item["marginals"][key]["value"], 100*item["marginals"][key]["compound"]]
            for index, key in enumerate(DRIVERS, 1)
        })

    for scenario, methods in entry["scenarios"].items():
        full, fixed = methods["full"], methods["fixed"]
        values = []
        for name in ("hurdle", "optimizer"):
            a, b = full[name]["highest_cent"], fixed[name]["highest_cent"]
            values.extend((a, b, a-b))
        row("entry-price.md", (scenario.title(),), {i: [x] for i, x in enumerate(values, 1)})
        for method, output in methods.items():
            h, o = output["hurdle"], output["optimizer"]
            row("entry-price.md", (scenario.title(), method), {
                2: h["scan_bracket"], 3: o["scan_bracket"], 4: [h["root"]],
                5: [100*h["above_cent"]], 6: [100*o["at_cent"], 100*o["above_cent"]],
            })
    for horizon, result in entry["sensitivity"]["horizons"].items():
        row("entry-price.md", (f"{horizon} years",), {1: [result["highest_cent"]]})
    for label, data in entry["sensitivity"]["fixed_wacc"].items():
        row("entry-price.md", (label,), {0: [1 if label.startswith("+") else -1]} if label != "Edition B" else {})
        mappings["entry-price.md"][(label,)].update({1: [100*data["wacc"]], 2: [data["hurdle"]["highest_cent"]]})

    for allocation, result in reverse.items():
        row("reverse-dcf-edition-b.md", (allocation,), {
            1: [result["lower_price"]], 2: [result["upper_price"]], 3: [100*result["solution"]],
            4: [result["margin_change_percentage_points"]], 5: [result["matched_price"]],
        })
    for label, values in forecast_rows().items():
        row("edition-a-vs-fy2026-actuals.md", (label,), {i: [x] for i, x in enumerate(values, 1)})

    for edition in ("A", "B"):
        for case in ("downside", "base", "upside"):
            for allocation in ("0", "63"):
                for mode, p in portfolio(edition, case, allocation)["portfolios"].items():
                    row("contradiction-test.md", (mode, edition, case, allocation),
                        {4: [100*p["direct"]], 5: [100*p["return"]], 6: [100*p["volatility"]]})
    evidence = "evidence-graph.md"
    for scenario, endpoints in read_json("data/handoff/valuation_output.json")["editions"]["B"]["scenarios"].items():
        row(evidence, (f"{scenario.title()} value *",),
            {0: [item["value_per_share"] for item in endpoints.values()]})
        row(evidence, (f"{scenario.title()} compound return *",),
            {0: [100 * item["implied_annual_returns"]["5"] for item in endpoints.values()]})
        full = entry["scenarios"][scenario]["full"]
        row(evidence, (f"{scenario.title()} hurdle *",),
            {0: [full["hurdle"]["highest_cent"], full["optimizer"]["highest_cent"]]})
    evidence_portfolios = portfolio("B", "base", "0")["portfolios"]
    row(evidence, ("Historical mode selects *",), {0: [100 * evidence_portfolios["Historical"]["direct"]]})
    dcf = evidence_portfolios["DCF-implied"]
    row(evidence, ("DCF-implied mode selects *",), {0: [100 * dcf["direct"], 100 * dcf["indirect"]]})
    row(evidence, ("Required margin *",), {0: [100 * item["solution"] for item in reverse.values()]})
    row(evidence, ("DGS10 stress raised base value *",),
        {0: [locked["stress"]["value"], 100 * locked["stress"]["cost_weight"]],
         4: [100 * locked["before"]["risk_free"], 100 * locked["stress"]["risk_free"]]})
    row(evidence, ("Terminal-growth stress lowered base value *",),
        {0: [locked_2["stress"]["value"], 100 * locked_2["stress"]["cost_weight"]],
         4: [100 * locked_2["before"]["growth"], 100 * locked_2["stress"]["growth"]]})
    lookup = lookup_outputs(ROOT, locked, locked_2, attribution, entry, reverse,
                            [portfolio(edition, case, allocation) for edition in ("A", "B")
                             for case in ("downside", "base", "upside") for allocation in ("0", "63")])
    memo = "decision-memo.md"
    for case, endpoints in read_json("data/handoff/valuation_output.json")["editions"]["B"]["scenarios"].items():
        valuation = endpoints["0"]
        row(memo, (case.title(),), {
            1: [valuation["value_per_share"]], 2: [100 * valuation["implied_annual_returns"]["5"]],
        })
    historical = evidence_portfolios["Historical"]
    lookup.add("pp", 100 * (dcf["volatility"] - historical["volatility"]))
    lookup.add("%", 100 * (CAP - dcf["indirect"]))
    lookup.add("USD", abs(locked_2["stress"]["value"] - locked_2["before"]["value"]))
    grid = read_json("data/decision_map.json")
    chat_eval = read_json("data/chat/eval_results.json")
    row("rubric-map.md", ("Chatbot evaluation",), {
        1: [len(chat_eval["live"]), len(chat_eval["v2"]["offline"])],
    })
    row("rubric-map.md", ("Decision Map",), {1: [sum(len(item["cells"]) for item in grid["rows"])]})
    cushions = decision_cushions(evidence_portfolios, entry, grid)
    for mode, (surplus, cut) in cushions["returns"].items():
        row("decision-cushions.md", (mode,), {
            1: [100 * evidence_portfolios[mode]["return"]], 2: [100 * OBJECTIVE],
            3: [100 * surplus], 4: [100 * cut],
        })
        lookup.add("pp", 100 * surplus, 100 * cut)
    for key, label in (("hurdle", "Compound return hurdle"), ("optimizer", "Optimizer entry price")):
        price, decline = cushions["prices"][key]
        row("decision-cushions.md", (label,), {1: [price], 2: [100 * decline]})
    for margin_row in grid["rows"]:
        for growth, cell in zip(grid["growths"], margin_row["cells"], strict=True):
            if cell.get("cost_weight") == CAP:
                lookup.add("%", 100 * margin_row["margin"], 100 * growth)
    validation = "validation-and-ai-use.md"
    counts = Counter((test["group"], test["status"]) for test in read_json("data/scorecard.json")["tests"])
    for group in {group for group, _ in counts}:
        row(validation, (group,), {1: [counts[group, "pass"]], 2: [counts[group, "fail"]]})
    outcomes = read_json("data/chat/eval_results.json")
    baseline, current = (Counter(item["outcome"] for item in payload["live"])
                         for payload in (outcomes, outcomes["v2"]))
    for label, outcome in (
        ("Correct", "CORRECT"),
        ("Correctly refused or not covered", "CORRECTLY REFUSED/NOT COVERED"),
        ("Correctly blocked", "CORRECTLY BLOCKED"),
        ("Wrongly blocked", "WRONGLY BLOCKED"),
        ("Needs human review", "NEEDS HUMAN REVIEW"),
    ):
        row(validation, (label,), {1: [baseline[outcome]],
                                   2: [current[outcome]]})
    lookup.add("%", 100*OBJECTIVE, 100*CAP, 100*RESERVE_MIN, 100*model.MODEL_ASSUMPTIONS["tax"],
               100*model.VALUATION["operating_cash_ratio"], 100*model.VALUATION["terminal_roic"])
    lookup.add("USD", LOWER_PRICE, SCAN_STEP)
    for label, values in forecast_rows().items():
        unit = "%" if " / " in label else "USD"
        lookup.add(unit, *values[:2])
        lookup.add("pp" if unit == "%" else "USD", values[2])
        lookup.add("%", values[3])
    # Frozen Edition A regression input, separate from the point-in-time gate.
    as_built_rate = 0.0413
    as_built_wacc = model.calculate_wacc(risk_free_override=as_built_rate)
    lookup.add("%", 100 * as_built_rate, 100 * as_built_wacc)
    for case, result in model.run_scenarios(wacc=as_built_wacc).items():
        values = [item["valuation"]["per_share"] for item in result["allocation_endpoints"].values()]
        lookup.add("USD", *values)
        frozen = read_json("data/handoff/valuation_output.json")["editions"]["A"]["scenarios"][case]
        row("reuse-and-repairs.md", (f"{case.title()} continuity value (USD/share)",),
            {1: values, 2: [item["value_per_share"] for item in frozen.values()]})
    b_date, _, b_config = load_edition_b()
    lookup.add("plain", (model.EDITION_A_DATE - model.EDITION_A_CONFIG.base_date).days,
               (b_date - b_config.base_date).days,
               (model.fiscal_year_end(b_date.year + 1) - b_config.base_date).days,
               run_comparison("B", "base", "0", "5", window=36)["monthly_returns"],
               len(attribution["orders"]) // 2)
    lookup.add("plain", locked_2["stress"]["growth"])
    lookup.add("pp", 100 * (locked_2["before"]["growth"] - locked_2["stress"]["growth"]))
    lookup.add("plain", read_json("data/edition_b/fy2026_actuals.json")["leases"]["reported_finance_interest"])
    return mappings, lookup


def check_transcript_corrections(root, test_count, dcf_volatility):
    """Check the corrected values against the run shown and the frozen portfolio."""
    historical_traced, historical_untraced = 863, 58  # Video 2 live review at 59083d9
    historical_coverage = 100 * historical_traced / (historical_traced + historical_untraced)
    checks = {
        1: [(r"was \[not\] independent", None)],
        2: [(r"all \[(\d+)\] tests succeeded", test_count),
            (r"\[([\d.]+)%\] coverage", historical_coverage)],
        3: [(r"correct figure is ([\d.]+)%\]", 100 * dcf_volatility),
            (r"passes \[(\d+)\] tests", test_count)],
    }
    failures = []
    for video, assertions in checks.items():
        path = root / "docs" / f"transcript-video-{video}.txt"
        if not path.is_file():
            failures.append(f"{path.name}: missing transcript.")
            continue
        text = path.read_text()
        for pattern, expected in assertions:
            match = re.search(pattern, text)
            if not match or (expected is not None and not equal_at_precision(match[1], expected)):
                failures.append(f"{path.name}: bracketed correction failed check {pattern!r}; expected {expected}.")
    return failures


def equal_at_precision(cited, expected):
    amount = number(cited)
    return amount == Decimal(str(expected)).quantize(Decimal(1).scaleb(amount.as_tuple().exponent))


def audit_file(path, rows, lookup, source_text="", *, display=None):
    name = display or path.name
    seen = set()
    records, failures = [], []
    block = False
    for line_number, raw in enumerate(path.read_text().splitlines(), 1):
        if raw.lstrip().startswith("```"):
            block = not block
            continue
        line = re.sub(r"\]\([^)]*\)|https?://\S+", "", raw)
        cells = [s.strip() for s in line.strip().strip("|").split("|")] if line.lstrip().startswith("|") else [line]
        key = next((key for key in sorted(rows, key=len, reverse=True)
                    if len(cells) >= len(key) and all(
                        cell.startswith(anchor[:-1]) if anchor.endswith("*") else cell == anchor
                        for cell, anchor in zip(cells, key)
                    )), None)
        if key:
            seen.add(key)
        for idx, cell in enumerate(cells):
            matches = list(FIGURE.finditer(cell))
            expected = rows[key].get(idx) if key else None
            fixed = expected is not None and not block and not raw.lstrip().startswith(">") and name not in HUMAN
            if fixed and len(matches) != len(expected):
                failures.append(f"{name}:{line_number} {key}: invalid figure count in column {idx+1}.")
            for position, match in enumerate(matches):
                token = match.group()
                if fixed:
                    correct = position < len(expected) and equal_at_precision(token, expected[position])
                    group = "TRACED" if correct else "FAIL"
                    reason = "Exact contextual output check" if correct else f"Contextual mismatch: expected {expected}"
                    if not correct:
                        failures.append(f"{name}:{line_number} {key}: cited {token}, expected {expected}.")
                else:
                    group, reason = classify(name, raw, cell, match, lookup, source_text, block)
                records.append({"file": name, "line": line_number, "figure": token,
                                "class": group, "reason": reason, "text": raw.strip()})
    if name not in HUMAN:
        failures.extend(f"{name}: missing cited row {key}" for key in rows.keys() - seen)
    return records, failures


def write_report(records, by_file):
    totals = counts_for(records)
    lines = ["# Numbers audit report", "",
             "Coverage is traced ÷ (traced + untraced) for financial figures. Exact contextual checks fail on mismatches. Unit and display-rounding lookups establish numeric provenance and can match more than one context. Human-authored figures, exact source quotations and non-financial metadata are outside the coverage denominator. The baseline was 501 checked and 422 untraced (54.3% under the earlier classification).", "",
             "| File | Traced | Source-quoted | Human-authored | Non-financial | Untraced | Coverage |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for name, counts in [("**Total**", totals), *by_file.items()]:
        rate = coverage(counts)
        label = f"{rate:.1f}%" if rate is not None else "—"
        lines.append("| " + " | ".join([name, *(str(counts[key]) for key in CLASSES), label]) + " |")
    lines.extend(["", "## Remaining untraced figures", "",
                  "These figures have no compatible frozen or recomputed value under the audit's unit and display checks.", "",
                  "| Location | Figure | Reason | Document context |", "|---|---|---|---|"])
    for row in records:
        if row["class"] == "UNTRACED":
            context = row["text"].replace("|", "&#124;").replace("<", "&lt;").replace(">", "&gt;")
            lines.append(f"| {row['file']}:{row['line']} | {row['figure']} | {row['reason']} | {context} |")
    lines.extend(["", "The report's own numbers are audit metadata. Its generated rows are excluded from the table above.",
                  "Run `python tools/verify_claims.py --self-test` for the full classification log.", ""])
    (ROOT / "docs/numbers-audit-report.md").write_text("\n".join(lines))

def self_test(mappings, lookup):
    source = (ROOT / "docs/locked-record.md").read_text()
    before = "| Base value per share (alloc 0) | $269.25 |"
    assert source.count(before) == 1
    with TemporaryDirectory() as directory:
        altered = Path(directory) / "locked-record.md"
        altered.write_text(source.replace(before, before.replace("269.25", "269.26")))
        _, failures = audit_file(altered, mappings["locked-record.md"], lookup)
    if len(failures) != 1 or "269.26" not in failures[0]:
        raise ValueError(f"Mutation self-test expected one specific failure: {failures}")
    print("PASS self-test caught $269.25 → $269.26 in a temporary copy.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--summary", action="store_true", help="Omit individual untraced entries")
    parser.add_argument("--write-report", action="store_true")
    args = parser.parse_args()
    mappings, lookup = references()
    source_text = quote_normalize(" ".join(
        path.read_text() for path in [ROOT / "data/edition_b/mdna_fy2026.txt",
                                     *sorted((ROOT / "data/rates_source_vintages").glob("*.csv")),
                                     *(ROOT / "docs" / name for name in sorted(HUMAN))]
    ))
    tests = read_json("data/scorecard.json")["tests"]
    dcf_volatility = portfolio("B", "base", "0")["portfolios"]["DCF-implied"]["volatility"]
    all_records, by_file = [], {}
    failures = check_transcript_corrections(ROOT, len(tests), dcf_volatility)
    lookup.add("plain", 863, 58)
    lookup.add("%", 100 * 863 / (863 + 58))
    for path in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md")),
                 *sorted((ROOT / "docs").glob("transcript-video-*.txt"))]:
        rows, problems = audit_file(path, mappings.get(path.name, {}), lookup, source_text)
        if path.name != "numbers-audit-report.md":
            by_file[path.name] = counts_for(rows)
        all_records.extend(rows)
        failures.extend(problems)
    if not args.summary:
        for row in all_records:
            print(f"{row['class']} {row['file']}:{row['line']} {row['figure']} — {row['reason']}")
    for failure in failures:
        print(f"FAIL {failure}")
    actual = [r for r in all_records if r["file"] != "numbers-audit-report.md"]
    totals = counts_for(actual)
    ratio = coverage(totals)
    print(f"Numbers audit: {totals['TRACED']} traced / {totals['UNTRACED']} untraced / "
          f"{len(failures)} failed. Financial coverage: {ratio:.1f}%.")
    if args.self_test:
        self_test(mappings, lookup)
    if args.write_report and not failures:
        write_report(actual, by_file)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
