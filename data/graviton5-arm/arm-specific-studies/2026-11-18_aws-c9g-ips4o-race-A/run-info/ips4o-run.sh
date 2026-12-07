#!/usr/bin/env bash
# ips4o-run.sh <instance-type> <usd-per-hour> [mini]: prueba de estres de IPS4o en Graviton5 (salida incorrecta intermitente): binarios estaticos aarch64
# de probes/ips4o-arm/bin (original, p1, p2), compilados en local; la instancia solo ejecuta (apt: numactl). Trae los registros y TERMINA.
# Failsafes: apagado interno (+75 min, terminate), deadman de AWS (+80 min), guardia local (watchdog.sh), plazo de espera (55 min) con rescate,
# y nunca termina sin copia verificada (rc=2: queda viva hasta el apagado interno). Con 'mini' corre una sola fila de 2 lanzamientos.
set -uo pipefail
ITYPE=$1; PRICE=$2; MODE=${3:-full}; ARCH=arm
export AWS_PROFILE=pvsm AWS_REGION=us-east-2
AMIP=arm64; TAG=c9g-ips4o-race
AMI=$(aws ssm get-parameter --name /aws/service/canonical/ubuntu/server/24.04/stable/current/$AMIP/hvm/ebs-gp3/ami-id --query 'Parameter.Value' --output text)
SG=sg-07a9cf0d00036a7a8; KEY=$HOME/.ssh/pvsm.pem; HERE=$(cd "$(dirname "$0")" && pwd); BENCH=$(dirname "$HERE")
PROBE=$BENCH/probes/ips4o-arm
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
log "lanzando $ITYPE $AMIP"
printf '#!/bin/bash\nshutdown -P +75\n' > /tmp/udm-$$.sh
ID=$(aws ec2 run-instances --image-id "$AMI" --instance-type "$ITYPE" --key-name pvsm --security-group-ids "$SG" --instance-initiated-shutdown-behavior terminate \
  --block-device-mappings '[{"DeviceName":"/dev/sda1","Ebs":{"VolumeSize":30,"VolumeType":"gp3","DeleteOnTermination":true}}]' \
  --user-data "file:///tmp/udm-$$.sh" --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=merge-$ARCH}]" --query 'Instances[0].InstanceId' --output text) || { log "run-instances fallo"; exit 1; }
log "id=$ID guard_apagado=75min"
"$HERE/deadman.sh" "$ID" 80 || log "ATENCION: no pude programar el deadman; queda el apagado interno"
timeout 300 aws ec2 wait instance-running --instance-ids "$ID" || { log "no llego a running"; exit 1; }
IP=$(aws ec2 describe-instances --instance-ids "$ID" --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
ok=0; for i in $(seq 1 50); do rssh 'echo up' >/dev/null 2>&1 && { ok=1; break; }; sleep 6; done; [ $ok -eq 1 ] || { log "ssh no respondio en 5 min"; exit 1; }
log "ssh arriba ip=$IP"
rssh 'mkdir -p bin' || { log "mkdir fallo"; exit 1; }
scp -q "${SSHO[@]}" "$PROBE"/bin/stress_orig_arm "$PROBE"/bin/stress_p1_arm "$PROBE"/bin/stress_p2_arm ubuntu@${IP}:bin/ || { log "copia de binarios fallo"; exit 1; }
scp -q "${SSHO[@]}" "$PROBE/arm_matrix.sh" ubuntu@${IP}:arm_matrix.sh || { log "copia de arm_matrix fallo"; exit 1; }
cat > /tmp/mrgb-$$.sh <<EOS
set -uo pipefail
exec > ~/build.log 2>&1
mkdir -p ~/res; echo "[stage] apt \$(date -u +%T)"
sudo DEBIAN_FRONTEND=noninteractive apt-get update -q >/dev/null
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q numactl >/dev/null || { echo FAIL apt; exit 1; }
{ date -u +%FT%TZ; uname -a; lscpu; numactl -H; sha256sum ~/bin/*; } > ~/res/machine.txt 2>&1
bash ~/arm_matrix.sh $MODE
echo "[stage] done \$(date -u +%T)"
EOS
scp -q "${SSHO[@]}" /tmp/mrgb-$$.sh ubuntu@${IP}:mrgb.sh && rssh '(setsid nohup bash mrgb.sh >/dev/null 2>&1 </dev/null &)'
log "build+corrida lanzados"
for i in $(seq 1 55); do   # tope 55 min de espera; luego se rescata con lo que haya
  sleep 60; st=$(timeout 25 ssh "${SSHO[@]}" ubuntu@"${IP}" 'ls BUILD_DONE 2>/dev/null; tail -n1 build.log | cut -c1-100; for f in res/*.log; do echo "$f $(grep -c ^RESUMEN $f)"; done 2>/dev/null | tr "\n" " "' 2>/dev/null)
  log "t=$(( ($(date +%s) - T0) / 60 ))min costo=$(cost) USD ${st//$'\n'/ | }"
  [[ "$st" == *BUILD_DONE* ]] && break
  [[ "$st" == *FAIL* ]] && { log "FAIL"; break; }
done
pull
nf=$(ls "$OUT"/*.log 2>/dev/null | grep -v build.log | wc -l); r1=$(grep -h "^RESUMEN" "$OUT"/*.log 2>/dev/null | wc -l)
exp=$([ "$MODE" = mini ] && echo 1 || echo 7)
log "copiado: $nf registros de $exp, $r1 resumenes"
[ "$nf" -ge "$exp" ] || log "AVISO: resultados INCOMPLETOS (esperaba $exp registros)"
if [ "$r1" -ge 1 ] || { [ -s "$OUT/build.log" ] && grep -q "^FAIL" "$OUT/build.log"; }; then terminate
else KEEP=1; log "ATENCION: no se copio nada util; NO termino $ID ($IP); apagado interno a los 75 min y deadman a los 80"; exit 2; fi
