"""Zero-dependency Almgren-Chriss (2000) Optimal Liquidation & TWAP/VWAP Benchmark Engine."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Sequence


@dataclass(frozen=True)
class ExecutionParams:
    total_shares: float = 250_000.0
    arrival_price: float = 100.0
    n_steps: int = 10
    horizon_days: float = 1.0
    daily_vol: float = 0.020  # 2% daily volatility
    gamma_perm: float = 2.5e-7  # permanent market impact ($/share^2)
    eta_temp: float = 2.5e-6  # temporary impact ($/(share/day))
    risk_aversion: float = 1.5e-6  # lambda


@dataclass(frozen=True)
class ExecutionSchedule:
    name: str
    inventory_path: List[float]  # length n_steps + 1 (starts at total_shares, ends at 0)
    trade_slices: List[float]  # length n_steps
    expected_cost_dollars: float
    expected_is_bps: float
    cost_std_dollars: float
    cost_std_bps: float


def _evaluate_schedule(name: str, trades: Sequence[float], p: ExecutionParams) -> ExecutionSchedule:
    tau = p.horizon_days / p.n_steps
    inv = [p.total_shares]
    for n_k in trades:
        inv.append(max(0.0, inv[-1] - n_k))
    inv[-1] = 0.0

    # Almgren-Chriss expected implementation shortfall E[X] and variance V[X]
    # Permanent impact = 0.5 * gamma * X^2
    perm_cost = 0.5 * p.gamma_perm * (p.total_shares ** 2)
    # Temporary impact = sum((eta / tau - 0.5 * gamma) * n_k^2)
    eta_tilde = max(1e-12, p.eta_temp - 0.5 * p.gamma_perm * tau)
    temp_cost = sum((eta_tilde / tau) * (n_k * n_k) for n_k in trades)
    exp_cost = perm_cost + temp_cost

    sigma_dollar = p.arrival_price * p.daily_vol
    var_cost = (sigma_dollar ** 2) * tau * sum(x_k * x_k for x_k in inv[1:-1])
    std_cost = math.sqrt(max(0.0, var_cost))

    notional = p.total_shares * p.arrival_price
    return ExecutionSchedule(
        name=name,
        inventory_path=inv,
        trade_slices=list(trades),
        expected_cost_dollars=exp_cost,
        expected_is_bps=(exp_cost / notional) * 10000.0,
        cost_std_dollars=std_cost,
        cost_std_bps=(std_cost / notional) * 10000.0,
    )


def almgren_chriss_schedule(p: ExecutionParams) -> ExecutionSchedule:
    """Exact closed-form Almgren-Chriss optimal trajectory minimizing E[X] + lambda * V[X]."""
    if p.total_shares <= 0.0 or p.arrival_price <= 0.0 or p.n_steps < 2:
        raise ValueError("Invalid execution parameters")
    if p.risk_aversion < 0.0:
        raise ValueError("risk_aversion must be non-negative")

    tau = p.horizon_days / p.n_steps
    eta_tilde = max(1e-12, p.eta_temp - 0.5 * p.gamma_perm * tau)
    sigma_dollar = p.arrival_price * p.daily_vol

    if p.risk_aversion == 0.0:
        return twap_schedule(p)

    kappa_tilde_sq = (p.risk_aversion * (sigma_dollar ** 2)) / eta_tilde
    kappa = math.acosh(0.5 * kappa_tilde_sq * tau * tau + 1.0) / tau
    t_tot = p.horizon_days
    denom = math.sinh(kappa * t_tot)

    inv = [p.total_shares * math.sinh(kappa * (t_tot - j * tau)) / denom for j in range(p.n_steps + 1)]
    inv[-1] = 0.0
    trades = [inv[j] - inv[j + 1] for j in range(p.n_steps)]
    return _evaluate_schedule(f"Almgren-Chriss (λ={p.risk_aversion:.1e})", trades, p)


def twap_schedule(p: ExecutionParams) -> ExecutionSchedule:
    """Uniform Time-Weighted Average Price (TWAP) schedule."""
    slice_qty = p.total_shares / p.n_steps
    return _evaluate_schedule("TWAP (Uniform)", [slice_qty] * p.n_steps, p)


def vwap_schedule(p: ExecutionParams) -> ExecutionSchedule:
    """Intraday U-shaped Volume-Weighted Average Price (VWAP) schedule."""
    raw = [1.0 + 1.6 * ((2.0 * (i / max(1, p.n_steps - 1)) - 1.0) ** 2) for i in range(p.n_steps)]
    s = sum(raw)
    trades = [p.total_shares * (w / s) for w in raw]
    return _evaluate_schedule("VWAP (U-Shaped)", trades, p)


def compare_execution_strategies(p: ExecutionParams) -> List[ExecutionSchedule]:
    return [
        twap_schedule(p),
        vwap_schedule(p),
        almgren_chriss_schedule(ExecutionParams(**{**p.__dict__, "risk_aversion": 5e-7})),
        almgren_chriss_schedule(p),
        almgren_chriss_schedule(ExecutionParams(**{**p.__dict__, "risk_aversion": 8e-6})),
    ]
