# Numbers of the text that are not in a table

Each line says where a number of the paper comes from. Run `analysis/run_pipeline.sh` first, then the command.

| Claim in the paper | Source |
|---|---|
| Integer sorts: six wins, upper limit at most 1.17 in nine of 12 cells, 1.19 / 2.0 / 1.22, 15% and 13% | `build/flat/stats_integer.py` writes `integer_si.csv` |
| IPS2Ra ahead of IPS4o in 9 of 12 cells, 1.07 to 1.28 times, reusable sorter within 2.5% | same script, last lines |
| Energy against the integer sorts: less in seven cells, at most 2.4 times | same script, "energy:" line |
| H1 with the allocation timed: 19 to 33% slower, fastest in 20 of 24, four cells behind, H1 in 22 of 24 | `stats_timed_alloc.py` writes `timed_alloc.csv` |
| H3 pair (b): ratios 1.03 to 1.13, eight cells decided, four undecided with upper limits 1.20 to 1.36 | `stats_pair_b.py` writes `pair_b.csv` |
| Normal keys: 1.00 to 1.04 times the campaign time on uniform keys, within 0.7% of uniform in 10 cells | `cells_normal.csv` against `cells.csv` (pvsm, uniform) |
| Normal keys table (Table 5): IPS4o with a reused buffer over PVSM, 1.73 to 3.00 times on Zen 5 and 1.49, 1.50, 1.00, 1.00 on Graviton5 | `build/flat/stats_normreuse.py` writes `ratios_normreuse.csv`, `make_normal_table.py` writes `tab_normal.tex` |
| Guard ratio 1.01 and 64 | `development-machines/guard-ratio/` |
| Rule for B: worst loss 8.4%, 4.8% and 1.5% | `development-machines/b-rule-oracle/`, see its README |
| H1, H2 verdicts, P̄ per cell (and PP of the plan, for the deviation) | `stats.py`, `make_arm_table.py`, `h2_verdicts.csv` |
| Origami against PVSM | `make_fig_origami.py`, `make_wexp_table.py` |
| Origami on normal keys: 187 repetitions, all sorted; PVSM faster by 1.62 to 2.60 times in the five anchor cells; both programs within 6% of the uniform times of earlier sessions; uniform control 0.248 and 0.464 ns per key against 0.251 and 0.482 | `build/flat/stats_win_normal.py` (reads `2026-12-09_aws-m8a16x-win-normal2/Wnormal.csv`) |
| Table S6 (exponential and normal keys, Origami with the changes against PVSM) | `make_wexp_table.py`, last argument the normal-keys table, writes `table-origami-exponential.tex` |
| Figure 8 with the normal keys as triangles | `make_fig_origami.py` writes `F8_origami_col.pdf` and `.png`, identical to the one in the paper |

The bootstrap seeds are fixed in each script, so the upper limits repeat exactly.
