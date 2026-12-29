"""Almgren-Chriss Optimal Execution, TWAP/VWAP Schedules & Implementation Shortfall."""

from .engine import (
    ExecutionParams,
    ExecutionSchedule,
    almgren_chriss_schedule,
    compare_execution_strategies,
    twap_schedule,
    vwap_schedule,
)
from .report import generate_html_report

__all__ = [
    "ExecutionParams",
    "ExecutionSchedule",
    "almgren_chriss_schedule",
    "twap_schedule",
    "vwap_schedule",
    "compare_execution_strategies",
    "generate_html_report",
]
