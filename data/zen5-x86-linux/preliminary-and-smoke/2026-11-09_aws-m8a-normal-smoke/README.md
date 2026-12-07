---
type: campaign
id: 2026-11-09_aws-m8a-normal-smoke
machine: m8a.xlarge
status: DONE
---

# 2026-11-09_aws-m8a-normal-smoke

Up: [zen5-x86-linux--preliminary-and-smoke](../zen5-x86-linux--preliminary-and-smoke.md)

| Item | Value |
|---|---|
| Machine | m8a.xlarge (AMD EPYC 9R45, 4 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 0.1 MB |
| Measurement leaves | 2 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **smoke**. Used in: none. Smoke test before the normal-key runs

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [N0_smoke](N0_smoke/m8a-normal-smoke--N0_smoke.md) | 3 | 38 | ips4o, pvsm, xss_omp | f32, f64, u32, u64 | 1048576 to 1048576 |
| [run-info](run-info/m8a-normal-smoke--run-info.md) | 7 |  |  |  |  |
