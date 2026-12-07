---
type: campaign
id: 2026-11-02_aws-c9g-merge
machine: c9g.xlarge
status: no marker
---

# 2026-11-02_aws-c9g-merge

Up: [graviton5-arm--merge-and-kernel-studies](../graviton5-arm--merge-and-kernel-studies.md)

| Item | Value |
|---|---|
| Machine | c9g.xlarge (Neoverse-V3, 4 logical CPUs; type inferred from architecture and threads) |
| Run marker | no marker |
| Size | 3.3 MB |
| Measurement leaves | 3 |
| Rows in `cells*.csv` | 548 |

## Figures that read this campaign

[![F10_merge_kernels](../../../../figures/F10_merge_kernels.png)](../../../../figures/F10_merge_kernels.md)
[![F9_resort_vs_vmm](../../../../figures/F9_resort_vs_vmm.png)](../../../../figures/F9_resort_vs_vmm.md)

Figure notes: [F10_merge_kernels](../../../../figures/F10_merge_kernels.md), [F9_resort_vs_vmm](../../../../figures/F9_resort_vs_vmm.md)

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [M1_winner_map](M1_winner_map/c9g-merge--M1_winner_map.md) | 3 | 2916 | gnu_multiway, re_sort_vqsort, vmm | u32, u64 | 65536 to 67108864 |
| [M2_kernels](M2_kernels/c9g-merge--M2_kernels.md) | 3 | 2016 | concat_copy, gnu_multiway, pairwise, re_sort_timsort, re_sort_vqsort, tournament ... | u32, u64 | 1048576 to 16777216 |
| [run-info](run-info/c9g-merge--run-info.md) | 2 |  |  |  |  |
