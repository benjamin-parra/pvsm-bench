---
type: campaign
id: 2026-11-02_aws-m8azn-metal-resort
machine: m8azn.metal-12xl
status: DONE
---

# 2026-11-02_aws-m8azn-metal-resort

Up: [zen5-x86-linux--merge-and-kernel-studies](../zen5-x86-linux--merge-and-kernel-studies.md)

| Item | Value |
|---|---|
| Machine | m8azn.metal-12xl (AMD EPYC 9R05 64-Core Processor, 48 logical CPUs; type inferred from CPU and threads) |
| Run marker | DONE |
| Size | 20.9 MB |
| Measurement leaves | 5 |
| Rows in `cells*.csv` | 46 |

## Figures that read this campaign

[![F13_integer_references_x86](../../../../figures/F13_integer_references_x86.png)](../../../../figures/F13_integer_references_x86.md)
[![F5_phases_x86](../../../../figures/F5_phases_x86.png)](../../../../figures/F5_phases_x86.md)

Figure notes: [F13_integer_references_x86](../../../../figures/F13_integer_references_x86.md), [F5_phases_x86](../../../../figures/F5_phases_x86.md)

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [R1_resort](R1_resort/m8azn-metal-resort--R1_resort.md) | 3 | 540 | pvsm_phases, pvsm_resort | u32, u64 | 16777216 to 268435456 |
| [R2_resort_L](R2_resort_L/m8azn-metal-resort--R2_resort_L.md) | 3 | 48 | pvsm_phases, pvsm_resort | u32, u64 | 536870912 to 1073741824 |
| [R3_parlay_unpinned](R3_parlay_unpinned/m8azn-metal-resort--R3_parlay_unpinned.md) | 3 | 360 | parlay_intsort | u32, u64 | 16777216 to 1073741824 |
| [R4_dts_unpinned](R4_dts_unpinned/m8azn-metal-resort--R4_dts_unpinned.md) | 3 | 360 | dtsort | u32, u64 | 16777216 to 1073741824 |
| [run-info](run-info/m8azn-metal-resort--run-info.md) | 853 | 320 | re_sort_vqsort, vmm | u32, u64 | 1048576 to 4194304 |
