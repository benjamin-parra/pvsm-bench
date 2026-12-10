# PVSM measurements

Data, harness and analysis code for the paper on PVSM (parallel sorting by regular sampling with portable SIMD).

| Folder | What it holds |
|---|---|
| [`data/`](data/pvsm-data.md) | Every AWS measurement of the paper, as a tree: platform, study, campaign, leaf. Start at the note in each folder. |
| [`figures/`](figures/figures.md) | The figures of the paper and the supplement, with the data each one reads. |
| `protocol/` | The plan of 22 September 2026, with two machine names replaced, and the SHA-256 of the original. |
| `harness/` | The benchmark program, the matrices of every tier and the baselines' adapters. |
| `measurement/scripts/` | The scripts that ran inside each instance. They power the machine off only if `POWER_OFF_AT_END` is set. |
| [`measurement/windows-origami/`](measurement/windows-origami/README.md) | The Windows side of the comparison with Origami: the two drivers, the build recipe, the scripts of the exponential and normal campaigns and the hashes of the binaries. |
| [`development-machines/`](development-machines/README.md) | Two exploratory studies from development machines that the paper cites in Section 3 (the guard ratio and the rule for `B`). |
| `analysis/` | Scripts that rebuild every table and figure from `data/`, and the checks of the data tree. |
| `library/` (Zenodo archive only) | The source of PVSM: release v0.1.1, cited by the paper, and the v0.1.0 headers that were measured. On GitHub it lives at <https://github.com/benjamin-parra/PVSM>. |

Rebuild the tables and figures: `analysis/run_pipeline.sh`. Check the data tree: `python3 analysis/check_index.py .`.

The code that produced the main campaigns is the PVSM header with SHA-256 starting `145c94650a`, which is the `src_sha256` column of the result tables.

## Licenses and citation

Code: MIT (`LICENSE`). Data, figures and documents: CC BY 4.0 (`LICENSE-DATA.md`). Third-party components: `NOTICE.md`. How to cite: `CITATION.cff`, archive DOI 10.5281/zenodo.24914963.
