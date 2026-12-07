---
type: campaign
id: 2026-11-02_aws-m8azn-metal-main
machine: m8azn.metal-12xl
status: DONE
---

# 2026-11-02_aws-m8azn-metal-main

Up: [zen5-x86-linux--endpoint-scaling-sweeps](../zen5-x86-linux--endpoint-scaling-sweeps.md)

| Item | Value |
|---|---|
| Machine | m8azn.metal-12xl (AMD EPYC 9R05 64-Core Processor, 48 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 7.4 MB |
| Measurement leaves | 15 |
| Rows in `cells*.csv` | 295 |

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [T10a_wait_active](T10a_wait_active/m8azn-metal-main--T10a_wait_active.md) | 3 | 150 | ips4o, pvsm, xss_omp | u32, u64 | 16777216 to 33554432 |
| [T10b_wait_passive](T10b_wait_passive/m8azn-metal-main--T10b_wait_passive.md) | 3 | 150 | ips4o, pvsm, xss_omp | u32, u64 | 16777216 to 33554432 |
| [T11_isa_avx2](T11_isa_avx2/m8azn-metal-main--T11_isa_avx2.md) | 3 | 400 | ips4o, pvsm, xss, xss_omp | u32, u64 | 16777216 to 1073741824 |
| [T1_L](T1_L/m8azn-metal-main--T1_L.md) | 3 | 1152 | ips4o, pvsm, pvsm_aa, pvsm_res, xss_omp | f32, f64, u32, u64 | 536870912 to 1073741824 |
| [T1_M](T1_M/m8azn-metal-main--T1_M.md) | 3 | 3200 | ips4o, pvsm, pvsm_aa, pvsm_res, xss_omp | f32, f64, u32, u64 | 16777216 to 33554432 |
| [T1s_ips4o_reuse](T1s_ips4o_reuse/m8azn-metal-main--T1s_ips4o_reuse.md) | 3 | 200 | ips4o_reuse | f32, f64, u32, u64 | 16777216 to 33554432 |
| [T2_scaling](T2_scaling/m8azn-metal-main--T2_scaling.md) | 3 | 900 | ips4o, pvsm, xss_omp | u32, u64 | 134217728 to 134217728 |
| [T3_nsweep](T3_nsweep/m8azn-metal-main--T3_nsweep.md) | 3 | 300 | ips4o, pvsm, xss_omp | u32, u64 | 262144 to 4194304 |
| [T4a_N1_L](T4a_N1_L/m8azn-metal-main--T4a_N1_L.md) | 3 | 90 | ips4o, pvsm, xss_omp | u32, u64 | 536870912 to 1073741824 |
| [T4a_N1_M](T4a_N1_M/m8azn-metal-main--T4a_N1_M.md) | 3 | 150 | ips4o, pvsm, xss_omp | u32, u64 | 16777216 to 33554432 |
| [T4b_sorted](T4b_sorted/m8azn-metal-main--T4b_sorted.md) | 3 | 150 | ips4o, pvsm, xss_omp | u64 | 134217728 to 134217728 |
| [T5_M](T5_M/m8azn-metal-main--T5_M.md) | 3 | 180 | pvsm, vqsort, xss | f32, f64, u32, u64 | 16777216 to 33554432 |
| [T6_anchors](T6_anchors/m8azn-metal-main--T6_anchors.md) | 3 | 40 | std_sort, tbb | f32, f64, u32, u64 | 16777216 to 1073741824 |
| [T9_H4_B](T9_H4_B/m8azn-metal-main--T9_H4_B.md) | 3 | 510 | pvsm, pvsm_b128, pvsm_b256, pvsm_b32, pvsm_b512, pvsm_b64 | u32 | 134217728 to 536870912 |
| [run-info](run-info/m8azn-metal-main--run-info.md) | 19 | 36 |  |  |  |
