"""Run the full suite and record the tested code and input fingerprint."""

import json
import subprocess
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "scorecard.json"

if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from tools.source_fingerprint import source_fingerprint


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def test_group(test):
    case, method = test.id().split(".")[-2:]
    if case == "SourceFingerprintTests":
        return "gate"
    if case == "ReverseDCFTests":
        return "known answer"
    if case == "EditionBTests":
        if method == "test_handoff_matches_both_editions":
            return "cross-component"
        if method in ("test_net_income_reconciles_every_year", "test_opening_balance_sheet_balances"):
            return "reconciliation"
        return "gate"
    return {
        "EvidenceGuardTests": "AI guard",
        "EvidenceConsistencyTests": "AI guard",
        "ChatGuardTests": "Chat guard",
        "ChatInteractionTests": "Chat guard",
        "ChatEvalOfflineTests": "Chat eval (offline)",
        "GenAIClientTests": "AI guard",
        "EditionATests": "known answer",
        "ImpliedReturnTests": "known answer",
        "Project2RegressionTests": "regression",
        "RiskFreeGateTests": "gate",
        "CrossComponentTests": "cross-component",
        "SharedInputFailureTests": "handoff failure",
        "EntryPriceTests": "entry price",
        "DecisionMapTests": "Decision map",
        "DecisionCushionsTests": "Decision cushions",
        "TriggerMonitorTests": "Trigger monitor",
        "LockedRecordTests": "Supporting changed-input test",
        "LockedRecord2Tests": "Locked Changed-Input Record",
        "AttributionTests": "attribution",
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
    fingerprint = source_fingerprint()
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), top_level_dir=str(ROOT))
    result = unittest.TextTestRunner(verbosity=2, resultclass=ScorecardResult).run(suite)
    if source_fingerprint() != fingerprint:
        raise RuntimeError("Tested source files changed during the scorecard run.")
    passed = (
        result.wasSuccessful() and len(result.records) == result.testsRun > 0
        and all(row["status"] == "pass" and row["group"] != "unclassified" for row in result.records)
    )
    scorecard = {
        "git_commit": commit, "source_sha256": fingerprint, "completed_at_utc": timestamp(),
        "suite_passed": passed, "tests": result.records,
    }
    OUTPUT.write_text(json.dumps(scorecard, indent=2) + "\n")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
