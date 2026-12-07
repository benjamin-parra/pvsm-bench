#!/usr/bin/env bash
# Alternates the two library variants (base / shuf) over several rounds, so drift hits both equally.
# usage: shuf_experiment.sh <pkg dir with base-<march>/ and shuf-<march>/> <march> <matrix> <outdir> [rounds]
set -uo pipefail
PKG=$1; M=$2; MAT=$3; OUT=$4; R=${5:-3}; mkdir -p "$OUT"
H=$(cd "$(dirname "$0")/.." && pwd)
echo "[start] $(date -Is) host=$(hostname) cpus=$(taskset -cp $$ 2>/dev/null | cut -d: -f2)" >> "$OUT/progress.log"
for r in $(seq 1 "$R"); do
  if (( r % 2 )); then ORDER="base shuf"; else ORDER="shuf base"; fi
  sed "s/^#@ order_seed .*/#@ order_seed $((20261104 + r))/" "$MAT" > "$OUT/matrix-r$r.txt"
  for V in $ORDER; do
    timeout 3h python3 "$H/scripts/run_matrix.py" --bin "$PKG/$V-$M/bin/pvsm_bench" --matrix "$OUT/matrix-r$r.txt" --out "$OUT/S1-$V-r$r.csv" < /dev/null > "$OUT/S1-$V-r$r.log" 2>&1
    echo "[done] $V r$r rc=$? $(date -Is)" >> "$OUT/progress.log"
  done
done
echo "[end] $(date -Is)" >> "$OUT/progress.log"; touch "$OUT/DONE"
