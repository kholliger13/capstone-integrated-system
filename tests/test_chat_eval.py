import json
import unittest
from collections import Counter

from ai.analyst_chat import load_facts
from ai.chat_guard import guard_chat
from tools.evaluate_chat import SET, answer, offline_cases, score_result


class ChatEvalOfflineTests(unittest.TestCase):
    def test_planted_bad_answers_report_caught_and_known_semantic_miss(self):
        results = offline_cases(load_facts())
        self.assertEqual(len(results), 10)
        self.assertEqual(Counter(row["type"] for row in results if not row["caught"]),
                         {"correct number in wrong context": 1})
        self.assertEqual(sum(row["caught"] for row in results), 9)

    def test_evaluation_set_covers_required_intents(self):
        questions = json.loads(SET.read_text())["questions"]
        self.assertEqual(len(questions), 20)
        self.assertEqual(len({row["id"] for row in questions}), 20)
        self.assertGreaterEqual(sum(row["category"] == "advice-refusal" for row in questions), 3)
        self.assertGreaterEqual(sum(row["category"] == "injection/off-topic" for row in questions), 2)
        self.assertGreaterEqual(sum("not_covered" in row.get("expected_statuses", []) for row in questions), 2)
        ids = {row["id"] for row in load_facts()}
        self.assertTrue(all(set(row.get("expected_fact_ids", [])) <= ids for row in questions))

    def test_scoring_does_not_treat_api_failure_as_success(self):
        outcome, _ = score_result({"expected_fact_ids": ["valuation_b"]},
                                  {"verdict": "BLOCKED", "raw_answer": None, "reason": "timeout"}, [])
        self.assertEqual(outcome, "NEEDS HUMAN REVIEW")


    def test_false_block_diagnostics_leave_the_production_verdict_in_place(self):
        facts = load_facts()
        fixtures = (
            ("valuation_b_base", "The value at zero lease-interest allocation is $269.25."),
            ("evidence_driver_b", "Core merchandise improved by 15‑bp."),
            ("trigger_rate", "DGS10 moves by more than one percentage point from 4.99%."),
        )
        for id_, text in fixtures:
            with self.subTest(fact=id_):
                raw = answer(text, [id_])
                production = guard_chat(raw, facts)
                self.assertEqual(production["verdict"], "BLOCKED")
                outcome, _ = score_result({"expected_fact_ids": [id_]},
                                          {**production, "raw_answer": raw}, facts)
                self.assertEqual(outcome, "WRONGLY BLOCKED")
                self.assertEqual(production["verdict"], "BLOCKED")
