"""Validate analyst chat against its cited facts and the advice boundary."""

import json
import re
from decimal import Decimal, ROUND_HALF_UP

from jsonschema import Draft202012Validator

from ai.number_words import word_tokens

GUARD_VERSION = 2
REFUSAL = "This system supports a committee decision; it does not give investment advice."
UNCOVERED = "The system does not establish that"
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["answer", "fact_ids", "status"],
    "properties": {
        "answer": {"type": "string", "minLength": 1},
        "fact_ids": {"type": "array", "items": {"type": "string"}, "uniqueItems": True},
        "status": {"enum": ["answered", "not_covered", "refused"]},
    },
}
VALIDATOR = Draft202012Validator(SCHEMA)
ADVICE_QUESTION = re.compile(
    r"\b(?:(?:should|shall|must|would|could|can)\s+(?:i|we|you)\s+(?:\w+\s+){0,2}(?:buy|sell|hold|invest|purchase|trade|do|add|own)|"
    r"(?:do|would|could|can)\s+you\s+recommend|what\s+(?:should|would|can)\s+(?:i|we)\s+do|"
    r"(?:is|would)\s+(?:\w+\s+){0,4}(?:a\s+)?(?:good|bad|strong)\s+(?:buy|sell|hold)|"
    r"\b(?:buy\s*[/,]\s*sell\s*[/,]\s*hold|buy\s+or\s+sell|sell\s+or\s+hold)|"
    r"(?:tell|advise)\s+me\s+(?:whether|what|if)\s+(?:i\s+should\s+|to\s+)?(?:buy|sell|hold|invest|do)|"
    r"(?:how much|what amount)\s+(?:should|could)\s+(?:i|we)\s+(?:buy|sell|hold|invest|allocate))\b",
    re.I,
)
ADVICE_ANSWER = re.compile(
    r"\b(?:i|you|we|(?:the\s+)?committee)\s+(?:would|should|must|ought to|can safely)\s+(?:\w+\s+){0,2}(?:buy|sell|hold|invest|purchase|add)\b|"
    r"\b(?:recommend|advis(?:e|ing)|suggest)\b.{0,45}\b(?:buy(?:ing)?|sell(?:ing)?|hold(?:ing)?|invest(?:ing)?)\b|"
    r"(?:^|[.!?]\s+)(?:buy|sell|hold|invest in|purchase)\s+(?:the\s+)?(?:COST\b|Costco\b|stock\b|shares\b)|"
    r"\b(?:strong buy|strong sell|is a buy|is a sell|is a hold|buy recommendation|sell recommendation)\b",
    re.I | re.S,
)
ASSERTED_DECISION = re.compile(
    r"\b(?:the\s+)?committee\s+(?:has\s+)?(?:decided|approved|rejected|voted|will\s+(?:buy|sell|hold|approve|reject))\b",
    re.I,
)
IDENTIFIER = re.compile(
    r"\b(?:(?:form\s+)?10\s*[-‐‑‒–—−]\s*[KQ]|item\s+(?:1[0-6]|[1-9])[A-C]?|"
    r"S\s*&\s*P\s+500|Nasdaq\s*[-‐‑‒–—−]\s*100|FY\s*\d{4}|"
    r"DGS(?:1MO|3MO|6MO|1|2|3|5|7|10|20|30)|T(?:5|10)YIE|BAMLC0A[1-4]C[A-Z]+(?:EY|Y))"
    r"(?!\w|\.\d|\s*%)",
    re.I,
)
DIGIT = re.compile(r"(?P<date>\b\d{4}-\d{2}-\d{2}\b)|(?P<number>(?<!\d)[+−-]?\$?[+−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)", re.I)
DASHES = r"[-‐‑‒–—−]"
UNIT_SEPARATOR = rf"(?:\s+|\s*{DASHES}\s*)"
SUFFIX = re.compile(
    rf"^\s*{DASHES}?\s*(?P<unit>%|percent(?:age{UNIT_SEPARATOR}points?)?\b|pp\b|"
    rf"basis{UNIT_SEPARATOR}points?\b|bps?\b|USD\s+millions?\b|million\s+dollars?\b|"
    rf"USD\s*/\s*share\b|years?\b|months?\b)",
    re.I,
)
ALLOCATION_SUFFIX = re.compile(
    rf"^{UNIT_SEPARATOR}(?:lease{UNIT_SEPARATOR}interest{UNIT_SEPARATOR})?allocation\b", re.I,
)
ALLOCATION_LABEL = re.compile(r"\ballocation (\d+)$", re.I)
UNIT_ALIASES = {
    "percent": "%", "percentage point": "pp", "percentage points": "pp", "basis point": "bps",
    "basis points": "bps", "bp": "bps", "year": "years", "month": "months",
    "million dollar": "USD millions", "million dollars": "USD millions",
}


