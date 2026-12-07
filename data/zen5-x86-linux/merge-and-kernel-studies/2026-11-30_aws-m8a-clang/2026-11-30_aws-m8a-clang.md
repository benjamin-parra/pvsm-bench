---
type: campaign
id: 2026-11-30_aws-m8a-clang
machine: m8a.xlarge
status: DONE
---

# 2026-11-30_aws-m8a-clang

Up: [zen5-x86-linux--merge-and-kernel-studies](../zen5-x86-linux--merge-and-kernel-studies.md)

| Item | Value |
|---|---|
| Machine | m8a.xlarge (AMD EPYC 9R45, 4 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 1.6 MB |
| Measurement leaves | 5 |
| Rows in `cells*.csv` | none |

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [K_clang](K_clang/m8a-clang--K_clang.md) | 3 | 1050 | bin_hwy, bin_hwy_shuf, bin_intr, bin_intr_opt, vmm | u32, u64 | 65536 to 16777216 |
| [K_gcc](K_gcc/m8a-clang--K_gcc.md) | 3 | 1050 | bin_hwy, bin_hwy_shuf, bin_intr, bin_intr_opt, vmm | u32, u64 | 65536 to 16777216 |
| [S_clang](S_clang/m8a-clang--S_clang.md) | 3 | 200 | pvsm, pvsm_phases | u32, u64 | 16777216 to 268435456 |
| [S_gcc](S_gcc/m8a-clang--S_gcc.md) | 3 | 200 | pvsm, pvsm_phases | u32, u64 | 16777216 to 268435456 |
| [run-info](run-info/m8a-clang--run-info.md) | 8 |  |  |  |  |
