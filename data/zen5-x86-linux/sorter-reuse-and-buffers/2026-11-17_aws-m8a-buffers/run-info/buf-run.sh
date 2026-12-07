#!/usr/bin/env bash
# buf-run.sh <x86> <instance-type> <usd-per-hour> [mini]: barrido de los buffers L1/L2 del arbol de VMM (merge_bench, UN hilo) en
# una instancia chica: compila el banco, corre una matriz por par (L1,L2) mas la base sin override (al inicio y al final), trae
# los resultados y TERMINA. Con 'mini' corre solo 2 pares y 1 proceso (prueba de humo).
# Failsafes: apagado interno (+90 min, terminate), deadman de AWS (+95 min), guardia local (watchdog.sh, 100 min para chicas),
# plazo de espera (70 min) con rescate, y nunca termina sin copia verificada (rc=2: queda viva hasta el apagado interno).
set -uo pipefail
ARCH=$1; ITYPE=$2; PRICE=$3; MODE=${4:-full}
export AWS_PROFILE=pvsm AWS_REGION=us-east-2
case "$ARCH" in
  x86) AMIP=amd64; MARCH=znver5; TAG=m8a-buffers;;
  *) echo "arch: x86"; exit 1;;
esac
AMI=$(aws ssm get-parameter --name /aws/service/canonical/ubuntu/server/24.04/stable/current/$AMIP/hvm/ebs-gp3/ami-id --query 'Parameter.Value' --output text)
SG=sg-07a9cf0d00036a7a8; KEY=$HOME/.ssh/pvsm.pem; HERE=$(cd "$(dirname "$0")" && pwd); BENCH=$(dirname "$HERE")
REL=${PVSM_REL:?PVSM_REL: copia limpia de release/0.1.0 (git archive)}
OUT=$BENCH/results/2026-11-17_aws-$TAG; mkdir -p "$OUT"
SSHO=(-i "$KEY" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=6 -o BatchMode=yes)
ID=""; IP=""; TERMINATED=0; KEEP=0; T0=$(date +%s)
log() { echo "[$(date '+%T')] $*"; }
cost() { awk -v s=$(( $(date +%s) - T0 )) -v p="$PRICE" 'BEGIN{printf "%.2f", s/3600*p}'; }
rssh() { ssh "${SSHO[@]}" ubuntu@"${IP}" "$@"; }
pull() { [ -n "$IP" ] && scp -q -r "${SSHO[@]}" ubuntu@${IP}:res/. "$OUT/" 2>/dev/null; scp -q "${SSHO[@]}" ubuntu@${IP}:build.log "$OUT/" 2>/dev/null; true; }
terminate() { [ -n "$ID" ] || return 0
  aws ec2 terminate-instances --instance-ids "$ID" --query 'TerminatingInstances[0].CurrentState.Name' --output text
  "$HERE/deadman.sh" "$ID" cancel >/dev/null 2>&1
  timeout 900 aws ec2 wait instance-terminated --instance-ids "$ID" && TERMINATED=1
  log "terminada=$TERMINATED; vivas: $(aws ec2 describe-instances --filters Name=instance-state-name,Values=pending,running,stopping --query 'length(Reservations[].Instances[])' --output text)"; }
cleanup() { if [ -n "$ID" ] && [ "$TERMINATED" -eq 0 ] && [ "$KEEP" -eq 0 ]; then log "RESCATE: copio lo que haya y termino"; pull; terminate; fi; log "FIN costo_estimado=$(cost) USD"; }
trap cleanup EXIT
log "lanzando $ITYPE $AMIP (march=$MARCH)"
printf '#!/bin/bash\nshutdown -P +90\n' > /tmp/udm-$$.sh
ID=$(aws ec2 run-instances --image-id "$AMI" --instance-type "$ITYPE" --key-name pvsm --security-group-ids "$SG" --instance-initiated-shutdown-behavior terminate \
  --block-device-mappings '[{"DeviceName":"/dev/sda1","Ebs":{"VolumeSize":30,"VolumeType":"gp3","DeleteOnTermination":true}}]' \
  --user-data "file:///tmp/udm-$$.sh" --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=merge-$ARCH}]" --query 'Instances[0].InstanceId' --output text) || { log "run-instances fallo"; exit 1; }
