import argparse, random, sys
from pathlib import Path

# Allow running this file directly (e.g., `python3 run.py`) without requiring
# an editable install. Ensures the `src/` directory is on PYTHONPATH.
_this = Path(__file__).resolve()
_src = _this.parents[1]  # .../src
if str(_src) not in sys.path:
    sys.path.insert(0, str(_src))

try:
    import pyRAPL
except Exception:  # pragma: no cover
    pyRAPL = None

from fma_demo.synth_patient_stream import generate_events
from fma_demo.baseline_traditional import run_baseline
from fma_demo.fma_pipeline import run_fma
from fma_demo.metrics import timed
from fma_demo.energy import measure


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
    energy_enabled = False
    if pyRAPL is not None:
        try:
            pyRAPL.setup()
            energy_enabled = True
        except Exception as e:
            # pyRAPL relies on Linux RAPL sysfs; on macOS this will fail.
            print("[energy] pyRAPL unavailable on this system:", repr(e))
            print("[energy] Skipping joule-level measurement. To measure joules, run on Linux with Intel RAPL exposed in /sys, or use macOS powermetrics manually.")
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
    args = ap.parse_args()

    random.seed(42)

    reuse_rate = 0.95 if args.scenario == "warm" else 0.0
    events = generate_events(args.n_inputs, reuse_rate)

    # Baseline (retraining-centric)
    base_cost, base_t = timed(
        baseline_with_work,
        events,
        args.baseline_train_cost,
        args.work_scale,
    )

    # FMA-style pipeline
    (fma_cost, cold_events), fma_t = timed(
        fma_with_work,
        events,
        1,
        args.fma_admit_cost,
        args.work_scale,
    )

    miss_rate = cold_events / args.n_inputs
    savings_pct = (1 - (fma_cost / base_cost)) * 100 if base_cost > 0 else 0.0
    
    # Energy measurement (CPU package joules via pyRAPL on Linux)
    baseline_energy = None
    fma_energy = None
    if energy_enabled:
        baseline_result = measure(lambda ev: run_baseline(ev, args.baseline_train_cost), events, "baseline")
        fma_result = measure(lambda ev: run_fma(ev, 1, args.fma_admit_cost), events, "fma")
        
        if baseline_result:
            baseline_energy = baseline_result["energy_joules"]
            print(f"[energy] baseline: {baseline_energy:.2f} joules")
        
        if fma_result:
            fma_energy = fma_result["energy_joules"]
            print(f"[energy] fma: {fma_energy:.2f} joules")
            
        if baseline_energy and fma_energy:
            energy_reduction = (1 - fma_energy / baseline_energy) * 100
            print(f"[energy] Energy reduction: {energy_reduction:.1f}%")

    print({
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
        "energy_enabled": energy_enabled,
        "baseline_energy": baseline_energy,
        "fma_energy": fma_energy,
    })

if __name__ == "__main__":
    main()