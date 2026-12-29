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
PYTHONPATH=src python3 -m almgren_chriss --report docs/sample_ac_report.html
open docs/sample_ac_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
