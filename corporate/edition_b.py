"""Load Edition B's frozen FY2026 actuals and market inputs."""

import csv
import hashlib
import json
from datetime import date
from pathlib import Path

from corporate import COST_project1_revised as model

DATA = Path(__file__).resolve().parents[1] / "data" / "edition_b"


def read_json(path):
    return json.loads(path.read_text())


def verify_capture(path, metadata):
    if hashlib.sha256(path.read_bytes()).hexdigest() != metadata["sha256"]:
        raise ValueError(f"Edition B input checksum mismatch for {path.name}.")


def load_edition_b():
    inputs = read_json(DATA / "inputs.json")
    actuals = read_json(DATA / "fy2026_actuals.json")
    filing = read_json(DATA / inputs["shares_source"])
    verify_capture(DATA / "cost-fy2026-filing-mirror.html", filing)
    decision = date.fromisoformat(inputs["decision_date"])
    if date.fromisoformat(filing["filing_date"]) >= decision:
        raise ValueError("FY2026 filing must precede the Edition B decision date.")

    price_path = DATA / inputs["dcf_price_csv"]
    verify_capture(price_path, read_json(price_path.with_suffix(".json")))
    with price_path.open(newline="") as file:
        (price_row,) = csv.DictReader(file)
    price_date = date.fromisoformat(price_row["Date"])
    if price_date >= decision:
        raise ValueError("The Edition B price must precede the decision date.")

    balance = actuals["balance_sheet"]
    income = actuals["income_statement"]
    cash_flow = actuals["cash_flow_statement"]
    debt = actuals["debt"]
    leases = actuals["leases"]
    liability_keys = ("finance_leases_current", "finance_leases_long_term",
                      "operating_leases_current", "operating_leases_long_term")
    opening = {key: balance[key] for key in ("assets", "total_liabilities", "equity")}
    opening.update({key: leases[key] for key in liability_keys})
    opening.update({key: debt[key] for key in ("borrowings_gross", "debt_discounts_and_issuance_costs")})
    lease_base = {key: leases[key] for key in ("asset", "additions", "amortization", "principal", "rate")}
    lease_base["liability"] = leases["finance_leases_current"] + leases["finance_leases_long_term"]
    model_base = {key: balance[key] for key in (
        "cash", "investments", "receivables", "inventory", "other_current_assets", "ppe",
        "payable", "salaries", "rewards", "deferred_fees", "equity",
    )}
    model_base.update(
        sales=income["sales"],
        fees=income["fees"],
        other_assets_ex_finance_leases=(
            balance["operating_lease_asset"] + balance["other_long_term_assets"] - leases["asset"]
        ),
        remaining_liabilities=(
            balance["other_current_liabilities"] + balance["other_long_term_liabilities"]
            - leases["operating_leases_current"] - lease_base["liability"]
        ),
    )
    valuation = dict(
        model.VALUATION,
        price=float(price_row["COST"]),
        beta=inputs["beta"],
        erp=inputs["erp_decimal"],
        outstanding_shares=filing["cover_page_common_shares_outstanding"] / 1_000_000,
        diluted_shares_proxy=actuals["shares"]["weighted_average_diluted_shares"] / 1_000_000,
        debt_fair_value_proxy=debt["fair_value_including_current_portion"],
        finance_lease_rate=leases["rate"],
    )
    config = model.ModelConfig(
        date.fromisoformat(actuals["fiscal_year_end"]), opening, model_base,
        lease_base, cash_flow["da"], valuation,
    )
    return decision, price_date, config
