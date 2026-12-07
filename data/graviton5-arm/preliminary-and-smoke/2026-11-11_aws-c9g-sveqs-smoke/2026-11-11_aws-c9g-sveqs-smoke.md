---
type: campaign
id: 2026-11-11_aws-c9g-sveqs-smoke
machine: c9g.xlarge
status: DONE
---

# 2026-11-11_aws-c9g-sveqs-smoke

Up: [graviton5-arm--preliminary-and-smoke](../graviton5-arm--preliminary-and-smoke.md)

| Item | Value |
|---|---|
| Machine | c9g.xlarge (Neoverse-V3, 4 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 0.0 MB |
| Measurement leaves | 2 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **smoke**. Used in: none. Smoke test before c9g-sveqs

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [NS0_smoke](NS0_smoke/c9g-sveqs-smoke--NS0_smoke.md) | 3 | 20 | ips4o, pvsm, sveqs, sveqs_seq, vqsort | f64, i32 | 1048576 to 1048576 |
| [run-info](run-info/c9g-sveqs-smoke--run-info.md) | 7 |  |  |  |  |
