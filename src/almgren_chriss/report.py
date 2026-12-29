"""Warm editorial HTML + SVG report for Almgren-Chriss Optimal Execution Simulator."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Sequence

from .engine import ExecutionSchedule


def _trajectory_svg(schedules: Sequence[ExecutionSchedule]) -> str:
    w, h = 760, 270
    pad_l, pad_r, pad_t, pad_b = 64, 24, 26, 40
    n_pts = len(schedules[0].inventory_path)
    max_q = schedules[0].inventory_path[0] or 1.0

    def sx(i: int) -> float:
        return pad_l + (i / max(1, n_pts - 1)) * (w - pad_l - pad_r)

    def sy(q: float) -> float:
        return pad_t + (1.0 - q / max_q) * (h - pad_t - pad_b)

    colors = ["#a8a29e", "#15803d", "#ea580c", "#c2410c", "#7c2d12"]
    lines, legend = [], []
    for idx, sc in enumerate(schedules[:4]):
        col = colors[idx % len(colors)]
        pts = " ".join(f"{sx(i):.1f},{sy(q):.1f}" for i, q in enumerate(sc.inventory_path))
        lines.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.5"/>')
        lx = pad_l + 8 + idx * 172
        legend.append(f'<rect x="{lx}" y="6" width="11" height="11" rx="3" fill="{col}"/><text x="{lx + 15}" y="15" font-size="11" fill="#3d2b1f">{sc.name[:20]}</text>')
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">'
        f'<rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>'
        f'{"".join(lines)}{"".join(legend)}'
        f'<text x="{w / 2:.1f}" y="{h - 10}" text-anchor="middle" font-size="12" fill="#6b5545">Remaining Inventory Liquidation Trajectory (Steps 0 to {n_pts - 1})</text>'
        f'</svg>'
    )


def generate_html_report(schedules: Sequence[ExecutionSchedule], output_path: Optional[Path] = None) -> str:
    rows = "".join(
        f"<tr><td><strong>{s.name}</strong></td><td>${s.expected_cost_dollars:,.0f}</td>"
        f"<td><strong>{s.expected_is_bps:.2f} bps</strong></td><td>${s.cost_std_dollars:,.0f}</td><td>{s.cost_std_bps:.2f} bps</td></tr>"
        for s in schedules
    )
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Almgren-Chriss Optimal Execution Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
table{{width:100%;border-collapse:collapse;margin-top:12px;}} th,td{{padding:9px 12px;border-bottom:1px solid #f3e2cf;text-align:left;}} th{{background:#fff4e6;color:#7c2d12;}}
</style></head><body><div class="wrap">
<h1>Almgren-Chriss Optimal Execution &amp; Implementation Shortfall</h1>
<p>Comparing TWAP, U-Shaped VWAP, and Risk-Averse Almgren-Chriss Optimal Liquidation Trajectories</p>
<h2>Inventory Liquidation Curves</h2>
{_trajectory_svg(schedules)}
<h2>Implementation Shortfall vs Timing Risk Frontier</h2>
<table><thead><tr><th>Strategy</th><th>Expected Cost</th><th>Expected IS</th><th>Timing Risk (1&sigma;)</th><th>Risk (bps)</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
