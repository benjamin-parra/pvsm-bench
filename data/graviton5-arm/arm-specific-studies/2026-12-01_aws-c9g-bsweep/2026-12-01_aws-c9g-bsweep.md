---
type: campaign
id: 2026-12-01_aws-c9g-bsweep
machine: c9g.16xlarge
status: DONE
---

# 2026-12-01_aws-c9g-bsweep

Up: [graviton5-arm--arm-specific-studies](../graviton5-arm--arm-specific-studies.md)

| Item | Value |
|---|---|
| Machine | c9g.16xlarge (Neoverse-V3, 64 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 0.2 MB |
| Measurement leaves | 3 |
| Rows in `cells*.csv` | none |

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [arm_R1_M](arm_R1_M/c9g-bsweep--arm_R1_M.md) | 4 | 150 | pvsm, pvsm_b128, pvsm_b32 | u32, u64 | 16777216 to 33554432 |
| [arm_R2_L](arm_R2_L/c9g-bsweep--arm_R2_L.md) | 4 | 45 | pvsm, pvsm_b128, pvsm_b512 | u32, u64 | 536870912 to 1073741824 |
| [run-info](run-info/c9g-bsweep--run-info.md) | 7 |  |  |  |  |
