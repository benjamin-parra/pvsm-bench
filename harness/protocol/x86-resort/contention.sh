#!/usr/bin/env bash
# contention.sh <merge_bench> <outdir>: the merge kernel (VMM vs copy+VQSort) alone and with C copies running at once, each pinned to its own
# core: does the single-thread winner survive the memory pressure of a parallel merge phase?
BIN=$1; OUT=$2; mkdir -p "$OUT"
for cfg in "u32 K128 1048576" "u32 K256 1048576" "u32 K256 4194304" "u64 K128 1048576" "u64 K256 1048576"; do
  set -- $cfg; t=$1; k=$2; n=$3
  for algo in vmm re_sort_vqsort; do
    for C in 1 12 24 48; do
      pids=()
      for i in $(seq 0 $((C-1))); do
        taskset -c $i "$BIN" --algo $algo --type $t --dist $k --n $n --reps 40 --warmup 2 --seed $i --csv "$OUT/c${C}_${algo}_${t}_${k}_${n}_p$i.csv" 2>/dev/null &
        pids+=($!)
      done
      wait "${pids[@]}"
    done
  done
done
echo done > "$OUT/DONE"
