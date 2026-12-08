"""Adapt Project 2's citation audit and mutation self-test for the capstone."""
import argparse
import json
import re
import sys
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
from investment.satellite import CAP, OBJECTIVE, RESERVE_MIN, run_comparison
from tools.attribution_a_to_b import DRIVERS, attribute
from tools.run_locked_record import run_locked_record
from tools.run_locked_record_2 import run_locked_record_2

FIGURE = re.compile(r"(?<![\w.])(?:[+−-]?\$?[+−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)(?!\d)")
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
    return mappings


@lru_cache(maxsize=1)
def direct_lookups():
    b = portfolio("B", "base", "0")
    entry = build_entry_results()
    reverse = edition_b_reverse_dcf()["endpoints"]["0"]
    income = read_json("data/edition_b/fy2026_actuals.json")["income_statement"]
    reported = 100*(income["sales"]-income["merchandise_costs"])/income["sales"]
    required = 100 * reverse["solution"]
    gap_pp = round(required, 2) - round(reported, 2)
    observations = {
        "ai-challenge-kayla.md": [15, reported, required, gap_pp, 100*gap_pp],
        "locked-record-prediction.md": [4.99, 3.99, b["valuation"]["price"]],
        "interface-audit.md": [
            4.18, b["valuation"]["risk_free"]["value_percent"], 100*b["compound"],
            100*b["volatility"], 100*b["arithmetic"], 100*(b["arithmetic"] - b["compound"]),
            b["monthly_returns"], b["monthly_returns"] + 1, b["mixes_tested"]["Historical"],
            b["holdings"]["percentage_of_net_assets"], 100*CAP,
        ],
        "chat-replay-review.md": [entry["scenarios"]["base"]["full"][key]["highest_cent"] for key in ("hurdle", "optimizer")],
    }
    return observations


def equal_at_precision(cited, expected):
    number = normalized(cited)
    return number == Decimal(str(expected)).quantize(Decimal(1).scaleb(number.as_tuple().exponent))


def audit_file(path, rows, *, display=None):
    name = display or path.name
    seen = set()
    checked, untraced, failures = [], [], []
    block = False
    for line_number, raw in enumerate(path.read_text().splitlines(), 1):
        if raw.lstrip().startswith("```"):
            block = not block
            continue
        # Links, dates and filenames are identifiers. Scan visible numeric prose and table cells.
        line = re.sub(r"\]\([^)]*\)|https?://\S+|`[^`]*`|\b\d{4}-\d{2}-\d{2}\b|\b10-[KQ]\b", "", raw)
        cells = [s.strip() for s in line.strip().strip("|").split("|")] if line.lstrip().startswith("|") else [line]
        key = next((key for key in sorted(rows, key=len, reverse=True)
                    if len(cells) >= len(key) and all(
                        cell.startswith(anchor[:-1]) if anchor.endswith("*") else cell == anchor
                        for cell, anchor in zip(cells, key)
                    )), None)
        if key:
            seen.add(key)
        for idx, cell in enumerate(cells):
            tokens = FIGURE.findall(cell)
            expected = rows[key].get(idx) if key else None
            if expected is not None and not block and not raw.lstrip().startswith(">"):
                if len(tokens) != len(expected) or not all(equal_at_precision(a, b) for a, b in zip(tokens, expected)):
                    failures.append(f"{name}:{line_number} {key} column {idx+1}: cited {tokens}, expected {expected}")
                else:
                    checked.extend(tokens)
            elif not block and not raw.lstrip().startswith(">") and name in direct_lookups():
                for token in tokens:
                    if any(equal_at_precision(token, item) for item in direct_lookups()[name]):
                        checked.append(token)
                    else:
                        untraced.append(f"{name}:{line_number} {token}")
            else:
                untraced.extend(f"{name}:{line_number} {token}" for token in tokens)
    failures.extend(f"{name}: missing cited row {key}" for key in rows.keys() - seen)
    return checked, untraced, failures


def self_test(mappings):
    source = (ROOT / "docs/locked-record.md").read_text()
    before = "| Base value per share (alloc 0) | $269.25 |"
    assert source.count(before) == 1
    with TemporaryDirectory() as directory:
        altered = Path(directory) / "locked-record.md"
        altered.write_text(source.replace(before, before.replace("269.25", "269.26")))
        _, _, failures = audit_file(altered, mappings["locked-record.md"])
    if len(failures) != 1 or "269.26" not in failures[0]:
        raise ValueError(f"Mutation self-test expected one specific failure: {failures}")
    print("PASS self-test caught $269.25 → $269.26 in a temporary copy.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--summary", action="store_true", help="Omit individual untraced entries")
    args = parser.parse_args()
    mappings = references()
    checked, untraced, failures = [], [], []
    for path in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        a, b, c = audit_file(path, mappings.get(path.name, {}))
        checked.extend(a)
        untraced.extend(b)
        failures.extend(c)
    if not args.summary:
        for entry in untraced:
            print(f"UNTRACED {entry}")
    for failure in failures:
        print(f"FAIL {failure}")
    print(f"Numbers audit: {len(checked)} checked / {len(untraced)} untraced / {len(failures)} failed.")
    if args.self_test:
        self_test(mappings)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
