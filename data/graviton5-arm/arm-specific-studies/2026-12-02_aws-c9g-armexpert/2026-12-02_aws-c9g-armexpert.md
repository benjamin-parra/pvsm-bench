---
type: campaign
id: 2026-12-02_aws-c9g-armexpert
machine: c9g.xlarge
status: DONE
---

# 2026-12-02_aws-c9g-armexpert

Up: [graviton5-arm--arm-specific-studies](../graviton5-arm--arm-specific-studies.md)

| Item | Value |
|---|---|
| Machine | c9g.xlarge (Neoverse-V3, 4 logical CPUs; type inferred from architecture and threads) |
| Run marker | DONE |
| Size | 0.8 MB |
| Measurement leaves | 3 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **supporting**. Used in: Section 5.2. Hand-written NEON kernels against portable code

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [clang](clang/c9g-armexpert--clang.md) | 126 | 120 | bin_hwy, bin_hwy_shuf, bin_neon | u32 | 1048576 to 1048576 |
| [gcc](gcc/c9g-armexpert--gcc.md) | 126 | 120 | bin_hwy, bin_hwy_shuf, bin_neon | u32 | 1048576 to 1048576 |
| [run-info](run-info/c9g-armexpert--run-info.md) | 4 |  |  |  |  |
