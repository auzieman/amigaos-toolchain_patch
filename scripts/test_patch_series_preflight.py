import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from patch_series_preflight import validate_patch_series

class PatchPinTests(unittest.TestCase):
    def test_rejects_changes_before_worker_dispatch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            patch = root / "fix.patch"
            patch.write_text("reviewed change")
            series = root / "series.json"
            series.write_text(json.dumps({"patches": [{"path": patch.name, "sha256": hashlib.sha256(patch.read_bytes()).hexdigest()}]}))
            plan = {"patch_series": {"sample": {"path": series.name, "sha256": hashlib.sha256(series.read_bytes()).hexdigest()}}}
            validate_patch_series(root, plan)
            patch.write_text("unreviewed change")
            with self.assertRaisesRegex(ValueError, "stale patch pin"):
                validate_patch_series(root, plan)
            patch.write_text("reviewed change")
            series.write_text(series.read_text() + "\n")
            with self.assertRaisesRegex(ValueError, "stale patch pin"):
                validate_patch_series(root, plan)

    def test_current_plans_are_consistent(self):
        root = Path(__file__).resolve().parents[1]
        for plan in (root / "profiles/sbuild").glob("*.json"):
            with self.subTest(plan=plan.name):
                validate_patch_series(root, json.loads(plan.read_text()))

if __name__ == "__main__":
    unittest.main()
