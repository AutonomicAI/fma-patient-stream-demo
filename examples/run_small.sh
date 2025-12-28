#!/usr/bin/env bash
set -euo pipefail

# From repo root or examples/ directory, make src/ importable
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="$REPO_ROOT/src:${PYTHONPATH:-}"

python3 -m fma_demo.run --scenario warm
