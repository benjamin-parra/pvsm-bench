#!/usr/bin/env bash
# run-campaign.sh <paquete> <salida> [lista-de-tiers]   -- en la instancia, desatendido.
# Etapas visibles en <salida>/run.log como "[stage] ..."; marcas: CURRENT (tier en curso), DONE, FAIL.
# Termina con DONE y se apaga solo (+10 min); ante un error, FAIL y apagado en +5 min.
set -uo pipefail
PK=$(cd "$1" && pwd); OUT=$2; ORDER=${3:-$PK/harness-src/protocol/x86/ORDER.txt}
V=${V:-x86-znver5}; MAT=$PK/harness-src/protocol/x86
mkdir -p "$OUT"; exec > "$OUT/run.log" 2>&1
stage() { echo "[stage] $1 $(date -u +%T)"; echo "$1" > "$OUT/STAGE"; }
fail()  { echo "[FAIL] $1"; touch "$OUT/FAIL"; if [ -n "${POWER_OFF_AT_END:-}" ]; then sudo shutdown -P +5; fi; exit 1; }
RAPL=/sys/class/powercap/intel-rapl:0
idle_w() {  # idle_w <etiqueta>: potencia media del paquete en 5 s sin carga
  [ -r $RAPL/energy_uj ] || return 0
  local a b; a=$(cat $RAPL/energy_uj); sleep 5; b=$(cat $RAPL/energy_uj)
  echo "$1,$(date -u +%FT%TZ),$(( (b>a ? b-a : 0) )),5" >> "$OUT/idle.csv"
}

stage setup
if [ -z "${SKIP_SETUP:-}" ]; then
  sudo apt-get update -q >/dev/null 2>&1
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q g++ numactl python3 >/dev/null 2>&1 || fail "apt"
  sudo chmod a+r $RAPL/energy_uj $RAPL/max_energy_range_uj 2>/dev/null || true
fi
{ date -u +%FT%TZ
  TOK=$(curl -sf -m2 -X PUT http://169.254.169.254/latest/api/token -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' || true)
  [ -n "$TOK" ] && echo "instance-type=$(curl -sf -m2 -H "X-aws-ec2-metadata-token: $TOK" http://169.254.169.254/latest/meta-data/instance-type)"
  uname -a; lscpu; numactl -H
  echo "thp=$(cat /sys/kernel/mm/transparent_hugepage/enabled 2>/dev/null) aslr=$(cat /proc/sys/kernel/randomize_va_space 2>/dev/null)"
  echo "governor=$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null || echo no-expuesto)"
  echo "rapl_readable=$([ -r $RAPL/energy_uj ] && cat $RAPL/energy_uj >/dev/null 2>&1 && echo yes || echo no)"
  sha256sum $PK/$V/bin/pvsm_bench; $PK/$V/bin/pvsm_bench --version; } > "$OUT/machine.txt" 2>&1
export PVSM_BENCH_INSTANCE=$(grep -m1 '^instance-type=' "$OUT/machine.txt" | cut -d= -f2)

stage prelude
g++ -O3 -march=native -o "$OUT/cm" "$PK/src/compress_micro.cpp" && "$OUT/cm" > "$OUT/compress_micro.txt" || echo "[warn] compress_micro"
[ -z "${SKIP_STREAM:-}" ] && { bash "$PK/scripts/stream-bw.sh" "$OUT/stream.csv" || echo "[warn] stream"; }
echo "label,utc,uj,seconds" > "$OUT/idle.csv"; idle_w prelude

while read -r t; do
  [ -z "$t" ] && continue; case "$t" in \#*) continue;; esac
  bin=$PK/$V/bin/pvsm_bench; case "$t" in *avx2*) bin=$PK/${V}-avx2/bin/pvsm_bench;; esac
  case "$t" in PERF_*) echo "$t" > "$OUT/CURRENT"; stage "tier ${t%.txt}"; timeout 900 bash "$PK/scripts/perf-counters.sh" "$OUT" "$PK"; echo "[tier] $t rc=$?"; continue;; esac
  echo "$t" > "$OUT/CURRENT"; stage "tier ${t%.txt}"
  idle_w "before_${t%.txt}"
  python3 "$PK/harness-src/scripts/run_matrix.py" --bin "$bin" --matrix "$MAT/$t" --out "$OUT/${t%.txt}.csv" 2> "$OUT/${t%.txt}.log"
  rc=$?; echo "[tier] $t rc=$rc rows=$(( $(wc -l < "$OUT/${t%.txt}.csv" 2>/dev/null || echo 1) - 1 ))"
  idle_w "after_${t%.txt}"
done < "$ORDER"

stage done; touch "$OUT/DONE"
if [ -n "${POWER_OFF_AT_END:-}" ]; then sudo shutdown -P +10; fi
exit 0
