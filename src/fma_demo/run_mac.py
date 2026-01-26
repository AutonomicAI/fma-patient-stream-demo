"""
macOS / Apple Silicon runner.

Energy measurement is performed indirectly via:
    energy ≈ average_cpu_watts × runtime_seconds

CPU power should be sampled using (run baseline and FMA separately):
    sudo powermetrics --samplers smc -i 1000

This script is intended for relative energy comparison
between Baseline and FMA pipelines under identical workloads.
"""

import argparse, random, sys
from pathlib import Path

# Allow running this file directly (e.g., `python3 run.py`) without requiring
# an editable install. Ensures the `src/` directory is on PYTHONPATH.
_this = Path(__file__).resolve()
_src = _this.parents[1]  # .../src
if str(_src) not in sys.path:
    sys.path.insert(0, str(_src))


from fma_demo.synth_patient_stream import generate_events
from fma_demo.baseline_traditional import run_baseline
from fma_demo.fma_pipeline import run_fma
from fma_demo.metrics import timed


def burn_cpu(units: int) -> int:
    """Deterministic CPU work so abstract 'cost' correlates with time.

    Returns a checksum to prevent the loop from being optimized away.
    """
    x = 0
    # Keep the inner ops simple and portable across Python versions.
    for i in range(max(0, int(units))):
        x = (x + (i ^ (x << 1))) & 0xFFFFFFFF
    return x


def baseline_with_work(events, baseline_train_cost: int, work_scale: int) -> int:
    cost = run_baseline(events, baseline_train_cost)
    _ = burn_cpu(cost * work_scale)
    return cost


def fma_with_work(events, arg1: int, fma_admit_cost: int, work_scale: int):
    (cost, cold_events) = run_fma(events, arg1, fma_admit_cost)
    _ = burn_cpu(cost * work_scale)
    return (cost, cold_events)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", choices=["warm","cold"], default="warm")
    ap.add_argument("--n_inputs", type=int, default=1000)
    ap.add_argument("--baseline_train_cost", type=int, default=10000)
    ap.add_argument("--fma_admit_cost", type=int, default=50)
    ap.add_argument(
        "--work_scale",
        type=int,
        default=50,
        help="Extra CPU work per unit cost to make timing measurable (increase if runs are too fast).",
    )
    ap.add_argument(
        "--mode",
        choices=["both", "baseline", "fma"],
        default="both",
        help="Run both pipelines or just one. Use baseline/fma for clean powermetrics sampling.",
    )
    args = ap.parse_args()

    random.seed(42)

    reuse_rate = 0.95 if args.scenario == "warm" else 0.0
    events = generate_events(args.n_inputs, reuse_rate)

    base_cost = None
    base_t = None
    fma_cost = None
    fma_t = None
    cold_events = None

    if args.mode in ("both", "baseline"):
        # Baseline (retraining-centric)
        base_cost, base_t = timed(
            baseline_with_work,
            events,
            args.baseline_train_cost,
            args.work_scale,
        )

    if args.mode in ("both", "fma"):
        # FMA-style pipeline
        (fma_cost, cold_events), fma_t = timed(
            fma_with_work,
            events,
            1,
            args.fma_admit_cost,
            args.work_scale,
        )

    miss_rate = (cold_events / args.n_inputs) if cold_events is not None else None
    savings_pct = None
    if base_cost is not None and fma_cost is not None and base_cost > 0:
        savings_pct = (1 - (fma_cost / base_cost)) * 100

    out = {
        "platform": "macos",
        "mode": args.mode,
        "scenario": args.scenario,
        "n_inputs": args.n_inputs,
        "baseline_train_cost": args.baseline_train_cost,
        "work_scale": args.work_scale,
        "fma_admit_cost": args.fma_admit_cost,
        "baseline_cost": base_cost,
        "fma_cost": fma_cost,
        "fma_cold_events": cold_events,
        "miss_rate": miss_rate,
        "savings_pct": savings_pct,
        "baseline_time_s": base_t,
        "fma_time_s": fma_t,
    }

    if args.mode in ("baseline", "fma"):
        print("[energy] macOS: sample power separately with powermetrics for clean estimates.")
        print("[energy] Example: sudo powermetrics --samplers smc -i 1000 > powermetrics.txt")

    print(out)

if __name__ == "__main__":
    main()