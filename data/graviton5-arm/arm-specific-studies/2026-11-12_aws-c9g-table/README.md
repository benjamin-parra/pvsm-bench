---
type: campaign
id: 2026-11-12_aws-c9g-table
machine: c9g.16xlarge
status: DONE
---

# 2026-11-12_aws-c9g-table

Up: [graviton5-arm--arm-specific-studies](../graviton5-arm--arm-specific-studies.md)

| Item | Value |
|---|---|
| Machine | c9g.16xlarge (Neoverse-V3, 64 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 0.1 MB |
| Measurement leaves | 3 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **supporting**. Used in: Section 5.7. Graviton5 table runs

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [NB3_table_bound](NB3_table_bound/c9g-table--NB3_table_bound.md) | 3 | 96 | ips4o, pvsm, sveqs | f64, i32 | 16777216 to 33554432 |
| [NB3b_table_boost_unbound](NB3b_table_boost_unbound/c9g-table--NB3b_table_boost_unbound.md) | 3 | 36 | boost_bis | f64, i32 | 16777216 to 33554432 |
| [run-info](run-info/c9g-table--run-info.md) | 7 |  |  |  |  |
