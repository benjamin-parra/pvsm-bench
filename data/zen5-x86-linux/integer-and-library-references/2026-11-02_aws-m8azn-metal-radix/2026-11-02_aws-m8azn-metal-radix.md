---
type: campaign
id: 2026-11-02_aws-m8azn-metal-radix
machine: m8azn.metal-12xl
status: no marker
---

# 2026-11-02_aws-m8azn-metal-radix

Up: [zen5-x86-linux--integer-and-library-references](../zen5-x86-linux--integer-and-library-references.md)

| Item | Value |
|---|---|
| Machine | m8azn.metal-12xl (AMD EPYC 9R05 64-Core Processor, 48 logical CPUs; type inferred from CPU and threads) |
| Run marker | no marker |
| Size | 1.1 MB |
| Measurement leaves | 5 |
| Rows in `cells*.csv` | 40 |

## Figures that read this campaign

[![F13_integer_references_x86](../../../../figures/F13_integer_references_x86.png)](../../../../figures/F13_integer_references_x86.md)

Figure notes: [F13_integer_references_x86](../../../../figures/F13_integer_references_x86.md)

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [X1_radix_M](X1_radix_M/m8azn-metal-radix--X1_radix_M.md) | 3 | 800 | ips2ra, ips4o, parlay_intsort, pvsm | u32, u64 | 16777216 to 33554432 |
| [X2_radix_L](X2_radix_L/m8azn-metal-radix--X2_radix_L.md) | 3 | 96 | ips2ra, parlay_intsort | u32, u64 | 536870912 to 1073741824 |
| [X3_dts_M](X3_dts_M/m8azn-metal-radix--X3_dts_M.md) | 3 | 320 | dtsort | u32, u64 | 16777216 to 33554432 |
| [X4_dts_L](X4_dts_L/m8azn-metal-radix--X4_dts_L.md) | 3 | 30 | dtsort | u32, u64 | 536870912 to 1073741824 |
| [run-info](run-info/m8azn-metal-radix--run-info.md) | 2 |  |  |  |  |
