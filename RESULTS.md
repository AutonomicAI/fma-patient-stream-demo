Platform: Apple Silicon macOS
Measurement method: powermetrics (avg power × runtime)

| Path      | Avg Power | Runtime | Qualitative Energy |
| --------- | --------- | ------- | ------------------ |
| Baseline  | ~7–8 W    | ~58 s   | High               |
| FMA-style | ~1–2 W    | < 1 s   | Very Low           |


## Measurement Commands

The following commands were used to produce the results above on Apple Silicon macOS.

### Power sampling (Terminal A)

```bash
sudo powermetrics -i 1000 --show-process-energy > powermetrics_baseline.txt
```

### Baseline run (Terminal B)

```bash
python3 run_mac.py --mode baseline --work_scale 2000
```

Stop `powermetrics` after the run completes, then repeat for the FMA-style path:

```bash
sudo powermetrics -i 1000 --show-process-energy > powermetrics_fma.txt
python3 run_mac.py --mode fma --work_scale 2000
```

### Energy estimation

Energy is estimated conservatively as:

```
energy_joules ≈ average_cpu_watts × runtime_seconds
```

Average CPU power is taken from the `CPU Power` line in the corresponding `powermetrics` output, and runtime is reported by the runner script.

These commands are intentionally simple to support reproducibility on similar Apple Silicon systems.
