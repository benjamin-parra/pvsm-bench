# Windows campaigns against Origami

What ran on the Windows Zen 5 instances (m8a.16xlarge) of the comparison with Origami, and how the binaries were built.

| File | What it is |
|---|---|
| `run_exp.ps1` | Script of the exponential-keys campaigns (`2026-12-06_aws-m8a16x-win-exp`, `2026-12-07_aws-m8a16x-win-exp512`). |
| `run_normal.ps1`, `status.ps1` | Script and progress probe of the normal-keys campaign (`2026-12-09_aws-m8a16x-win-normal2`): Origami with the changes (`origami_fix2_512`, k = 16) at every thread count, PVSM as an anchor in a few cells, and a uniform control. |
| `pvsm_win_bench.cpp`, `origami_win_bench.cpp`, `bench_common.h` | The two drivers. Both read the key generator `harness/generators.hpp` (SHA-256 starting `8fd3a87990`), so the two programs sort the same keys. |
| `build-both.sh` | Builds both programs with the same toolchain (clang-cl with the xwin SDK, `/MT`, `-march=znver5`). It builds the published Origami. |
| `BUILD-INFO-*.txt` | SHA-256 of every binary of each package and the recipe of each one. |

The Origami with the changes is the published code plus the patch files of the supplement (`origami-multithread-min_k.patch`, `origami-dups.patch`). Origami's own source is not copied here. Its repository is cited in the paper.
The binaries are not published (their SHA-256 are in `BUILD-INFO-*.txt`).

One campaign of 9 December 2026 (`win-normal`, first attempt) produced no data: the instance shut down by its own timer before the results were copied, because the time limit of the orchestration script fell after the shutdown. It is recorded here and not in `data/`. The second attempt copies the results at every probe.
