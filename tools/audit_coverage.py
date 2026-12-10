"""Classify numeric document citations and compare display values against frozen outputs."""

import json
import re
from collections import Counter
from decimal import Decimal, InvalidOperation

HUMAN = {"locked-record-prediction.md", "locked-record-2-prediction.md", "ai-challenge-kayla.md", "kayla-authored-decisions.md"}
CLASSES = ("TRACED", "SOURCE-QUOTED", "HUMAN-AUTHORED", "NON-FINANCIAL", "UNTRACED")
FIGURE = re.compile(r"(?<![\w.])[+−-]?\$?[+−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?!\d)")
NON_FINANCIAL_SPAN = re.compile(
    r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}:\d{2}(?::\d{2})?\b|"
    r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:[–-]\d{1,2})?(?:,? \d{4})?\b|"
    r"\b(?:FY|Item |Form |[Pp][Pp]?\. )\d+(?:[-–]\d+)?\b|"
    r"\b(?:GPT-[0-9]+|Claude Opus [0-9.]+|Video \d+|Lab \d+|locked-record-\d+\.md)\b|"
    r"\b(?:Python|macOS) \d+(?:\.\d+)*\b|\b\d+\s*(?:tests?|seconds?|s\b|bytes?|words?|characters?|commits?|file versions)\b|"
    r"\b[0-9a-f]{7,64}\b(?<!\b\d{7})|\b(?:10-[KQ]|DGS10|FIN 43900|120b)\b",
    re.I,
)
UNIT_AFTER = re.compile(r"^\s*(%|pp\b|percentage[- ]points?\b|bp[s]?\b|basis[- ]points?\b)", re.I)
UNIT_KEYS = {"%": "%", "pp": "pp", "percentage point": "pp", "percentage points": "pp",
             "bp": "bp", "bps": "bp", "basis point": "bp", "basis points": "bp"}
DATE_YEAR = range(1900, 2101)


def number(token):
    return Decimal(token.replace("−", "-").replace("$", "").replace(",", "").replace("+-", "-"))


def unit_of(text, token):
    next_unit = UNIT_AFTER.match(text[token.end():])
    if next_unit:
        return UNIT_KEYS[next_unit[1].lower().replace("-", " ")]
    if "$" in token.group():
        return "USD"
    return "plain"


class Lookup:
    def __init__(self):
        self.values = {unit: set() for unit in ("%", "pp", "bp", "USD", "plain")}

    def add(self, unit, *figures):
        for figure in figures:
            try:
                value = Decimal(str(figure))
                if value.is_finite():
                    self.values[unit].add(value)
            except (InvalidOperation, TypeError):
                continue

    def matches(self, unit, amount):
        precision = Decimal(1).scaleb(amount.as_tuple().exponent)
        return any(value.quantize(precision) == amount for value in self.values[unit])


def lookup_outputs(root, locked, locked_2, attribution, entry, reverse, portfolios):
    result = Lookup()
    read = lambda path: json.loads((root / path).read_text())

    def rate(*values):
        result.add("%", *(value * 100 for value in values))

    for fact in read("data/chat/facts.json")["facts"]:
        for item in fact["values"]:
            unit = {"%": "%", "USD/share": "USD", "USD millions": "USD", "pp": "pp", "bps": "bp",
                    "months": "plain", "years": "plain", "count": "plain", "number": "plain"}.get(item["unit"])
            if unit:
                result.add(unit, item["value"])
    for valuation in read("data/handoff/valuation_output.json")["editions"].values():
        rate(valuation["wacc"], valuation["cost_of_equity"], valuation["erp"])
        result.add("%", valuation["risk_free"]["value_percent"])
        result.add("USD", valuation["price"], valuation["debt_fair_value_millions"])
        result.add("plain", valuation["beta"], valuation["shares_outstanding_millions"],
                   valuation["diluted_shares_proxy_millions"], valuation["horizon_years"])
        for scenario in valuation["scenarios"].values():
            for allocation, output in scenario.items():
                result.add("plain", allocation)
                result.add("USD", output["value_per_share"])
                rate(*output["implied_annual_returns"].values())
    for record in (locked, locked_2):
        for row in record.values():
            rate(*(row[key] for key in ("risk_free", "growth", "cost_of_equity", "wacc", "compound",
                                        "cost_weight", "portfolio_return", "portfolio_volatility", "arithmetic",
                                        "terminal_roic")))
            result.add("USD", *(row[key] for key in ("value", "hurdle", "optimizer_entry", "pv_terminal",
                                                     "pv_explicit", "terminal_fcff")))
            result.add("pp", 100 * (row["wacc"] - row["growth"]))
    for row in attribution["parts"].values():
        result.add("USD", row["value"])
        result.add("pp", 100 * row["compound"])
    result.add("plain", len(attribution["orders"]))
    result.add("USD", entry["market_price"])
    rate(entry["market_wacc"], *entry["terminal_share"].values())
    for modes in entry["scenarios"].values():
        for outputs in modes.values():
            for boundary in outputs.values():
                result.add("USD", boundary["highest_cent"], boundary["next_cent"], boundary["root"])
                result.add("plain", boundary["scan_points"])
    for row in reverse.values():
        rate(row["solution"], row["lower_margin"], row["upper_margin"])
        result.add("pp", row["margin_change_percentage_points"])
        result.add("USD", row["target"], row["matched_price"], row["lower_price"], row["upper_price"])
        result.add("plain", row["iterations"])
    for comparison in portfolios:
        rate(comparison["historical"], comparison["compound"], comparison["volatility"], comparison["arithmetic"])
        result.add("pp", 100 * (comparison["arithmetic"] - comparison["compound"]))
        result.add("plain", comparison["monthly_returns"], comparison["monthly_returns"] + 1,
                   comparison["core_mixes_tested"], *comparison["mixes_tested"].values())
        result.add("%", comparison["holdings"]["percentage_of_net_assets"])
        for row in comparison["portfolios"].values():
            rate(*(row[key] for key in ("direct", "indirect", "total", "return", "volatility", "reserve_weight")))
            rate(*row["weights"].values())
    scorecard = read("data/scorecard.json")
    result.add("plain", len(scorecard["tests"]))
    return result


