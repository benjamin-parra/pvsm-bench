---
type: study
id: zen5-windows--origami-comparison
---

# zen5-windows--origami-comparison

Up: [zen5-windows](../zen5-windows.md)

| Campaign | Date | Machine | Status | Role (suggested) | Leaves | Size |
|---|---|---|---|---|---|---|
| [2026-11-01_aws-m8a16x-win-levelB](2026-11-01_aws-m8a16x-win-levelB/2026-11-01_aws-m8a16x-win-levelB.md) | 2026-11-01 | m8a.16xlarge | no marker | preliminary | 1 | 0.0 MB |
| [2026-11-02_aws-m8a16x-win-W1](2026-11-02_aws-m8a16x-win-W1/2026-11-02_aws-m8a16x-win-W1.md) | 2026-11-02 | m8a.16xlarge | DONE | unclassified | 2 | 0.1 MB |
| [2026-12-06_aws-m8a16x-win-exp](2026-12-06_aws-m8a16x-win-exp/2026-12-06_aws-m8a16x-win-exp.md) | 2026-12-06 | m8a.16xlarge | DONE | supporting | 2 | 0.1 MB |
| [2026-12-06_aws-m8a8x-win-fix](2026-12-06_aws-m8a8x-win-fix/2026-12-06_aws-m8a8x-win-fix.md) | 2026-12-06 | m8a.8xlarge | DONE | supporting | 2 | 0.1 MB |
| [2026-12-07_aws-m8a16x-win-exp512](2026-12-07_aws-m8a16x-win-exp512/2026-12-07_aws-m8a16x-win-exp512.md) | 2026-12-07 | m8a.16xlarge | DONE | supporting | 2 | 0.1 MB |
| [2026-12-09_aws-m8a16x-win-normal2](2026-12-09_aws-m8a16x-win-normal2/2026-12-09_aws-m8a16x-win-normal2.md) | 2026-12-09 | m8a.16xlarge | DONE | unclassified | 2 | 0.0 MB |

## Relations between campaigns

- `m8a16x-win-levelB`: First Windows run on the Zen 5 family; superseded by m8a16x-win-W1
- `m8a16x-win-exp`: Origami with the duplicates fix and AVX2 registers (origami_fix2) and PVSM with exponential keys; uniform control cells; superseded by m8a16x-win-exp512 for the comparison with AVX-512
