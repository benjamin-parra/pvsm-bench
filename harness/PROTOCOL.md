# Measurement protocol, as pseudocode

This is the procedure behind every number in the paper. `main.cpp` implements Algorithm 1 for **one cell**;
`scripts/run_matrix.py` implements Algorithm 2 for **a set of cells**; each test of the campaign is one matrix file
under `protocol/` (table at the end). Nothing else is timed.

## Algorithm 1 — one cell (one process): `main.cpp`

```
input : algorithm A, key type T, distribution D, size n, threads t, repetitions R, warm-ups W, seed s
output: one CSV row per timed repetition

 1  set the OpenMP team to t threads                       (before any threading runtime starts)
 2  master   <- generate(D, s, n)          a pure function of (D, s, i): the same input for every A, t, machine
 3  expected <- fingerprint(master)        count, sum and xor of a hash of each key's bits (multiset check)
 4  in, out  <- two buffers of n keys, each followed by a guard zone; allocated and touched here
 5  for rep = 1 .. W + R do
 6      in <- master                                         (restore, untimed)
 7      A.prepare(out)                     V-res only: give the output's pages back to the OS (untimed)
 8      e0 <- RAPL package energy; t0 <- clock()
 9      A.sort(in, out, n)                                   <-- the only timed region
10      t1 <- clock(); e1 <- RAPL package energy
11      result <- A's output buffer
12      if no output verified yet in this process then       (the first repetition, a warm-up)
13          require ordered(result) and fingerprint(result) = expected and guards intact
14          reference <- digest(result)
15      else
16          require digest(result) = reference and guards intact       (the sorted output is unique)
17      if rep > W then append (t1 - t0, e1 - e0, digest, page faults, resident set, B, ...) to the CSV
18  exit 1 if any check failed
```

Notes. The checks run outside the timer on t threads (never more than the algorithm uses). A failed check marks the
cell as wrong, never as slow. `digest` is position-sensitive, so equal digests mean bit-identical outputs.

## Algorithm 2 — a matrix of cells: `scripts/run_matrix.py`

```
input : matrix file M (cells, R, W, P processes, order seed, launcher, environment), binary B
 1  refuse to run a confirmatory matrix with a binary that has no clean commit
 2  environment <- whitelist (PATH, HOME, ...) + the matrix's own lines; everything else is dropped and logged
 3  for round = 0 .. P-1 do                                   (P independent processes per cell)
 4      shuffle the blocks (type, distribution, n) with the seed order_seed + round
 5      for each block, in that order do
 6          shuffle the algorithms inside the block
 7          for each (algorithm, threads) in the block do
 8              run Algorithm 1 as a new process: launcher B --seed (seed + round) ...   with a timeout
 9              record command, status (ok, wrong, timeout, ...) and duration in the manifest
```

Notes. All algorithms of a block sort the same input (same seed); a new instance is drawn in each round.
Processes, not repetitions, are the unit of replication for the confidence intervals.

## Tests of the campaign (x86, one file per test under `protocol/x86/`)

| File | Question it answers | P | R |
|---|---|---|---|
| T0a_AA_{M,L} | how large is the noise between two identical algorithms (sets delta) | 10 | 5, 3 |
| T1_{M,L} | endpoint: is PVSM non-inferior to the best specific sorter (H1); V-pre and V-res | 10 | 5, 3 |
| T1s_ips4o_reuse | does IPS4o gain if its sorter is reused (threat to validity) | 10 | 5 |
| T4a_N1_{M,L} | does PVSM lose with few distinct keys, as predicted (N1) | 5 | 5, 3 |
| T5_{M,L} | cost of portability at one thread: PVSM against vqsort and x86-simd-sort | 5 | 3, 2 |
| T6_anchors | portable anchors for e_all: std::sort and TBB | 1-2 | 1 |
| T2_scaling | strong scaling and the memory-bandwidth ceiling | 3 | 3 |
| T3_nsweep | does the result depend on n | 3 | 3 |
| T4b_sorted | sorted and reversed inputs, reported apart | 3 | 3 |
| T9_H4_B | is the automatic bucket count close to the best explicit one (H4) | 10 | 3 |
| T10_waitpolicy | sensitivity of every result to the OpenMP wait policy | 5 | 5 |
| T11_isa_avx2 | effect of the vector width: same sources compiled for AVX2 | 5 | 5 |

M = n_M (2^25 for 32-bit keys, 2^24 for 64-bit); L = n_L (2^30, 2^29). Keys: u32, u64, f32, f64.
