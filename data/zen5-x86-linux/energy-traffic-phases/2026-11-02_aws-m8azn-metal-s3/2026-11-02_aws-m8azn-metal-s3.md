---
type: campaign
id: 2026-11-02_aws-m8azn-metal-s3
machine: m8azn.metal-12xl
status: DONE
---

# 2026-11-02_aws-m8azn-metal-s3

Up: [zen5-x86-linux--energy-traffic-phases](../zen5-x86-linux--energy-traffic-phases.md)

| Item | Value |
|---|---|
| Machine | m8azn.metal-12xl (AMD EPYC 9R05 64-Core Processor, 48 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 0.8 MB |
| Measurement leaves | 5 |
| Rows in `cells*.csv` | 47 |

## Figures that read this campaign

[![F5_phases_x86](../../../../figures/F5_phases_x86.png)](../../../../figures/F5_phases_x86.md)

Figure notes: [F5_phases_x86](../../../../figures/F5_phases_x86.md)

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [T7d_refs_float_bound](T7d_refs_float_bound/m8azn-metal-s3--T7d_refs_float_bound.md) | 3 | 72 | gnu_parallel | f32, f64 | 16777216 to 1073741824 |
| [T7e_refs_float_unbound](T7e_refs_float_unbound/m8azn-metal-s3--T7e_refs_float_unbound.md) | 3 | 36 | std_par, tbb | f32, f64 | 536870912 to 1073741824 |
| [T8_phases](T8_phases/m8azn-metal-s3--T8_phases.md) | 3 | 475 | pvsm_phases | u32, u64 | 16777216 to 1073741824 |
| [T8b_tbb_diag](T8b_tbb_diag/m8azn-metal-s3--T8b_tbb_diag.md) | 3 | 144 | std_par, tbb | u32 | 33554432 to 33554432 |
| [run-info](run-info/m8azn-metal-s3--run-info.md) | 30 | 37 | ips4o, pvsm, xss_omp | u32, u64 | 134217728 to 134217728 |
