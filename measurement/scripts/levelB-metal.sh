#!/usr/bin/env bash
# Nivel B metal (m8azn.metal-12xl): RAPL legible?, STREAM, energia de una celda PVSM vs ips4o. Se apaga solo (+10 min).
set -uo pipefail
PK=$(cd "$(dirname "$0")/.." && pwd); V=${V:-x86-znver5}; OUT=$HOME/levelB; mkdir -p $OUT; exec > $OUT/run.log 2>&1
sudo apt-get update -q >/dev/null; sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q g++ numactl >/dev/null
{ date -u +%FT%TZ; TOK=$(curl -sf -m2 -X PUT http://169.254.169.254/latest/api/token -H 'X-aws-ec2-metadata-token-ttl-seconds: 60'); curl -sf -m2 -H "X-aws-ec2-metadata-token: $TOK" http://169.254.169.254/latest/meta-data/instance-type; echo; uname -a; lscpu; numactl -H; } > $OUT/machine.txt 2>&1
{ ls -la /sys/class/powercap/ 2>&1; for f in /sys/class/powercap/*/name /sys/class/powercap/*/energy_uj; do echo "$f: $(cat $f 2>&1)"; done; ls /sys/class/hwmon/*/name 2>/dev/null | xargs -r cat; cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>&1; } > $OUT/rapl_probe.txt 2>&1
echo "[compress] $(date -u +%T)"; g++ -O3 -march=native -o $OUT/cm $PK/src/compress_micro.cpp && $OUT/cm > $OUT/compress_micro.txt
echo "[stream] $(date -u +%T)"; bash $PK/scripts/stream-bw.sh $OUT/stream.csv
echo "[energy] $(date -u +%T)"
cat > $OUT/e.matrix <<'EOM'
#@ reps 5
#@ warmup 1
#@ processes 1
#@ launcher numactl --interleave=all
#@ env OMP_PROC_BIND=spread
#@ env OMP_PLACES=cores
#@ env OMP_WAIT_POLICY=passive
EOM
esum() { cat /sys/class/powercap/*/energy_uj 2>/dev/null | paste -sd+ | bc 2>/dev/null || echo NA; }
sudo apt-get install -y -q bc >/dev/null 2>&1
echo "algo,joules_pkg_domains,seconds" > $OUT/energy.csv
E0=$(esum); sleep 10; E1=$(esum); echo "idle,$(( (E1-E0) )),10" >> $OUT/energy.csv
for a in pvsm ips4o xss_omp; do
  { cat $OUT/e.matrix; echo "$a u32 uniform 2^27 phys"; } > $OUT/e_$a.matrix
  E0=$(esum); T0=$(date +%s.%N)
  setarch "$(uname -m)" -R python3 $PK/harness-src/scripts/run_matrix.py --bin $PK/$V/bin/pvsm_bench --matrix $OUT/e_$a.matrix --out $OUT/e_$a.csv > /dev/null 2>&1
  T1=$(date +%s.%N); E1=$(esum); echo "$a,$(( E1-E0 )),$(echo "$T1-$T0" | bc)" >> $OUT/energy.csv
done
echo "[done] $(date -u +%T)"; touch $OUT/DONE; if [ -n "${POWER_OFF_AT_END:-}" ]; then sudo shutdown -P +10; fi
