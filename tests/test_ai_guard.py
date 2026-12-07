import json
import unittest
from unittest.mock import Mock, patch

from ai.genai_client import call_genai
from ai.guard import SCHEMA, guard_evidence

SOURCE = (
    'Supplier rebates raised “gross margin” by 10 basis points.\n'
    'Sourcing changes lowered merchandise costs by 8 basis points.'
)


def claim(driver, quote, cited):
    return {"driver": driver, "direction": "increase", "quote": quote, "numbers_cited": cited}


def answer(claims, assessment="supports_material_expansion"):
    return json.dumps({"claims": claims, "assessment": assessment, "rationale": "The claims describe two drivers."})


REBATES = claim("Supplier rebates", 'Supplier rebates raised "gross margin" by 10 basis points.', ["10"])
SOURCING = claim("Sourcing changes", "Sourcing changes lowered merchandise costs by 8 basis points.", ["8"])


class EvidenceGuardTests(unittest.TestCase):
    def test_correct_claims_pass_with_quote_and_whitespace_normalization(self):
        result = guard_evidence(answer([REBATES, SOURCING]), SOURCE)
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertEqual(result["final_assessment"], "supports_material_expansion")
        self.assertEqual([r["verdict"] for r in result["claims"]], ["PASS", "PASS"])

    def test_fabricated_quote_is_rejected(self):
        result = guard_evidence(answer([claim("Rebates", "Supplier rebates doubled gross margin.", [])]), SOURCE)
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("does not appear verbatim", result["claims"][0]["reason"])

    def test_number_absent_from_source_is_rejected(self):
        result = guard_evidence(answer([{**REBATES, "numbers_cited": ["999"]}, SOURCING]), SOURCE)
        self.assertEqual(result["claims"][0]["verdict"], "REJECTED")
        self.assertIn("999", result["claims"][0]["reason"])
        self.assertEqual(result["claims"][1]["verdict"], "PASS")

    def test_malformed_json_or_schema_is_rejected(self):
        for invalid in ('{"claims"', '{"claims":[],"assessment":"unknown","rationale":42}'):
            with self.subTest(raw=invalid):
                self.assertEqual(guard_evidence(invalid, SOURCE)["status"], "REJECTED")

    def test_written_three_matches_quote_and_source(self):
        source = "Tariff refunds raised gross margin by three basis points."
        result = guard_evidence(answer([claim("tariffs", source, ["three basis points"])]), source)
        self.assertEqual(result["claims"][0]["verdict"], "PASS")

    def test_written_four_fails_even_if_it_occurs_outside_the_quote(self):
        quote = "Tariff refunds raised gross margin by three basis points."
        result = guard_evidence(answer([claim("tariffs", quote, ["four"])]), quote + " Four warehouses opened.")
        self.assertEqual(result["claims"][0]["verdict"], "REJECTED")
        self.assertIn("absent from the quoted source", result["claims"][0]["reason"])

    def test_compound_words_match_digit_forms(self):
        quote = "The source records 1,325 units."
        result = guard_evidence(answer([claim("units", quote, ["one thousand three hundred and twenty-five"])]), quote)
        self.assertEqual(result["claims"][0]["verdict"], "PASS")

    def test_claims_above_half_rejected_block_output(self):
        bad = {**REBATES, "quote": "Unverified quote."}
        result = guard_evidence(answer([REBATES, bad, bad]), SOURCE)
        self.assertEqual(result["status"], "REJECTED")
        self.assertIsNone(result["final_assessment"])

    def test_unsupported_assessment_is_downgraded(self):
        result = guard_evidence(answer([REBATES]), SOURCE)
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertEqual(result["final_assessment"], "insufficient_evidence")
        self.assertIn("Downgraded", result["reason"])


class GenAIClientTests(unittest.TestCase):
    @patch("ai.genai_client.write_call_log", return_value="sample.json")
    @patch("ai.genai_client.sleep")
    @patch("ai.genai_client.requests.post", return_value=Mock(ok=True, status_code=200, text="null"))
    @patch("ai.genai_client.api_key", return_value="synthetic-test-key")
    def test_null_response_retries_three_times_and_raises(self, key, post, wait, log):
        with self.assertRaisesRegex(ValueError, "null or missing choices/content.*Attempts: 4"):
            call_genai([{"role": "user", "content": "fixture"}], "test-model", SCHEMA)
        self.assertEqual(post.call_count, 4)
        self.assertEqual([call.args[0] for call in wait.call_args_list], [1, 2, 4])
        self.assertEqual(log.call_args.args[0]["retries"], 3)
        self.assertNotIn(key.return_value, json.dumps(log.call_args.args[0]))


class EvidenceConsistencyTests(unittest.TestCase):
    @patch("ai.margin_evidence.sleep")
    @patch("ai.margin_evidence.freeze_runs")
    @patch("ai.margin_evidence.call_genai")
    def check_responses(self, outputs, call, freeze, wait):
        from ai.margin_evidence import check_margin_evidence, summarize_runs

        call.side_effect = [
            {"content": raw, "model": "fixture", "timestamp_utc": "2026-12-07T00:00:00Z",
             "prompt_sha256": "fixture"}
            for raw in outputs
        ]
        freeze.side_effect = lambda runs, _: summarize_runs(runs)
        with patch("ai.margin_evidence.MODELS") as models:
            models.read_text.return_value = '{"selected_model":"fixture"}'
            result = check_margin_evidence(SOURCE, 0.181, 0.111)
        self.assertEqual(call.call_count, 3)
        self.assertEqual(wait.call_count, 2)
        self.assertEqual(call.call_args_list[0].args[0], call.call_args_list[2].args[0])
        return result

    def test_three_agree(self):
        result = self.check_responses([answer([REBATES, SOURCING])] * 3)
        self.assertEqual(result["agreement_count"], 3)
        self.assertEqual(result["final_assessment"], "supports_material_expansion")

    def test_disagreement_uses_most_conservative_label(self):
        good = answer([REBATES, SOURCING])
        result = self.check_responses([good, good, answer([REBATES], "does_not_support")])
        self.assertEqual(result["agreement_count"], 2)
        self.assertEqual(result["final_assessment"], "does_not_support")

    def test_rejected_run_counts_as_insufficient(self):
        good = answer([REBATES, SOURCING])
        result = self.check_responses([good, good, "not JSON"])
        self.assertEqual(result["runs"][-1]["status"], "REJECTED")
        self.assertEqual(result["agreement_count"], 2)
        self.assertEqual(result["final_assessment"], "insufficient_evidence")
