---
type: campaign
id: 2026-11-17_aws-m8a-buffers-mini
machine: m8a.xlarge
status: no marker
---

# 2026-11-17_aws-m8a-buffers-mini

Up: [zen5-x86-linux--preliminary-and-smoke](../zen5-x86-linux--preliminary-and-smoke.md)

| Item | Value |
|---|---|
| Machine | m8a.xlarge (AMD EPYC 9R45, 4 logical CPUs; type inferred from CPU and threads) |
| Run marker | no marker |
| Size | 0.0 MB |
| Measurement leaves | 5 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **smoke**. Used in: none. Pilot of the buffer-size sweep

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [M4_L1_128_L2_4096](M4_L1_128_L2_4096/m8a-buffers-mini--M4_L1_128_L2_4096.md) | 4 | 5 | vmm | u32 | 1048576 to 1048576 |
| [M4_L1_32_L2_4096](M4_L1_32_L2_4096/m8a-buffers-mini--M4_L1_32_L2_4096.md) | 4 | 5 | vmm | u32 | 1048576 to 1048576 |
| [M4_base_end](M4_base_end/m8a-buffers-mini--M4_base_end.md) | 4 | 5 | vmm | u32 | 1048576 to 1048576 |
| [M4_base_start](M4_base_start/m8a-buffers-mini--M4_base_start.md) | 4 | 5 | vmm | u32 | 1048576 to 1048576 |
| [run-info](run-info/m8a-buffers-mini--run-info.md) | 3 |  |  |  |  |
