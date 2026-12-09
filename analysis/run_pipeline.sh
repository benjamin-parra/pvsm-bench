#!/usr/bin/env bash
# Rebuilds cells*.csv, ratios*.csv and the final figures from the published tree.
set -e
cd "$(dirname "$0")/.."
python3 analysis/flat_view.py --data data --out build/flat
cp analysis/stats.py analysis/stats_normal.py analysis/stats_sweep.py analysis/stats_integer.py analysis/stats_timed_alloc.py analysis/stats_pair_b.py analysis/make_figures.py analysis/make_arm_table.py analysis/make_fig_origami.py analysis/stats_win_normal.py analysis/make_wexp_table.py analysis/stats_normreuse.py analysis/make_normal_table.py build/flat/
cd build/flat
python3 stats.py && python3 stats_normal.py && python3 stats_normreuse.py && python3 make_normal_table.py tab_normal.tex && python3 stats_sweep.py && python3 stats_integer.py && python3 stats_timed_alloc.py && python3 stats_pair_b.py && python3 make_figures.py && python3 make_arm_table.py cells.csv ratios.csv tab_endpoint_arm.tex h2_verdicts.csv && python3 make_fig_origami.py cells.csv F8_origami_col && python3 stats_win_normal.py && python3 make_wexp_table.py 2026-12-07_aws-m8a16x-win-exp512/Wexp.csv table-origami-exponential.tex origami_fix2_512 16 2026-12-09_aws-m8a16x-win-normal2/Wnormal.csv
