"""CLI for Almgren-Chriss Optimal Execution Simulator."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import ExecutionParams, compare_execution_strategies
from .lm_studio import generate_execution_tca_memo
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Almgren-Chriss Optimal Execution & TWAP/VWAP Simulator")
    parser.add_argument("--shares", type=float, default=250_000.0)
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--lm-studio", action="store_true", help="Generate execution TCA memo via local LM Studio")
    parser.add_argument("--lm-studio-url", default="http://localhost:1234/v1")
    parser.add_argument("--model", default="local-model")
    args = parser.parse_args(argv)

    schedules = compare_execution_strategies(ExecutionParams(total_shares=args.shares))
    print(f"=== Almgren-Chriss Optimal Execution ({args.shares:,.0f} shares @ $100) ===")
    for s in schedules:
        print(f"  {s.name:28s} | E[IS]={s.expected_is_bps:6.2f} bps (${s.expected_cost_dollars:8,.0f}) | Std={s.cost_std_bps:6.2f} bps")
    if args.lm_studio:
        memo = generate_execution_tca_memo(schedules, base_url=args.lm_studio_url, model=args.model)
        print(f"\n[{memo.source} | {memo.model}]\n{memo.memo}")
    if args.report is not None:
        generate_html_report(schedules, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
