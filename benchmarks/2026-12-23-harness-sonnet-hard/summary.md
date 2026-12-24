ParetoBench harness bench, task set 97f011855e737622, 90 rows

ParetoBench **harness** bench. Task set `97f011855e737622`, 90 rows, pb 0.10.0. Bootstrap: 5000 resamples of tasks with all their repeats, seed 1.

model sonnet (Claude subscription model (Claude Code login). Rates are the public list price per token, for comparison only; runs draw on the plan. Stock pi and stock dsh have no route to it.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 30/30 | 0.89-1.00 | 290 | 4,515,892/460,016 | 234,117 | 4.6334 | 0.1544 | 4.6334 | 50.0 | 158.2 | 4.0 | no | no |
| gauss | 29/30 | 0.83-0.99 | 232 | 859,138/322,988 | 155,542 | 2.9337 | 0.1012 | 2.9337 | 26.9 | 156.0 | 3.0 | yes | yes |
| steak-pi | 30/30 | 0.89-1.00 | 286 | 1,227,972/371,220 | 210,732 | 3.7156 | 0.1239 | 3.7156 | 41.8 | 161.0 | 4.0 | yes | yes |

| harness | pass@k | pass^k | timeouts | harness errors | correct per repeat |
|---|---|---|---|---|---|
| claude-code | 1.00 (k=2) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 |
| gauss | 1.00 (k=2) | 0.93 | 0 | 0 | r0=1.00 r1=0.93 |
| steak-pi | 1.00 (k=2) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 |

gauss vs claude-code, paired on 30 (task, rep) pairs; gauss cheaper in 28/30 pairs; correct 29 vs 30, exact test p=1.0000

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.63 | 0.51-0.74 |
| total_input | 0.24 | 0.17-0.31 |
| output | 0.66 | 0.52-0.78 |
| wall_time | 0.73 | 0.60-0.84 |

Verdict: **no clear difference**.

steak-pi vs claude-code, paired on 30 (task, rep) pairs; steak-pi cheaper in 22/30 pairs; correct 30 vs 30

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.80 | 0.58-0.99 |
| total_input | 0.32 | 0.22-0.47 |
| output | 0.90 | 0.63-1.10 |
| wall_time | 1.02 | 0.78-1.22 |

Verdict: **better**.

Tasks on which the entries differ in correctness: 1 of 15 (X5).

| task | claude-code | gauss | steak-pi |
|---|---|---|---|
| X1 | 2/2 | 2/2 | 2/2 |
| X10 | 2/2 | 2/2 | 2/2 |
| X11 | 2/2 | 2/2 | 2/2 |
| X12 | 2/2 | 2/2 | 2/2 |
| X13 | 2/2 | 2/2 | 2/2 |
| X14 | 2/2 | 2/2 | 2/2 |
| X15 | 2/2 | 2/2 | 2/2 |
| X2 | 2/2 | 2/2 | 2/2 |
| X3 | 2/2 | 2/2 | 2/2 |
| X4 | 2/2 | 2/2 | 2/2 |
| X5 | 2/2 | 1/2 | 2/2 |
| X6 | 2/2 | 2/2 | 2/2 |
| X7 | 2/2 | 2/2 | 2/2 |
| X8 | 2/2 | 2/2 | 2/2 |
| X9 | 2/2 | 2/2 | 2/2 |