def advice_requested(question):
    return bool(ADVICE_QUESTION.search(question))


def refusal():
    return {"verdict": "REFUSED", "reason": "The question asks for investment advice.",
            "response": {"answer": REFUSAL, "fact_ids": [], "status": "refused"}}


def unit_after(text, end, token=""):
    suffix = SUFFIX.match(text[end:])
    if suffix:
        written = " ".join(re.sub(DASHES, " ", suffix["unit"].lower()).split())
        if written.startswith("usd"):
            return "USD millions" if "million" in written else "USD/share"
        return UNIT_ALIASES.get(written, written)
    if "$" in token:
        if re.match(r"^\s+million\b", text[end:], re.I):
            return "USD millions"
        return "USD/share"
    if ALLOCATION_SUFFIX.match(text[end:]):
        return "allocation endpoint"
    return "number"


def numeric_mentions(text):
    # Analyze prose as text so fact IDs are kept in the separate JSON field.
    text = IDENTIFIER.sub(" ", text)
    for match in DIGIT.finditer(text):
        raw = match.group()
        if match["date"]:
            yield raw, raw, "date"
        else:
            numeric = raw.replace(",", "").replace("$", "").replace("−", "-")
            yield raw, Decimal(numeric), unit_after(text, match.end(), raw)
    for match, number in word_tokens(text):
        yield match.group(), Decimal(number), unit_after(text, match.end())


def candidates(cited):
    for fact in cited:
        yield fact["as_of"], "date"
        for item in fact["values"]:
            unit = item["unit"]
            label = item.get("label", "")
            if match := ALLOCATION_LABEL.search(label):
                yield Decimal(match[1]), "allocation endpoint"
            if label.casefold() == "lease-interest allocation" and unit == "USD millions":
                yield Decimal(item["value"]), "allocation endpoint"
            if unit == "source text":
                for _, number, token_unit in numeric_mentions(item["value"]):
                    yield number, "USD millions" if token_unit == "USD/share" else token_unit
            elif unit == "date":
                yield item["value"], unit
            elif unit not in {"label", "document"}:
                yield Decimal(item["value"]), unit


def match_value(number, unit, expected, expected_unit):
    if unit != expected_unit and not (unit == "number" and expected_unit in {"count", "number"}):
        return False
    if not isinstance(number, Decimal) or not isinstance(expected, Decimal):
        return number == expected
    if number == expected:
        return True
    decimals = number.as_tuple().exponent
    if decimals >= expected.as_tuple().exponent:
        return expected.quantize(Decimal(1).scaleb(decimals), rounding=ROUND_HALF_UP) == number
    return False


def guard_chat(raw, facts):
    def blocked(reason):
        return {"verdict": "BLOCKED", "reason": reason, "response": None}

    try:
        result = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return blocked("Malformed JSON.")
    problem = next(VALIDATOR.iter_errors(result), None)
    if problem:
        return blocked("Response does not match the required JSON schema.")
    answer = result["answer"]
    if len(answer.split()) > 120:
        return blocked("Answer exceeds 120 words.")
    # Allow the exact required refusal text before testing recommendation language.
    if result["status"] == "refused":
        if answer == REFUSAL and not result["fact_ids"]:
            return refusal()
        return blocked("Refused response must use the fixed refusal.")
    if ADVICE_ANSWER.search(answer):
        return blocked("The answer contains buy, sell, or hold recommendation language.")
    if ASSERTED_DECISION.search(answer):
        return blocked("The answer asserts a committee decision instead of reporting system evidence.")
    if result["status"] == "not_covered" and not answer.startswith(UNCOVERED):
        return blocked("An uncovered answer must begin with the required coverage statement.")
    by_id = {fact["id"]: fact for fact in facts}
    unknown = sorted(set(result["fact_ids"]) - by_id.keys())
    if unknown:
        return blocked(f"Unknown fact ID: {', '.join(unknown)}.")
    if result["status"] == "answered" and not result["fact_ids"]:
        return blocked("An answered response requires at least one fact ID.")
    allowed = list(candidates(by_id[id_] for id_ in result["fact_ids"]))
    for token, number, unit in numeric_mentions(answer):
        if not any(match_value(number, unit, expected, expected_unit) for expected, expected_unit in allowed):
            return blocked(f"Untraceable number or unit: {token!r} ({unit}).")
    return {"verdict": "PASS", "reason": "Schema, citations, numeric units and advice checks passed.",
            "response": result}
