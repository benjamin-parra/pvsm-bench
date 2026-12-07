#!/usr/bin/env bash
# perf-counters.sh <salida-dir> <paquete>: INTENTO de medir trafico a DRAM (para el roofline) con contadores. No falla la campana si
# no hay perf o los eventos no existen: guarda `perf list` completo para el analisis posterior y lo que se pueda medir.
OUT=$1/perf; PK=$2; BIN=$PK/x86-znver5/bin/pvsm_bench; mkdir -p "$OUT"
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q linux-tools-common "linux-tools-$(uname -r)" >/dev/null 2>&1 || sudo apt-get install -y -q linux-tools-aws >/dev/null 2>&1
PERF=$(command -v perf || ls /usr/lib/linux-tools/*/perf 2>/dev/null | head -1)
[ -n "$PERF" ] || { echo "sin perf" > "$OUT/NO_PERF"; exit 0; }
echo 0 | sudo tee /proc/sys/kernel/perf_event_paranoid >/dev/null 2>&1
"$PERF" list > "$OUT/perf_list.txt" 2>&1
# candidatos: trafico de memoria del data fabric / UMC y fallos de L3; se toma lo que el kernel exponga
"$PERF" list 2>/dev/null | grep -i -E 'amd_df|amd_umc|umc_|l3_miss|dram|data_fabric' | sed 's/^ *//' | cut -d' ' -f1 | sort -u > "$OUT/candidate_events.txt"
EV=$(grep -E '^(amd_df|amd_umc)' "$OUT/candidate_events.txt" | head -12 | tr '\n' ',' | sed 's/,$//')
[ -n "$EV" ] || EV="cache-misses,cache-references,instructions,cycles"
echo "eventos: $EV" > "$OUT/events_used.txt"
export OMP_PROC_BIND=spread OMP_PLACES=cores OMP_WAIT_POLICY=active
for a in pvsm ips4o xss_omp; do
  for t in u32 u64; do
    n=$([ $t = u32 ] && echo 134217728 || echo 134217728)
    timeout 300 sudo -E "$PERF" stat -a -x, -e "$EV" -o "$OUT/stat_${a}_${t}.csv" -- \
      numactl --interleave=all "$BIN" --algo $a --type $t --dist uniform --n $n --threads 48 --reps 3 --warmup 1 --seed 0 --csv "$OUT/run_${a}_${t}.csv" > "$OUT/run_${a}_${t}.log" 2>&1
  done
done
# 1 ciclo de reposo, para restar el fondo
timeout 60 sudo "$PERF" stat -a -x, -e "$EV" -o "$OUT/stat_idle.csv" -- sleep 10 > /dev/null 2>&1
exit 0
