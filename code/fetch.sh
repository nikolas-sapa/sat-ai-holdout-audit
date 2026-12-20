#!/usr/bin/env bash
# Fetch the public inputs for the SAT Competition 2026 AI-track audit.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/data"
mkdir -p "$DATA"
curl -sL --max-time 120 -o "$DATA/scores.csv" "https://satcompetition.github.io/2026/downloads/scores.csv"
curl -sL --max-time 120 -o "$DATA/gbd.html" "https://benchmark-database.de/?track=main_2026"
curl -sL --max-time 600 -o "$DATA/green.tar.xz" "https://satcompetition.github.io/2026/downloads/solvers/green.tar.xz"
mkdir -p "$DATA/green_src"
tar -xJf "$DATA/green.tar.xz" -C "$DATA/green_src"
( cd "$DATA" && shasum -a 256 scores.csv gbd.html green.tar.xz > SHA256SUMS )
cat "$DATA/SHA256SUMS"
