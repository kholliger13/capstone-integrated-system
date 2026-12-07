import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.source_fingerprint import source_fingerprint


class SourceFingerprintTests(unittest.TestCase):
    def test_scorecard_and_ai_run_outputs_are_excluded(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "app.py").write_text("print('app')\n")
            (root / "data" / "ai_runs").mkdir(parents=True)
            original = source_fingerprint(root)
            (root / "data" / "scorecard.json").write_text("{}")
            (root / "data" / "ai_runs" / "latest.json").write_text("{}")
            self.assertEqual(original, source_fingerprint(root))

    def test_changes_to_source_and_inputs_change_fingerprint(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "app.py").write_text("print('app')\n")
            (root / "corporate").mkdir()
            (root / "data").mkdir()
            prior = source_fingerprint(root)
            source = root / "corporate" / "model.py"
            source.write_text("discount_rate = 0.08\n")
            after_add = source_fingerprint(root)
            self.assertNotEqual(prior, after_add)
            source.write_text("discount_rate = 0.09\n")
            after_edit = source_fingerprint(root)
            self.assertNotEqual(after_add, after_edit)
            (root / "data" / "input.csv").write_text("x\n1\n")
            self.assertNotEqual(after_edit, source_fingerprint(root))
