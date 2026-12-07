# m4loop.sh: sourced on the instance by the build script of buf-run.sh (B = merge_bench, MODE = full|mini).
T=~/src/bench/harness/protocol/merge/M4_buffers.tmpl
run_one() {  # run_one <name> <l1|-> <l2|->
  local name=$1 l1=$2 l2=$3 env=""
  [ "$l1" != "-" ] && env="#@ env MS_L1_ITEMS=$l1\n#@ env MS_L2_ITEMS=$l2\n"
  sed "s|@ENV@|$env|" "$T" > ~/res/M4_$name.txt
  if [ "$MODE" = mini ]; then
    sed -i 's/^#@ processes 3/#@ processes 1/; s/^vmm u32 K16,K64,K256 2^20,2^24 1/vmm u32 K64 2^20 1/; /^vmm u64/d' ~/res/M4_$name.txt
  fi
  echo "[stage] $name $(date -u +%T)"
  python3 ~/src/bench/harness/scripts/run_matrix.py --bin "$B" --matrix ~/res/M4_$name.txt --out ~/res/M4_$name.csv 2> ~/res/M4_$name.log
  echo "[tier] $name rc=$? rows=$(( $(wc -l < ~/res/M4_$name.csv 2>/dev/null || echo 1) - 1 ))"
}
run_one base_start - -
if [ "$MODE" = mini ]; then
  run_one L1_32_L2_4096 32 4096; run_one L1_128_L2_4096 128 4096
else
  for l1 in 16 32 64 128 256; do for l2 in 1024 2048 4096 8192 16384 32768; do run_one L1_${l1}_L2_${l2} $l1 $l2; done; done
fi
run_one base_end - -
