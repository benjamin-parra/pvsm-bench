---
type: campaign
id: 2026-11-12_aws-c9g-boost
machine: c9g.16xlarge
status: DONE
---

# 2026-11-12_aws-c9g-boost

Up: [graviton5-arm--arm-specific-studies](../graviton5-arm--arm-specific-studies.md)

| Item | Value |
|---|---|
| Machine | c9g.16xlarge (Neoverse-V3, 64 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 0.3 MB |
| Measurement leaves | 2 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **supporting**. Used in: Section 5.7. Graviton5 boost-clock study

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [NB1_pilot](NB1_pilot/c9g-boost--NB1_pilot.md) | 3 | 342 | boost_bis, ips4o, pvsm, std_sort, sveqs, sveqs_seq ... | f64, i32 | 16777216 to 33554432 |
| [run-info](run-info/c9g-boost--run-info.md) | 7 |  |  |  |  |
