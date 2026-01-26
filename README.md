# fma-patient-stream-demo
Demonstration of the Function Model Architecture for patient vital sign instrument data collection

    •	“baseline_train_cost models retraining/validation/redeploy overhead”
    •	“fma_admit_cost models delta admission + validation”

# clone the repo

git clone https://github.com/<your-org>/fma-patient-stream-demo.git
cd fma-patient-stream-demo

# make helper scripts executable

chmod +x examples/run_small.sh
chmod +x examples/run_bigger.sh

# run a quick warm-path demo

./examples/run_small.sh

# run a larger warm-path demo

./examples/run_bigger.sh

OPTIONAL: run directly with Python

python3 -m fma_demo.run \
 --scenario warm \
 --n_inputs 200000 \
 --baseline_train_cost 10000 \
 --fma_admit_cost 50

# fma-patient-stream-demo

This repository demonstrates the **Function / Functor Model Architecture (FMA)** using a patient vital-sign event stream as a concrete, reproducible workload.

The goal of the demo is **not** to present a full production functor runtime, but to *operationalize and measure the computational behavior* of the Functor Model idea:

> **Separate admission (learning) from dispatch (inference), so repeated work is eliminated rather than accelerated.**

This structural change collapses runtime and energy consumption under identical workloads.

---

## Conceptual Overview

Traditional ML systems intertwine:
- representation
- restriction
- inference

into a single trained artifact. As a result, *every inference pays the full cost of the model*, even when the input structure has been seen before.

This demo contrasts that approach with an **FMA-style pipeline**:

- **Baseline path** models a retraining / validation / redeploy cycle when new input structure appears
- **FMA path** models a one-time *admission cost*, followed by O(1)-style dispatch via structure-preserving reuse

### Cost model

The demo uses abstract cost units that correspond to real compute:

- `baseline_train_cost` models retraining, validation, and redeploy overhead
- `fma_admit_cost` models delta admission + validation only

These abstract costs are intentionally mapped to **real CPU work** so that:
- wall-clock time becomes measurable
- energy usage can be estimated via system power

---

## What This Demo Shows (and What It Does Not)

**This demo *does show***:
- Structural elimination of repeated inference work
- Large runtime collapse under identical workloads
- Corresponding reduction in system energy usage
- Behavior consistent with Functor Model theory

**This demo does *not* claim***:
- A complete generalized functor runtime
- GPU or accelerator benchmarks
- Cross-architecture universality

It is best described as a **Functor-behavior prototype**: a faithful simulation of the computational consequences of functorial structure.

---

## Running the Demo

### Clone the repo

```bash
git clone https://github.com/<your-org>/fma-patient-stream-demo.git
cd fma-patient-stream-demo
```

### Make helper scripts executable

```bash
chmod +x examples/run_small.sh
chmod +x examples/run_bigger.sh
```

### Run a quick warm-path demo

```bash
./examples/run_small.sh
```

### Run a larger warm-path demo

```bash
./examples/run_bigger.sh
```

---

## Running Directly with Python

```bash
python3 -m fma_demo.run \
  --scenario warm \
  --n_inputs 200000 \
  --baseline_train_cost 10000 \
  --fma_admit_cost 50
```

---

## macOS Energy Measurement (Apple Silicon)

Apple Silicon does **not** expose Intel RAPL counters. On macOS, energy is estimated as:

```
energy_joules ≈ average_cpu_watts × runtime_seconds
```

### Measurement procedure

1. Start power sampling in one terminal:

```bash
sudo powermetrics -i 1000 --show-process-energy > powermetrics.txt
```

2. In another terminal, run baseline and FMA **separately** for clean sampling:

```bash
python3 run_mac.py --mode baseline --work_scale 2000
python3 run_mac.py --mode fma --work_scale 2000
```

3. Extract `CPU Power` (watts) from `powermetrics.txt`
4. Multiply by the printed runtime to estimate joules

This method demonstrates a **large drop in sustained CPU power and runtime** between baseline and FMA execution, consistent with Functor Model theory.

---

## Linux Energy Measurement (Intel)

On Linux systems with Intel RAPL exposed, joule-level measurements can be collected using `pyRAPL` via `run.py`.

The Linux and macOS runners are intentionally separated to reflect platform-specific energy instrumentation.

---

## Why This Matters

The energy savings shown here do **not** depend on faster hardware or accelerators.

They arise because:

> *Eliminated work consumes zero energy.*

This is the core insight behind Function and Functor Models, and why they enable:
- lower energy AI
- lower latency inference
- viable on-device and edge deployment
- reduced cloud dependency

---

## Status

This repository is a **research and architectural prototype** intended to:
- validate Functor Model behavior
- measure energy consequences
- support further development and discussion

Production-grade functor runtimes and domain-specific implementations are natural next steps.