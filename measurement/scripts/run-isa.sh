#!/usr/bin/env bash
# run-isa.sh <paquete> <salida> [matriz]  -- en la instancia, lanzado por orchestrate.sh. Compila las dos variantes, aplica la
# compuerta de instrucciones y mide la matriz alternando binarios por ronda. Marcas: STAGE, DONE, FAIL.
set -uo pipefail
PK=$(cd "$1" && pwd); OUT=$2; MAT=${3:-}; I=$PK/isa; MAT=${MAT:-$I/T11b_isa.txt}
mkdir -p "$OUT"; exec > "$OUT/run.log" 2>&1
date -u +%FT%TZ > "$OUT/machine.txt"   # orchestrate.sh needs it to verify the copy, also after an early FAIL
stage() { echo "[stage] $1 $(date -u +%T)"; echo "$1" > "$OUT/STAGE"; }
fail()  { echo "[FAIL] $1"; cp "$HOME"/w/*.log "$OUT/" 2>/dev/null; touch "$OUT/FAIL"; if [ -n "${POWER_OFF_AT_END:-}" ]; then sudo shutdown -P +5; fi; exit 1; }
# With prebuilt binaries in isa/bin (taken from the smoke run) the instance only installs runtime packages: no paid build time.
stage apt
PRE=; [ -x "$I/bin/pvsm_bench-avx512" ] && [ -x "$I/bin/pvsm_bench-avx2" ] && PRE=1
if [ -n "$PRE" ]; then PKGS="numactl binutils python3 libtbb12 libgomp1 libatomic1"
else PKGS="gcc-14 g++-14 cmake ninja-build git numactl binutils python3 libtbb-dev"; fi
sudo apt-get update -q >/dev/null 2>&1
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q $PKGS >/dev/null 2>&1 || fail apt
export CC=gcc-14 CXX=g++-14
stage fuentes
mkdir -p ~/src ~/w/out && tar xzf "$I/src.tar.gz" -C ~/src || fail fuentes
cp "$MAT" "$OUT/matrix.txt"
if [ -n "$PRE" ]; then
  stage "binarios precompilados"
  cp "$I"/bin/pvsm_bench-* ~/w/out/
  n512=$(objdump -d --no-show-raw-insn ~/w/out/pvsm_bench-avx512 | grep -cE '%zmm|%k[0-7]' || true)
  n2=$(objdump -d --no-show-raw-insn ~/w/out/pvsm_bench-avx2 | grep -cE '%zmm|%k[0-7]' || true)
  echo "gate avx512: instrucciones AVX-512 = $n512"; echo "gate avx2: instrucciones AVX-512 = $n2"
  [ "$n2" -eq 0 ] && [ "$n512" -gt 0 ] || fail gate
else
  git clone -q --depth 1 -b 1.4.0 https://github.com/google/highway ~/src/highway || fail highway-clone
  for v in avx512 avx2; do
    stage "build $v"
    bash "$I/isa-build.sh" ~/src/bench ~/src/PVSM-release ~/src/highway ~/w znver5 $v || fail "build $v"
  done
  cp ~/w/cmake-*.log "$OUT/"; mkdir -p "$OUT/bin" && cp ~/w/out/pvsm_bench-* "$OUT/bin/"
fi
{ date -u +%FT%TZ
  TOK=$(curl -sf -m2 -X PUT http://169.254.169.254/latest/api/token -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' || true)
  [ -n "$TOK" ] && echo "instance-type=$(curl -sf -m2 -H "X-aws-ec2-metadata-token: $TOK" http://169.254.169.254/latest/meta-data/instance-type)"
  uname -a; lscpu; numactl -H; g++-14 --version | head -1
  echo "thp=$(cat /sys/kernel/mm/transparent_hugepage/enabled 2>/dev/null)"
  for v in avx512 avx2; do sha256sum ~/w/out/pvsm_bench-$v; ~/w/out/pvsm_bench-$v --version; done
  grep '^gate' "$OUT/run.log"; } >> "$OUT/machine.txt" 2>&1
export PVSM_BENCH_INSTANCE=$(grep -m1 '^instance-type=' "$OUT/machine.txt" | cut -d= -f2)
rounds=$(awk '/^#@ processes/{print $3}' "$MAT")
bad=0
for ((r=0; r<rounds; r++)); do
  order="avx512 avx2"; [ $((r % 2)) -eq 1 ] && order="avx2 avx512"
  for v in $order; do
    stage "round $r $v"
    python3 ~/src/bench/harness/scripts/run_matrix.py --bin ~/w/out/pvsm_bench-$v --matrix "$OUT/matrix.txt" --rounds $r:$((r+1)) \
      --out "$OUT/T11b_$v.csv" 2>> "$OUT/T11b_$v.log" || { bad=1; echo "[warn] fallos en ronda $r $v"; }
  done
done
for v in avx512 avx2; do echo "$v filas=$(( $(wc -l < "$OUT/T11b_$v.csv") - 1 ))"; done
echo "fallos=$bad"
stage done; touch "$OUT/DONE"; if [ -n "${POWER_OFF_AT_END:-}" ]; then sudo shutdown -P +10; fi
