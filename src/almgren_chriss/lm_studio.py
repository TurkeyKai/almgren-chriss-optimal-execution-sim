"""Zero-dependency local LM Studio Algo Execution & Implementation Shortfall TCA Brief."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Sequence

from .engine import ExecutionSchedule


@dataclass(frozen=True)
class ExecutionTCAMemo:
    """Structured Algo Execution TCA memo from local LM Studio or offline fallback."""

    source: str
    model: str
    memo: str


def _offline_fallback(schedules: Sequence[ExecutionSchedule]) -> str:
    twap = schedules[0]
    agg = schedules[-1]
    mid = schedules[len(schedules) // 2]
    var_cut_pct = (1.0 - agg.cost_std_bps / max(1e-6, twap.cost_std_bps)) * 100.0
    return (
        f"Almgren-Chriss Algo Execution & TCA Brief (Deterministic Offline Fallback)\n"
        f"- Efficient Frontier Benchmark: {twap.name} E[IS]={twap.expected_is_bps:.2f} bps (Std={twap.cost_std_bps:.2f} bps) "
        f"vs {agg.name} E[IS]={agg.expected_is_bps:.2f} bps (Std={agg.cost_std_bps:.2f} bps).\n"
        f"- Variance Compression: Front-loading cuts execution risk by {var_cut_pct:.1f}% while trading off "
        f"{agg.expected_is_bps - twap.expected_is_bps:+.2f} bps of temporary market impact.\n"
        f"- Recommended Middle Trajectory: {mid.name} balances E[IS]={mid.expected_is_bps:.2f} bps (${mid.expected_cost_dollars:,.0f}) "
        f"with Std={mid.cost_std_bps:.2f} bps.\n"
        f"- Microstructure Guardrail: Cap participation rate <=15% of intraday ADV and monitor spread widening at market open."
    )


def generate_execution_tca_memo(
    schedules: Sequence[ExecutionSchedule],
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 15.0,
) -> ExecutionTCAMemo:
    """Query local LM Studio OpenAI-compatible API for an algo execution TCA brief."""
    url = base_url.rstrip("/") + "/chat/completions"
    lines = "\n".join(f"{s.name}: E[IS]={s.expected_is_bps:.2f} bps, Std={s.cost_std_bps:.2f} bps" for s in schedules)
    prompt = (
        "You are an Institutional Electronic Execution & TCA Quant. Give a concise 4-bullet scheduling memo:\n"
        f"{lines}"
    )
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a senior Electronic Trading & Optimal Execution Quant."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 350,
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"].strip()
        return ExecutionTCAMemo(source="lm_studio", model=data.get("model", model), memo=content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return ExecutionTCAMemo(source="offline_fallback", model="deterministic-tca", memo=_offline_fallback(schedules))
