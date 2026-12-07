---
type: campaign
id: 2026-11-02_aws-c9g-ska
machine: c9g.16xlarge
status: no marker
---

# 2026-11-02_aws-c9g-ska

Up: [graviton5-arm--integer-and-library-references](../graviton5-arm--integer-and-library-references.md)

| Item | Value |
|---|---|
| Machine | c9g.16xlarge (Neoverse-V3, 64 logical CPUs; type inferred from architecture and threads) |
| Run marker | no marker |
| Size | 0.2 MB |
| Measurement leaves | 3 |
| Rows in `cells*.csv` | 20 |

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [K1_single](K1_single/c9g-ska--K1_single.md) | 3 | 108 | ska_copy, vqsort | u32, u64 | 2097152 to 33554432 |
| [K2_pvsm](K2_pvsm/c9g-ska--K2_pvsm.md) | 3 | 72 | pvsm_phases, pvsm_ska | u32, u64 | 16777216 to 134217728 |
| [run-info](run-info/c9g-ska--run-info.md) | 5 |  |  |  |  |
