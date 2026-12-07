---
type: campaign
id: 2026-11-02_aws-c9g-main
machine: c9g.16xlarge
status: DONE
---

# 2026-11-02_aws-c9g-main

Up: [graviton5-arm--endpoint-scaling-sweeps](../graviton5-arm--endpoint-scaling-sweeps.md)

| Item | Value |
|---|---|
| Machine | c9g.16xlarge (Neoverse-V3, 64 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 1.7 MB |
| Measurement leaves | 7 |
| Rows in `cells*.csv` | 108 |

## Figures that read this campaign

[![F16_pvsm_vs_ips4o_generations](../../../../figures/F16_pvsm_vs_ips4o_generations.png)](../../../../figures/F16_pvsm_vs_ips4o_generations.md)

Figure notes: [F16_pvsm_vs_ips4o_generations](../../../../figures/F16_pvsm_vs_ips4o_generations.md)

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [A1_endpoint_fixed128](A1_endpoint_fixed128/c9g-main--A1_endpoint_fixed128.md) | 3 | 600 | ips4o, pvsm | f32, f64, u32, u64 | 16777216 to 33554432 |
| [A1_endpoint_scalable](A1_endpoint_scalable/c9g-main--A1_endpoint_scalable.md) | 3 | 900 | ips4o, pvsm, pvsm_phases | f32, f64, u32, u64 | 16777216 to 134217728 |
| [A2_single_fixed128](A2_single_fixed128/c9g-main--A2_single_fixed128.md) | 3 | 72 | pvsm, vqsort | f32, f64, u32, u64 | 16777216 to 33554432 |
| [A2_single_scalable](A2_single_scalable/c9g-main--A2_single_scalable.md) | 3 | 72 | pvsm, vqsort | f32, f64, u32, u64 | 16777216 to 33554432 |
| [A3_scaling_scalable](A3_scaling_scalable/c9g-main--A3_scaling_scalable.md) | 3 | 252 | ips4o, pvsm | u32, u64 | 134217728 to 134217728 |
| [A4_L_scalable](A4_L_scalable/c9g-main--A4_L_scalable.md) | 3 | 33 | ips4o, pvsm | u32, u64 | 536870912 to 1073741824 |
| [run-info](run-info/c9g-main--run-info.md) | 9 |  |  |  |  |
