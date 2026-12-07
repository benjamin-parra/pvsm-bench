---
type: campaign
id: 2026-12-02_aws-m8azn-metal-ntstore
machine: m8azn.metal-12xl
status: DONE
---

# 2026-12-02_aws-m8azn-metal-ntstore

Up: [zen5-x86-linux--energy-traffic-phases](../zen5-x86-linux--energy-traffic-phases.md)

| Item | Value |
|---|---|
| Machine | m8azn.metal-12xl (AMD EPYC 9R05 64-Core Processor, 48 logical CPUs; type inferred from CPU and threads) |
| Run marker | DONE |
| Size | 0.3 MB |
| Measurement leaves | 5 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **supporting**. Used in: Section 5.5. Non-temporal stores study

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [calib](calib/m8azn-metal-ntstore--calib.md) | 12 | 18 |  |  |  |
| [run](run/m8azn-metal-ntstore--run.md) | 96 | 28 | noop | u32, u64 | 134217728 to 1073741824 |
| [run-info](run-info/m8azn-metal-ntstore--run-info.md) | 5 |  |  |  |  |
| [stat](stat/m8azn-metal-ntstore--stat.md) | 48 | 24 |  |  |  |
| [time](time/m8azn-metal-ntstore--time.md) | 48 | 96 | pvsm_snt | u32, u64 | 134217728 to 1073741824 |
