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
| Guard ratio 1.01 and 64 | `development-machines/guard-ratio/` |
| Rule for B: worst loss 8.4%, 4.8% and 1.5% | `development-machines/b-rule-oracle/`, see its README |
| H1, H2 verdicts, P̄ per cell (and PP of the plan, for the deviation) | `stats.py`, `make_arm_table.py`, `h2_verdicts.csv` |
| Origami against PVSM | `make_fig_origami.py`, `make_wexp_table.py` |

The bootstrap seeds are fixed in each script, so the upper limits repeat exactly.