log "id=$ID guard_apagado=90min"
"$HERE/deadman.sh" "$ID" 95 || log "ATENCION: no pude programar el deadman; queda el apagado interno"
timeout 300 aws ec2 wait instance-running --instance-ids "$ID" || { log "no llego a running"; exit 1; }
IP=$(aws ec2 describe-instances --instance-ids "$ID" --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
ok=0; for i in $(seq 1 50); do rssh 'echo up' >/dev/null 2>&1 && { ok=1; break; }; sleep 6; done; [ $ok -eq 1 ] || { log "ssh no respondio en 5 min"; exit 1; }
log "ssh arriba ip=$IP"
D=/tmp/mrgsrc-$$-$ARCH; mkdir -p $D && cp -r "$BENCH/harness" "$BENCH/cmake" $D/ && rm -f $D/harness/*.orig $D/harness/*.pre-*
tar czf - -C $D . | rssh 'mkdir -p src/bench && tar xzf - -C src/bench' || { log "copia del banco fallo"; exit 1; }
tar czf - -C "$REL" . | rssh 'mkdir -p src/pvsm && tar xzf - -C src/pvsm' || { log "copia de PVSM fallo"; exit 1; }
scp -q "${SSHO[@]}" "$HERE/pkg/m4loop.sh" ubuntu@${IP}:m4loop.sh || { log "copia de m4loop fallo"; exit 1; }
cat > /tmp/mrgb-$$.sh <<EOS
set -uo pipefail
exec > ~/build.log 2>&1
mkdir -p ~/res; echo "[stage] apt \$(date -u +%T)"
sudo DEBIAN_FRONTEND=noninteractive apt-get update -q >/dev/null
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q build-essential gcc-14 g++-14 cmake ninja-build git curl ca-certificates python3 numactl >/dev/null || { echo FAIL apt; exit 1; }
export CC=gcc-14 CXX=g++-14
echo "[stage] highway \$(date -u +%T)"
git clone -q --depth 1 -b 1.4.0 https://github.com/google/highway ~/hwy-src && cmake -S ~/hwy-src -B ~/hwy-src/build -G Ninja -DCMAKE_BUILD_TYPE=Release \\
  -DCMAKE_INSTALL_PREFIX=/opt/hwy -DHWY_ENABLE_CONTRIB=ON -DBUILD_SHARED_LIBS=OFF -DCMAKE_POSITION_INDEPENDENT_CODE=ON -DHWY_ENABLE_TESTS=OFF -DHWY_ENABLE_EXAMPLES=OFF >/dev/null && \\
  sudo cmake --build ~/hwy-src/build --target install >/dev/null || { echo FAIL highway; exit 1; }
echo "[stage] build \$(date -u +%T)"
cmake -S ~/src/bench/harness -B ~/b -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH=/opt/hwy -DFETCHCONTENT_SOURCE_DIR_PVSM=~/src/pvsm \\
  -DPVSM_BENCH_ARCH=$MARCH -DPVSM_GIT_OVERRIDE=6806a788c532 -DPVSM_BENCH_IPS4O=OFF -DPVSM_BENCH_X86SIMDSORT=OFF -DPVSM_BENCH_TBB=OFF \\
  -DPVSM_BENCH_BOOST=OFF -DPVSM_BENCH_PARLAY=OFF -DPVSM_BENCH_PSTL=OFF -DPVSM_BENCH_GNUPAR=OFF > ~/b1.log 2>&1 && cmake --build ~/b --target merge_bench >> ~/b1.log 2>&1 || { echo FAIL build; tail -20 ~/b1.log; exit 1; }
B=~/b/merge_bench; \$B --list | head -1 >/dev/null || { echo FAIL run; exit 1; }
{ date -u +%FT%TZ; uname -a; lscpu; sha256sum \$B; \$B --version; } > ~/res/machine.txt 2>&1
export PVSM_BENCH_INSTANCE=$ITYPE
export MODE=$MODE; source ~/m4loop.sh
echo "[stage] done \$(date -u +%T)"; touch ~/BUILD_DONE
EOS
scp -q "${SSHO[@]}" /tmp/mrgb-$$.sh ubuntu@${IP}:mrgb.sh && rssh '(setsid nohup bash mrgb.sh >/dev/null 2>&1 </dev/null &)'
log "build+corrida lanzados"
for i in $(seq 1 70); do   # tope 70 min de espera; luego se rescata con lo que haya
  sleep 60; st=$(timeout 25 ssh "${SSHO[@]}" ubuntu@"${IP}" 'ls BUILD_DONE 2>/dev/null; tail -n1 build.log | cut -c1-100; for f in res/*.csv; do echo "$f $(wc -l < $f)"; done 2>/dev/null | tr "\n" " "' 2>/dev/null)
  log "t=$(( ($(date +%s) - T0) / 60 ))min costo=$(cost) USD ${st//$'\n'/ | }"
  [[ "$st" == *BUILD_DONE* ]] && break
  [[ "$st" == *FAIL* ]] && { log "FAIL"; break; }
done
pull
nf=$(ls "$OUT"/M4_*.csv 2>/dev/null | wc -l); r1=$(cat "$OUT"/M4_*.csv 2>/dev/null | wc -l)
exp=$([ "$MODE" = mini ] && echo 4 || echo 32)
log "copiado: $nf csv de $exp, $r1 lineas"
[ "$nf" -eq "$exp" ] || log "AVISO: resultados INCOMPLETOS (esperaba $exp csv)"
if [ "$r1" -gt 10 ] || { [ -s "$OUT/build.log" ] && grep -q "^FAIL" "$OUT/build.log"; }; then terminate
else KEEP=1; log "ATENCION: no se copio nada util; NO termino $ID ($IP); apagado interno a los 90 min y deadman a los 95"; exit 2; fi
