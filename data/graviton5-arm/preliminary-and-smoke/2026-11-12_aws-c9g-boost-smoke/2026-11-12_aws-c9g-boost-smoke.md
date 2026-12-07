---
type: campaign
id: 2026-11-12_aws-c9g-boost-smoke
machine: c9g.xlarge
status: DONE
---

# 2026-11-12_aws-c9g-boost-smoke

Up: [graviton5-arm--preliminary-and-smoke](../graviton5-arm--preliminary-and-smoke.md)

| Item | Value |
|---|---|
| Machine | c9g.xlarge (Neoverse-V3, 4 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 0.0 MB |
| Measurement leaves | 2 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **smoke**. Used in: none. Smoke test before c9g-boost

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [NB0_smoke](NB0_smoke/c9g-boost-smoke--NB0_smoke.md) | 3 | 22 | boost_bis, ips4o, pvsm, std_sort, sveqs, sveqs_seq ... | f64, i32 | 1048576 to 1048576 |
| [run-info](run-info/c9g-boost-smoke--run-info.md) | 7 |  |  |  |  |
