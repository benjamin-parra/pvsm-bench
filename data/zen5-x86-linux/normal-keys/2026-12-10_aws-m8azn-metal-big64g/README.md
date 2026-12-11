---
type: campaign
id: 2026-12-10_aws-m8azn-metal-big64g
machine: m8azn.metal-12xl
status: DONE
---

# 2026-12-10_aws-m8azn-metal-big64g

Up: [zen5-x86-linux--normal-keys](../zen5-x86-linux--normal-keys.md)

Exploratory run at 64 GiB on the Zen 5 metal instance. It sorts 2^34 u32 keys from a normal distribution, comparing PVSM on 48 threads with std::sort on one thread. It measures the sort time and the package energy from RAPL under the idle-inclusive convention. The std::sort energy undercounted here because the RAPL counter wrapped during the long run, so the 38 kJ reported is not valid. The energy was re-measured with wrap-safe sampling in the campaign 2026-12-10_aws-m8azn-metal-big64g-remedicion, which is the authoritative one. The sort times agree between the two runs.

| Item | Value |
|---|---|
| Machine | m8azn.metal-12xl (AMD EPYC 9R05 64-Core Processor, 48 logical CPUs) |
| Run marker | DONE |
| Harness | harness-big (`pvsm_big_bench`), separate from the campaign harness |
| PVSM | 0.1.0 @ `6806a788c532`, Highway 1.4.0, g++ 14.2, `-march=znver5` |
| Size | ~0.01 MB |
| Energy | undercounted (counter wrap), re-measured in 2026-12-10_aws-m8azn-metal-big64g-remedicion |

## Data

| File | Rows | Holds |
|---|---|---|
| `big_pvsm.csv` | 1 | PVSM, 48 threads, u32 normal, n = 2^34 |
| `big_sort.csv` | 1 | std::sort, 1 thread, u32 normal, n = 2^34 |
| `run-info/` | — | machine.txt, run.log, idle.csv, DONE, STAGE |