def quote_normalize(text):
    return " ".join(text.translate(str.maketrans("“”‘’", '""\'\'')).split())


def classify(name, raw, cell, match, lookup, source_text, block):
    token = match.group()
    if name in HUMAN:
        return "HUMAN-AUTHORED", "Analyst-authored file, shown for reference"
    if name.startswith("transcript-video-"):
        if any(span.start() <= match.start() < span.end() for span in re.finditer(
            r'I said "(?:73|95\.3%)"|transcribed as "11\.3%"', cell
        )):
            return "SOURCE-QUOTED", "Original spoken or transcribed figure preserved alongside its correction"
        if any(span.start() <= match.start() < span.end() for span in re.finditer(r"\[\d+\] tests?", cell)):
            if lookup.matches("plain", number(token)):
                return "TRACED", "Bracketed test count checked against the frozen scorecard"
    if name == "numbers-audit-report.md":
        return "NON-FINANCIAL", "Generated audit inventory"
    if (" · " in cell and "Yes | Yes" in raw and name in {"locked-record.md", "locked-record-2.md"}
            and quote_normalize(cell.split(" · ", 1)[1]) in source_text):
        return "SOURCE-QUOTED", "Verbatim prediction estimate from the sealed source"
    if raw.lstrip().startswith(">") and quote_normalize(raw.lstrip().removeprefix(">").strip()) in source_text:
        return "SOURCE-QUOTED", "Verbatim quotation in frozen source"
    if name == "chat-replay-review.md" and any(word in raw for word in ("tokenizer", "untraceable", "invented", "basis‑point")):
        return "NON-FINANCIAL", "Guard diagnostic token or planted test input"
    if (block or name in {"cold-run-codex.md", "cold-run-partner.md"} or any(
        span.start() <= match.start() < span.end()
        for span in re.finditer(r"\b(?:CIK|CUSIP) [A-Z0-9]+|\b\d+ unique tracked file versions|"
                                r"\b(?:pp\. [\d, –-]+(?: and \d+)?|docs/[\w.-]+|Record \d+)\b|"
                                r"\d{8}-\d{6}(?=\.)|DGS10_[\d_-]+|[a-z][a-z0-9_]+_\d{4}-\d{2}-\d{2}(?=\.)", cell, re.I)
    ) or any(
        span.start() <= match.start() < span.end() for span in NON_FINANCIAL_SPAN.finditer(cell)
    )):
        return "NON-FINANCIAL", "Date, identifier, command, runtime or QA metric"
    unit = unit_of(cell, match)
    value = number(token)
    if unit == "plain" and value in DATE_YEAR:
        return "NON-FINANCIAL", "Calendar or fiscal year"
    if lookup.matches(unit, value):
        return "TRACED", f"Matches frozen or recomputed output at displayed precision ({unit})"
    if unit == "plain" and (
        re.search(r"^\s*\d+[.)]\s", cell) and match.start() == len(cell) - len(cell.lstrip())
        or re.search(r"(?:^|\s)(?:project|item|page|repair|part|run|task|prompt|step|note|section|allocation|Q)\s*$",
                     cell[:match.start()], re.I)
    ):
        return "NON-FINANCIAL", "Ordinal, label or scenario identifier"
    return "UNTRACED", f"No matching {unit} output or exact source quotation"


def coverage(counts):
    denominator = counts["TRACED"] + counts["UNTRACED"] + counts["FAIL"]
    return 100 * counts["TRACED"] / denominator if denominator else None


def counts_for(records):
    return Counter(record["class"] for record in records)
