#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python src/download.py
python src/clean.py
python src/analysis.py > /dev/null
echo "Done: charts/ and data/processed/ updated."
