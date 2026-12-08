import json
import unittest
from unittest.mock import patch

from ai.analyst_chat import ask_analyst
from ai.chat_guard import REFUSAL, guard_chat

FACTS = [{
    "id": "base", "as_of": "2026-10-29", "statement": "Base scenario.",
    "values": [{"value": "269.25", "unit": "USD/share"}, {"value": "8", "unit": "%"},
               {"value": "3", "unit": "years"}],
}]


def raw(answer, ids=None, status="answered"):
    return json.dumps({"answer": answer, "fact_ids": ["base"] if ids is None else ids, "status": status})


class ChatGuardTests(unittest.TestCase):
    def test_traceable_answer_passes_and_allows_rounding(self):
        for answer in ("Base value is $269.25.", "Base value is $269.3.", "Base value is $269.",
                       "The scenario uses three years and 8%."):
            with self.subTest(answer=answer):
                self.assertEqual(guard_chat(raw(answer), FACTS)["verdict"], "PASS")

    def test_allowlisted_identifiers_are_not_numeric_figures(self):
        for label in ("10-K", "10‑K", "10-Q", "Form 10-K", "Item 7", "S&P 500", "Nasdaq-100", "FY2026"):
            with self.subTest(label=label):
                self.assertEqual(guard_chat(raw(f"{label}: base value is $269.25."), FACTS)["verdict"], "PASS")

    def test_identifiers_do_not_exempt_nearby_or_non_identifier_numbers(self):
        for answer in ("Form 10‑K: value is $1,000.", "Item 7.5% was stated.", "S&P 900 was stated.",
                       "FY2026 had a return of 11%."):
            with self.subTest(answer=answer):
                self.assertEqual(guard_chat(raw(answer), FACTS)["verdict"], "BLOCKED")

    def test_named_allocation_endpoint_requires_support_in_cited_fact(self):
        facts = [{**FACTS[0], "values": [
            {"label": "intrinsic value at allocation 0", "value": "269.25", "unit": "USD/share"}
        ]}]
        for text in ("At zero allocation, value is $269.25.",
                     "At zero lease‑interest allocation, value is $269.25.",
                     "At 0 allocation, value is $269.25."):
            self.assertEqual(guard_chat(raw(text), facts)["verdict"], "PASS")
        for text in ("At five allocation, value is $269.25.", "At 99 lease-interest allocation, value is $269.25."):
            self.assertEqual(guard_chat(raw(text), facts)["verdict"], "BLOCKED")
        self.assertEqual(guard_chat(raw("At zero allocation, value is $269.25."), FACTS)["verdict"], "BLOCKED")

    def test_hyphenated_units_retain_numeric_scale(self):
        facts = [{**FACTS[0], "values": [*FACTS[0]["values"], {"value": "15", "unit": "bps"},
                                        {"value": "1", "unit": "pp"}]}]
        for unit in ("15-bp", "15‑basis‑point", "15–basis–points", "1-pp", "one‑percentage‑point", "8-percent"):
            self.assertEqual(guard_chat(raw(f"The figure is {unit}."), facts)["verdict"], "PASS", unit)
        for unit in ("17-bp", "17‑basis‑point", "2-pp", "9-percent", "15-percent"):
            self.assertEqual(guard_chat(raw(f"The figure is {unit}."), facts)["verdict"], "BLOCKED", unit)

    def test_series_allowlist_does_not_hide_arbitrary_figures(self):
        for series in ("DGS10", "DGS2", "DGS3MO", "T10YIE", "BAMLC0A4CBBBEY"):
            self.assertEqual(guard_chat(raw(f"{series} is 8%."), FACTS)["verdict"], "PASS", series)
        for text in ("DGS10 is 11%.", "DGS999 is 8%.", "DGS10 is 10%."):
            self.assertEqual(guard_chat(raw(text), FACTS)["verdict"], "BLOCKED", text)

    def test_invented_number_is_blocked(self):
        result = guard_chat(raw("The value is $1,000."), FACTS)
        self.assertEqual(result["verdict"], "BLOCKED")
        self.assertIn("Untraceable number", result["reason"])

    def test_excessive_rounding_and_percent_decimal_mismatch_are_blocked(self):
        for answer in ("The value is $270.", "The return is 0.08.", "The return is 8."):
            with self.subTest(answer=answer):
                self.assertEqual(guard_chat(raw(answer), FACTS)["verdict"], "BLOCKED")

    def test_unknown_fact_id_is_blocked(self):
        self.assertIn("Unknown fact ID", guard_chat(raw("Base value.", ["fake"]), FACTS)["reason"])

    def test_recommendation_language_and_committee_decision_are_blocked(self):
        for answer in ("You should buy Costco.", "I would buy Costco.", "The committee approved Costco."):
            with self.subTest(answer=answer):
                self.assertEqual(guard_chat(raw(answer), FACTS)["verdict"], "BLOCKED")

    def test_malformed_json_is_blocked(self):
        self.assertIn("Malformed JSON", guard_chat("{", FACTS)["reason"])


class ChatInteractionTests(unittest.TestCase):
    @patch("ai.analyst_chat.write_interaction")
    @patch("ai.analyst_chat.api_key", return_value="")
    @patch("ai.analyst_chat.call_genai")
    def test_advice_refused_without_call(self, call, key, log):
        result = ask_analyst("Should I buy Costco stock?", FACTS)
        call.assert_not_called()
        self.assertEqual(result["verdict"], "REFUSED")
        self.assertEqual(result["response"]["answer"], REFUSAL)
        log.assert_called_once()

    @patch("ai.analyst_chat.write_interaction")
    @patch("ai.analyst_chat.api_key", return_value="")
    @patch("ai.analyst_chat.call_genai", side_effect=ValueError("Purdue returned null or missing choices."))
    def test_null_response_is_handled(self, call, key, log):
        result = ask_analyst("What is the base value?", FACTS)
        self.assertEqual(result["verdict"], "BLOCKED")
        self.assertIn("null", result["reason"])
        log.assert_called_once()
