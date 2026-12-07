---
type: campaign
id: 2026-11-02_aws-m8azn-metal-refs
machine: m8azn.metal-12xl
status: no marker
---

# 2026-11-02_aws-m8azn-metal-refs

Up: [zen5-x86-linux--integer-and-library-references](../zen5-x86-linux--integer-and-library-references.md)

| Item | Value |
|---|---|
| Machine | m8azn.metal-12xl (AMD EPYC 9R05 64-Core Processor, 48 logical CPUs; type declared) |
| Run marker | no marker |
| Size | 0.8 MB |
| Measurement leaves | 3 |
| Rows in `cells*.csv` | 69 |

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [T7a_refs_bound](T7a_refs_bound/m8azn-metal-refs--T7a_refs_bound.md) | 3 | 650 | gnu_parallel, ips4o, pvsm | u32, u64 | 16777216 to 1073741824 |
| [T7b_refs_unbound](T7b_refs_unbound/m8azn-metal-refs--T7b_refs_unbound.md) | 3 | 215 | boost_bis, parlay, std_par, tbb | f32, f64, u32, u64 | 16777216 to 134217728 |
| [run-info](run-info/m8azn-metal-refs--run-info.md) | 7 | 11 |  |  |  |
