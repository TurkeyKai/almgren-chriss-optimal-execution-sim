"""Unit tests for almgren_chriss."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from almgren_chriss import (
    ExecutionParams,
    almgren_chriss_schedule,
    compare_execution_strategies,
    generate_execution_tca_memo,
    generate_html_report,
    twap_schedule,
    vwap_schedule,
)
from almgren_chriss.cli import main as cli_main


class TestAlmgrenChriss(unittest.TestCase):
    def test_all_schedules_liquidate_exact_total_shares(self) -> None:
        p = ExecutionParams(total_shares=200_000.0, n_steps=10)
        for s in compare_execution_strategies(p):
            self.assertAlmostEqual(sum(s.trade_slices), p.total_shares, places=4)
            self.assertAlmostEqual(s.inventory_path[0], p.total_shares, places=4)
            self.assertAlmostEqual(s.inventory_path[-1], 0.0, places=6)

    def test_higher_risk_aversion_front_loads_execution_and_lowers_variance(self) -> None:
        low_l = almgren_chriss_schedule(ExecutionParams(risk_aversion=2e-7))
        high_l = almgren_chriss_schedule(ExecutionParams(risk_aversion=1e-5))
        self.assertGreater(high_l.trade_slices[0], low_l.trade_slices[0])
        self.assertLess(high_l.cost_std_dollars, low_l.cost_std_dollars)
        self.assertGreater(high_l.expected_cost_dollars, low_l.expected_cost_dollars)

    def test_zero_risk_aversion_matches_twap(self) -> None:
        p = ExecutionParams(risk_aversion=0.0)
        ac = almgren_chriss_schedule(p)
        tw = twap_schedule(p)
        self.assertAlmostEqual(ac.expected_cost_dollars, tw.expected_cost_dollars, places=6)

    def test_vwap_is_u_shaped_heavier_at_open_and_close(self) -> None:
        vw = vwap_schedule(ExecutionParams(n_steps=10))
        self.assertGreater(vw.trade_slices[0], vw.trade_slices[5])
        self.assertGreater(vw.trade_slices[-1], vw.trade_slices[5])

    def test_invalid_params_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            almgren_chriss_schedule(ExecutionParams(total_shares=-100.0))
        with self.assertRaises(ValueError):
            almgren_chriss_schedule(ExecutionParams(risk_aversion=-1.0))

    def test_warm_svg_html_report_generation(self) -> None:
        schedules = compare_execution_strategies(ExecutionParams())
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "ac.html"
            doc = generate_html_report(schedules, output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("Almgren-Chriss", doc)

    def test_lm_studio_tca_memo_live_mock(self) -> None:
        schedules = compare_execution_strategies(ExecutionParams())
        fake = MagicMock()
        fake.__enter__.return_value = fake
        fake.read.return_value = json.dumps(
            {"model": "qwen2.5-14b", "choices": [{"message": {"content": "Front-load liquidation to cap timing risk."}}]}
        ).encode("utf-8")
        with patch("urllib.request.urlopen", return_value=fake):
            memo = generate_execution_tca_memo(schedules)
        self.assertEqual(memo.source, "lm_studio")
        self.assertIn("Front-load", memo.memo)

    def test_lm_studio_tca_memo_offline_fallback(self) -> None:
        schedules = compare_execution_strategies(ExecutionParams())
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            memo = generate_execution_tca_memo(schedules, base_url="http://127.0.0.1:9/v1")
        self.assertEqual(memo.source, "offline_fallback")
        self.assertIn("Almgren-Chriss", memo.memo)

    def test_cli_with_lm_studio_flag(self) -> None:
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            rc = cli_main(["--shares", "150000", "--lm-studio"])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
