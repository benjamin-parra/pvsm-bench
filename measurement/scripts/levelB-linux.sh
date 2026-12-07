#!/usr/bin/env bash
# Nivel B Linux, desatendido: identidad, compress, STREAM, barrido corto. Termina con DONE y se apaga solo (+10 min).
set -uo pipefail
PK=$(cd "$(dirname "$0")/.." && pwd); V=${V:-x86-znver5}; OUT=$HOME/levelB; mkdir -p $OUT; exec > $OUT/run.log 2>&1
sudo apt-get update -q >/dev/null; sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q g++ numactl >/dev/null
{ date -u +%FT%TZ; TOK=$(curl -sf -m2 -X PUT http://169.254.169.254/latest/api/token -H 'X-aws-ec2-metadata-token-ttl-seconds: 60'); curl -sf -m2 -H "X-aws-ec2-metadata-token: $TOK" http://169.254.169.254/latest/meta-data/instance-type; echo; uname -a; lscpu; lscpu -C; numactl -H; } > $OUT/machine.txt 2>&1
echo "[compress] $(date -u +%T)"; g++ -O3 -march=native -o $OUT/cm $PK/src/compress_micro.cpp && $OUT/cm > $OUT/compress_micro.txt
echo "[stream] $(date -u +%T)"; bash $PK/scripts/stream-bw.sh $OUT/stream.csv
echo "[sweep] $(date -u +%T)"
setarch "$(uname -m)" -R python3 $PK/harness-src/scripts/run_matrix.py --bin $PK/$V/bin/pvsm_bench --matrix $PK/harness-src/protocol/levelB.txt --out $OUT/sweep.csv
echo "[done] $(date -u +%T)"; touch $OUT/DONE; if [ -n "${POWER_OFF_AT_END:-}" ]; then sudo shutdown -P +10; fi
