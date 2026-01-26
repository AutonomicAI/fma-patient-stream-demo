"""Baseline (traditional) cost model.

This module is intentionally platform-neutral. Energy measurement is handled by
runner scripts:
- run.py: Linux/Intel RAPL (pyRAPL) when available
- run_mac.py: macOS powermetrics (power x time)
"""


def run_baseline(events, train_cost: int = 10000) -> int:
    cost = 0
    seen = set()
    for e in events:
        key = tuple(e.items())
        cost += 1
        if key not in seen:
            cost += train_cost
            seen.add(key)
    return cost
