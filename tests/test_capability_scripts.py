import csv
import tempfile
import unittest
from pathlib import Path

from scripts.dw_mechanical import calculate
from scripts.dw_market_analysis import analyze_csv
from scripts.dw_network import check_url
from scripts.dw_social_api import request_api
from scripts.dw_openhands import run_task


class MechanicalTests(unittest.TestCase):
    def test_force(self):
        self.assertEqual(20.0, calculate("force", mass_kg=4, acceleration_m_s2=5)["force_N"])

    def test_stress_rejects_zero_area(self):
        with self.assertRaises(ValueError):
            calculate("stress", force_N=100, area_m2=0)

    def test_unknown_operation_rejected(self):
        with self.assertRaises(ValueError):
            calculate("arbitrary")


class MarketAnalysisTests(unittest.TestCase):
    def test_read_only_csv_analysis(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "prices.csv"
            with path.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=["close"])
                writer.writeheader()
                writer.writerows([{"close": x} for x in (10, 11, 12, 13, 14)])
            result = analyze_csv(str(path), window=3)
            self.assertEqual(5, result["observations"])
            self.assertAlmostEqual(13.0, result["sma"])
            self.assertIn("not a trading signal", result["mode"])


class SafetyBoundaryTests(unittest.TestCase):
    def test_network_rejects_non_allowlisted_host_before_request(self):
        with self.assertRaises(PermissionError):
            check_url("https://example.com", {"localhost"})

    def test_social_post_requires_confirmation(self):
        with self.assertRaises(PermissionError):
            request_api("https://api.example.com/post", {"api.example.com"},
                        method="POST", payload={"text": "hello"})

    def test_openhands_requires_sandbox_root(self):
        import os
        previous = os.environ.pop("DW_SANDBOX_ROOT", None)
        try:
            with self.assertRaises(RuntimeError):
                run_task(".", "test", "openhands --task {task} --workspace {workspace}")
        finally:
            if previous is not None:
                os.environ["DW_SANDBOX_ROOT"] = previous


if __name__ == "__main__":
    unittest.main()
