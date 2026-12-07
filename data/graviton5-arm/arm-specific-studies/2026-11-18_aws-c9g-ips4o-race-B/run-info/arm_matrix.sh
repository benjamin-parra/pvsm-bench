#!/usr/bin/env bash
# arm_matrix.sh [full|mini|iso]: runs on the Graviton5 instance. Static aarch64 binaries of ips4o_stress.cpp (three variants of IPS4o commit
# 08a5b92: orig = as shipped, p1 = every atomic of bucket_pointers.hpp sequentially consistent, p2 = original orders plus two full fences)
# sorted again and again, each output verified. One log per row of the matrix in ~/res/. Same environment as the campaign:
# numactl --interleave=all, OMP_PROC_BIND=spread, OMP_PLACES=cores, OMP_WAIT_POLICY=active.
set -uo pipefail
MODE=${1:-full}; mkdir -p ~/res; B=~/bin
export OMP_PROC_BIND=spread OMP_PLACES=cores OMP_WAIT_POLICY=active
run() {  # run <label> <variant> <type> <dist> <n> <threads> <launches> <iterations>
  local label=$1 v=$2 t=$3 d=$4 n=$5 th=$6 L=$7 it=$8
  echo "[stage] $label $(date -u +%T)"; : > ~/res/$label.log
  for s in $(seq 1 "$L"); do
    echo "# launch=$s variant=$v type=$t dist=$d n=$n threads=$th iterations=$it seed=$s" >> ~/res/$label.log
    timeout 1500 numactl --interleave=all "$B/stress_${v}_arm" "$t" "$d" "$n" "$th" "$it" "$s" >> ~/res/$label.log 2>&1
  done
  echo "[done] $label wrong_lines=$(grep -c '^WRONG' ~/res/$label.log) summaries=$(grep -c '^RESUMEN' ~/res/$label.log)"
}
if [ "$MODE" = mini ]; then
  run mini_orig orig u64 normal 16777216 64 2 5
elif [ "$MODE" = iso ]; then
  # which of the two fences matters? p3 = reader side only, p4 = writer side only, p2 = both, orig = none; 400 sorts each
  N27=134217728
  run I1_orig_n27_T64 orig u64 normal $N27 64 10 40
  run I2_p2_n27_T64   p2   u64 normal $N27 64 10 40
  run I3_p3_n27_T64   p3   u64 normal $N27 64 10 40
  run I4_p4_n27_T64   p4   u64 normal $N27 64 10 40
else
  N27=134217728; N24=16777216
  run A_orig_n27_T64   orig u64 normal  $N27 64 5 20
  run B_p2_n27_T64     p2   u64 normal  $N27 64 5 20
  run C_p1_n27_T64     p1   u64 normal  $N27 64 5 20
  run D_orig_n27_T16   orig u64 normal  $N27 16 5 10
  run E_orig_n24_T64   orig u64 normal  $N24 64 5 60
  run F_orig_n27_unif  orig u64 uniform $N27 64 5 20
  OMP_WAIT_POLICY=passive OMP_PROC_BIND=false run G_orig_n27_T64_passive orig u64 normal $N27 64 5 20
fi
touch ~/BUILD_DONE
