"""Verify model evidence against the frozen source before it can affect the page."""

import json
import re

from jsonschema import Draft202012Validator

from ai.number_words import word_tokens

ASSESSMENTS = ("supports_material_expansion", "does_not_support", "insufficient_evidence")
SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["claims", "assessment", "rationale"],
    "properties": {
        "claims": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["driver", "direction", "quote", "numbers_cited"],
                "properties": {
                    "driver": {"type": "string", "minLength": 1},
                    "direction": {"enum": ["increase", "decrease", "neutral"]},
                    "quote": {"type": "string", "minLength": 1},
                    "numbers_cited": {"type": "array", "items": {"type": "string", "minLength": 1}},
                },
            },
        },
        "assessment": {"enum": list(ASSESSMENTS)},
        "rationale": {"type": "string"},
    },
}
VALIDATOR = Draft202012Validator(SCHEMA)
QUOTES = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"})
NUMBER = re.compile(r"[+−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?")
MARGIN = re.compile(r"\b(?:gross[- ]margin|merchandise costs?)\b", re.I)


def normalize(text):
    return " ".join(text.translate(QUOTES).split())


def numbers(text):
    return {match.replace(",", "").replace("−", "-") for match in NUMBER.findall(text)}


def guard_evidence(raw_output, mdna_text):
    failures = {"status": "REJECTED", "final_assessment": None, "claims": []}
    try:
        result = json.loads(raw_output)
    except (TypeError, json.JSONDecodeError):
        return {**failures, "reason": "Malformed JSON."}
    schema_error = next(VALIDATOR.iter_errors(result), None)
    if schema_error:
        field = ".".join(map(str, schema_error.absolute_path)) or "root"
        return {**failures, "reason": f"JSON schema violation at {field}."}
    if len(result["rationale"].split()) > 80:
        return {**failures, "reason": "Rationale exceeds 80 words."}
    source = normalize(mdna_text)
    source_numbers = numbers(source)
    source_words = {value for _, value in word_tokens(source)}
    verdicts = []
    for claim in result["claims"]:
        quote = normalize(claim["quote"])
        errors = []
        if not quote or len(quote.split()) > 60:
            errors.append("Quote must contain 1–60 words.")
        if quote not in source:
            errors.append("Quote does not appear verbatim in the frozen Item 7.")
        cited = set()
        quote_words = {value for _, value in word_tokens(quote)}
        quote_digits = numbers(quote)
        for citation in claim["numbers_cited"]:
            tokens = numbers(citation)
            written = list(word_tokens(citation))
            if not tokens and not written:
                errors.append("A numbers_cited entry contains no numeric token.")
            for match, value in written:
                numeric = {str(value), str(value) + "%"}
                if not ((value in quote_words or numeric & quote_digits)
                        and (value in source_words or numeric & source_numbers)):
                    errors.append(f"Written number {match.group()!r} is absent from the quoted source.")
            cited.update(tokens)
        missing = (numbers(quote) | cited) - source_numbers
        if missing:
            errors.append(f"Numbers absent from Item 7: {', '.join(sorted(missing))}.")
        verdicts.append({
            **claim, "verdict": "REJECTED" if errors else "PASS",
            "reason": " ".join(errors) if errors else "Quote and numbers verified in frozen Item 7.",
        })

    survivors = [claim for claim in verdicts if claim["verdict"] == "PASS"]
    if not survivors or len(survivors) * 2 < len(verdicts):
        return {**failures, "claims": verdicts, "model_assessment": result["assessment"],
                "reason": "Zero claims survived or more than half were rejected."}
    assessment = result["assessment"]
    reason = "Assessment retained after evidence checks."
    if assessment == "supports_material_expansion":
        increases = [claim for claim in survivors
                     if claim["direction"] == "increase" and MARGIN.search(claim["quote"])]
        drivers = {normalize(claim["driver"]).casefold() for claim in increases}
        quotes = {normalize(claim["quote"]).casefold() for claim in increases}
        if min(len(drivers), len(quotes)) < 2:
            assessment = "insufficient_evidence"
            reason = "Downgraded: fewer than two distinct surviving increase claims explicitly concern gross margin or merchandise costs."
    return {
        "status": "ACCEPTED", "claims": verdicts, "model_assessment": result["assessment"],
        "final_assessment": assessment, "reason": reason,
    }
