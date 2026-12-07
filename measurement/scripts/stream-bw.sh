#!/usr/bin/env bash
# stream-bw.sh <salida.csv>  — STREAM + memcpy multihilo (techo del roofline), hilos 1,2,4..P y P.
set -euo pipefail
OUT=$1; W=$HOME/stream-w; mkdir -p $W; cd $W
PCORES=$(lscpu -p=CORE,SOCKET | grep -v '^#' | sort -u | wc -l)
L3=$(lscpu -B --caches=NAME,ALL-SIZE 2>/dev/null | awk '$1=="L3"{print $2}'); L3=${L3:-268435456}
N=$(( L3 * 4 / 8 )); (( N < 1 << 28 )) && N=$(( 1 << 28 )); N=$(( N / 512 * 512 ))
[[ -f stream.c ]] || curl -fsSLO https://www.cs.virginia.edu/stream/FTP/Code/stream.c
gcc -O3 -march=native -mcmodel=medium -fopenmp -DSTREAM_ARRAY_SIZE=$N -DNTIMES=10 stream.c -o stream.bin
cat > memcpy_bw.c <<'EOC'
#include <omp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define RANGE size_t p = omp_get_num_threads(), t = omp_get_thread_num(), lo = n / p * t, hi = t == p - 1 ? n : n / p * (t + 1);
int main(int c, char **v) { size_t n = strtoull(v[1], 0, 10); char *a = aligned_alloc(4096, n), *b = aligned_alloc(4096, n); double best = 0;
#pragma omp parallel
  { RANGE memset(a + lo, 1, hi - lo); memset(b + lo, 0, hi - lo); }
  for (int r = 0; r < 10; r++) { double t0 = omp_get_wtime();
#pragma omp parallel
    { RANGE memcpy(b + lo, a + lo, hi - lo); }
    double gbs = 2.0 * n / (omp_get_wtime() - t0) / 1e9; if (gbs > best) best = gbs; }
  printf("%.2f\n", best); return b[n / 2] != 1; }
EOC
gcc -O3 -fopenmp memcpy_bw.c -o memcpy_bw
TL=$( (for ((t=1; t<PCORES; t*=2)); do echo $t; done; echo $PCORES) | sort -nu)
echo "threads,copy,scale,add,triad,memcpy_rw_GBs" > $OUT
for t in $TL; do
  s=$(OMP_NUM_THREADS=$t OMP_PROC_BIND=spread OMP_PLACES=cores numactl --interleave=all ./stream.bin | awk '/^(Copy|Scale|Add|Triad):/{printf "%s,", $2}')
  m=$(OMP_NUM_THREADS=$t OMP_PROC_BIND=spread OMP_PLACES=cores numactl --interleave=all ./memcpy_bw $((N * 8)))
  echo "$t,$s$m" | tee -a $OUT
done
