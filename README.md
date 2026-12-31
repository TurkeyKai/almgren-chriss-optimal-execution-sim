# Almgren-Chriss Optimal Execution & Implementation Shortfall (`almgren-chriss-optimal-execution-sim`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** algorithmic execution simulator implementing the exact **Almgren-Chriss (2000)** optimal liquidation trajectory minimizing $\mathbb{E}[\text{IS}] + \lambda \cdot \text{Var}[\text{IS}]$, benchmarked against **TWAP** and U-shaped **VWAP** schedules.  
> 零依赖纯 Python 算法交易拆单模拟器：精确求解经典 **Almgren-Chriss (2000)** 最优清算路径，权衡永久/临时市场冲击与持仓波动风险，并与 **TWAP / U 型 VWAP** 基准对比执行缺口（Implementation Shortfall）。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/almgren-chriss-optimal-execution-sim.git
cd almgren-chriss-optimal-execution-sim
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m almgren_chriss --lm-studio --report docs/sample_ac_report.html
open docs/sample_ac_report.html
```

---

## Step-by-Step Beginner Walkthrough (EN + 中文详解)

1. **Step 1 — Understand Permanent vs. Temporary Impact (区分永久冲击与临时冲击)**  
   Permanent impact ($\gamma$) moves the mid-price permanently for every share sold; temporary impact ($\eta$) penalizes selling too fast within a single time slice.
2. **Step 2 — Solve the Optimal Trajectory (`almgren_chriss_schedule`) (求解最优双曲正弦清算路径)**  
   When risk aversion $\lambda = 0$, the optimal path reduces to uniform **TWAP**; as $\lambda$ increases, Almgren-Chriss front-loads execution to reduce exposure to market volatility.
3. **Step 3 — Benchmark Against TWAP & U-Shaped VWAP (`compare_execution_strategies`) (对比 TWAP 与 U 型 VWAP)**  
   Inspect expected Implementation Shortfall (`E[IS]` in bps) vs. execution risk (`Std[IS]` in bps) across the efficient frontier.
4. **Step 4 — Local LM Studio Execution TCA Memo (`--lm-studio`) (本地 LM Studio 执行成本分析简报)**  
   Pass `--lm-studio` to query your local LM Studio server (`http://localhost:1234/v1/chat/completions`) for an institutional electronic-trading TCA brief, with automatic offline deterministic fallback.

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
