"""macOS energy measurement helpers.

Apple Silicon does not expose Intel RAPL counters, so joule-level measurement is
usually done as an estimate:

    energy_joules ~= avg_cpu_watts * runtime_seconds

where avg_cpu_watts is sampled using (newer macOS):
    sudo powermetrics -i 1000 --show-process-energy

This module intentionally does not execute powermetrics (it requires sudo and is
best run as a separate terminal process).
"""

from __future__ import annotations


def instructions_text() -> str:
    return (
        "macOS energy estimate: run powermetrics in a separate terminal and compute "
        "joules ~= avg_cpu_watts * runtime_seconds.\n"
        "Example (newer macOS):\n"
        "  sudo powermetrics -i 1000 --show-process-energy > powermetrics.txt\n"
        "Then run:\n"
        "  python3 run_mac.py --mode baseline ...\n"
        "  python3 run_mac.py --mode fma ...\n"
    )
