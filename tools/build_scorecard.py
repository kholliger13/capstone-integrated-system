"""Run the full suite and write a scorecard tied to the tested Git HEAD."""

import json
import subprocess
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "scorecard.json"


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def test_group(test):
    case, method = test.id().split(".")[-2:]
    if case == "EditionBTests":
        if method == "test_handoff_matches_both_editions":
            return "cross-component"
        if method in ("test_net_income_reconciles_every_year", "test_opening_balance_sheet_balances"):
            return "reconciliation"
        return "gate"
    return {
        "EditionATests": "known answer",
        "ImpliedReturnTests": "known answer",
        "Project2RegressionTests": "regression",
        "RiskFreeGateTests": "gate",
        "CrossComponentTests": "cross-component",
        "SharedInputFailureTests": "handoff failure",
        "EntryPriceTests": "entry price",
        "StatementReconciliationTests": "reconciliation",
    }[case]


class ScorecardResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.failed_test_ids = set()
        self.records = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.record(test, "pass")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.record(test, "fail")

    def addError(self, test, err):
        super().addError(test, err)
        self.record(test, "fail")

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.record(test, "fail")

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self.record(test, "fail")

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self.record(test, "fail")

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            self.record(test, "fail")

    def record(self, test, status):
        if test.id() in self.failed_test_ids:
            return
        if status == "fail":
            self.failed_test_ids.add(test.id())
        try:
            group = test_group(test)
        except (KeyError, ValueError):
            group = "unclassified"
        self.records.append({
            "test": test.id(), "group": group, "status": status, "timestamp_utc": timestamp(),
        })


def head():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def main():
    commit = head()
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), top_level_dir=str(ROOT))
    result = unittest.TextTestRunner(verbosity=2, resultclass=ScorecardResult).run(suite)
    if head() != commit:
        raise RuntimeError("Git HEAD changed during the scorecard run.")
    passed = (
        result.wasSuccessful() and len(result.records) == result.testsRun > 0
        and all(row["status"] == "pass" and row["group"] != "unclassified" for row in result.records)
    )
    scorecard = {
        "git_commit": commit, "completed_at_utc": timestamp(),
        "suite_passed": passed, "tests": result.records,
    }
    OUTPUT.write_text(json.dumps(scorecard, indent=2) + "\n")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
