import argparse, random
from fma_demo.synth_patient_stream import generate_events
from fma_demo.baseline_traditional import run_baseline
from fma_demo.fma_pipeline import run_fma
from fma_demo.metrics import timed

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", choices=["warm","cold"], default="warm")
    ap.add_argument("--n_inputs", type=int, default=1000)
    ap.add_argument("--baseline_train_cost", type=int, default=10000)
    ap.add_argument("--fma_admit_cost", type=int, default=50)
    args = ap.parse_args()

    random.seed(42)

    reuse_rate = 0.95 if args.scenario == "warm" else 0.0
    events = generate_events(args.n_inputs, reuse_rate)

    # Baseline (retraining-centric)
    base_cost, base_t = timed(
        run_baseline,
        events,
        args.baseline_train_cost
    )

    # FMA-style pipeline
    (fma_cost, cold_events), fma_t = timed(
        run_fma,
        events,
        1,
        args.fma_admit_cost
    )

    miss_rate = cold_events / args.n_inputs
    savings_pct = (1 - (fma_cost / base_cost)) * 100 if base_cost > 0 else 0.0

    print({
        "scenario": args.scenario,
        "n_inputs": args.n_inputs,
        "baseline_train_cost": args.baseline_train_cost,
        "fma_admit_cost": args.fma_admit_cost,
        "baseline_cost": base_cost,
        "fma_cost": fma_cost,
        "fma_cold_events": cold_events,
        "miss_rate": miss_rate,
        "savings_pct": savings_pct,
        "baseline_time_s": base_t,
        "fma_time_s": fma_t
    })

if __name__ == "__main__":
    main()