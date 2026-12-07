---
type: campaign
id: 2026-12-03_aws-m8azn-metal-radixR
machine: m8azn.metal-12xl
status: DONE
---

# 2026-12-03_aws-m8azn-metal-radixR

Up: [zen5-x86-linux--integer-and-library-references](../zen5-x86-linux--integer-and-library-references.md)

| Item | Value |
|---|---|
| Machine | m8azn.metal-12xl (AMD EPYC 9R05 64-Core Processor, 48 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 0.4 MB |
| Measurement leaves | 4 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **supporting**. Used in: Section 5.2. Integer-sort references

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [Y1_pinned_M](Y1_pinned_M/m8azn-metal-radixR--Y1_pinned_M.md) | 4 | 144 | ips2ra, ips2ra_reuse, ips4o_reuse, pvsm | u32, u64 | 16777216 to 33554432 |
| [Y2_pinned_L](Y2_pinned_L/m8azn-metal-radixR--Y2_pinned_L.md) | 4 | 144 | ips2ra, ips2ra_reuse, ips4o_reuse, pvsm | u32, u64 | 536870912 to 1073741824 |
| [Y3_parlay](Y3_parlay/m8azn-metal-radixR--Y3_parlay.md) | 4 | 72 | parlay_intsort | u32, u64 | 16777216 to 1073741824 |
| [run-info](run-info/m8azn-metal-radixR--run-info.md) | 6 | 7 |  |  |  |
