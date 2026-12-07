# Development machines: two exploratory studies

These are the only measurements in the paper that did not run on AWS. Neither decides a hypothesis. Both are cited in Section 3 (the guard ratio and the rule for the bucket count `B`), where the paper calls them exploratory.

| Folder | What it is | Where the paper uses it |
|---|---|---|
| [`guard-ratio/`](guard-ratio/) | The pivot guard of PVSM run on synthetic inputs, counting keys per bucket. It measures no time, so the numbers do not depend on the machine. | "The guard ratio" paragraph: 1.01 times the fair share for uniform and exponential keys, 64 times for sorted and almost sorted input, 1.01 after the fallback. |
| [`b-rule-oracle/`](b-rule-oracle/) | Full sweeps of `B` on three development machines (a Ryzen 5 5600X desktop, a Threadripper PRO 5975WX workstation and a node of a university supercomputer) and the evaluation of the rule for `B` against the best `B` of each point. | "The parameter B" paragraph: the worst loss of the shipped rule against the best `B`, 8.4%, 4.8% and 1.5%. |

The workstation is called `workstation` in these files, as in the rest of the artifact.

## Reproduce the numbers

```bash
# guard ratio (the probe needs Highway and the PVSM sources, see guard_ratio_probe.cpp for the build line)
python3 development-machines/guard-ratio/summarize.py development-machines/guard-ratio/guard_ratio.csv

# loss of the rule for B: row "T=1 -> 1; max(4, bal, [T>=3] n*s/(2*L3/min(T,sharers)))" of the first table
python3 development-machines/b-rule-oracle/analyze_oracle.py --res development-machines/b-rule-oracle --md /tmp/oracle_analysis.md
```

The row gives 8.4% (desktop), 4.8% (workstation) and 1.5% (Supercomputer) as the maximum over every (type, n, threads) point, and 1.1%, 0.5% and 0.1% as the mean.

`SHA256SUMS` lists every file. The results were produced before the AWS campaigns and are not part of `data/`, which holds only AWS runs.
