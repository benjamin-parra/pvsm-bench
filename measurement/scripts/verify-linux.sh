#!/usr/bin/env bash
# En la instancia Linux x86, ANTES de medir: identidad de la maquina, microbench de compress y smoke del harness.
# Uso: verify-linux.sh <dir-paquete> [x86-znver5|x86-x86-64-v4]
set -euo pipefail
PK=$(cd "${1:-.}" && pwd); V=${2:-x86-znver5}; OUT=$HOME/verify-$(date -u +%FT%H%M); mkdir -p "$OUT"
{ date -u +%FT%TZ; TOK=$(curl -sf -m 2 -X PUT http://169.254.169.254/latest/api/token -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' || true)
  [ -n "$TOK" ] && curl -sf -m 2 -H "X-aws-ec2-metadata-token: $TOK" http://169.254.169.254/latest/meta-data/instance-type; echo
  uname -a; lscpu; (cd "$PK" && sha256sum $V/bin/pvsm_bench) ; } > "$OUT/machine.txt" 2>&1
grep -q avx512f /proc/cpuinfo || { echo "SIN AVX-512: instancia equivocada" | tee -a "$OUT/machine.txt"; exit 1; }
g++ -O3 -march=native -o "$OUT/compress_micro" "$PK/src/compress_micro.cpp"
"$OUT/compress_micro" | tee "$OUT/compress_micro.txt"
echo "--- esperado: Cascade Lake mem~6.3 vs reg~6.0 ciclos; Zen 4 mem 54 vs reg 3.3. Si mem >> reg, xss AVX-512 NO es justo aqui."
mkdir -p "$OUT/h"; cd "$PK"
setarch "$(uname -m)" -R python3 harness-src/scripts/run_matrix.py --bin "$PK/$V/bin/pvsm_bench" \
   --matrix harness-src/protocol/smoke.txt --out "$OUT/smoke.csv" > "$OUT/smoke.log" 2>&1
python3 - "$OUT/smoke.csv" <<'PY'
import csv,sys,collections
r=list(csv.DictReader(open(sys.argv[1])))
print("filas",len(r),"verified",collections.Counter(x["verified"] for x in r),"hwy_best",{x["hwy_best"] for x in r},"hwy_static",{x["hwy_static"] for x in r})
PY
echo "-> $OUT"
