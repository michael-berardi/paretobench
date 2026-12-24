ParetoBench harness bench, task set 97f011855e737622, 90 rows

ParetoBench **harness** bench. Task set `97f011855e737622`, 90 rows, pb 0.10.0. Bootstrap: 5000 resamples of tasks with all their repeats, seed 1.

model haiku (Claude subscription model. Stock pi has no route to it; the steak-pi arm reaches it through Steak Pi's own provider.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 29/30 | 0.83-0.99 | 722 | 31,627,896/1,481,124 | 1,128,557 | 1.1769 | 0.0406 | 1.1769 | 68.1 | 551.6 | 8.0 | yes | yes |
| gauss | 26/30 | 0.70-0.95 | 494 | 11,757,776/985,816 | 725,182 | 0.6774 | 0.0261 | 0.6774 | 48.9 | 366.8 | 6.0 | yes | yes |
| steak-pi | 26/30 | 0.70-0.95 | 530 | 4,681,885/792,841 | 1,309,335 | 0.8601 | 0.0331 | 0.8601 | 91.2 | 818.6 | 6.5 | no | no |

| harness | pass@k | pass^k | timeouts | harness errors | correct per repeat |
|---|---|---|---|---|---|
| claude-code | 1.00 (k=2) | 0.93 | 0 | 0 | r0=0.93 r1=1.00 |
| gauss | 1.00 (k=2) | 0.73 | 1 | 0 | r0=1.00 r1=0.73 |
| steak-pi | 0.93 (k=2) | 0.80 | 3 | 0 | r0=0.80 r1=0.93 |

gauss vs claude-code, paired on 30 (task, rep) pairs; gauss cheaper in 26/29 pairs; correct 26 vs 29, exact test p=0.2500

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.72 | 0.54-0.88 |
| total_input | 0.54 | 0.22-0.95 |
| output | 0.76 | 0.66-0.84 |
| wall_time | 0.93 | 0.73-1.07 |

Verdict: **no clear difference**.

steak-pi vs claude-code, paired on 30 (task, rep) pairs; steak-pi cheaper in 25/30 pairs; correct 26 vs 29, exact test p=0.5000

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.73 | 0.40-1.32 |
| total_input | 0.17 | 0.08-0.65 |
| output | 1.16 | 0.66-1.76 |
| wall_time | 1.55 | 1.23-2.14 |

Verdict: **no clear difference**.

Runs that failed without a usage record: gauss 1. Their cost is unknown: it is missing from the totals, and the ratios of cost and tokens leave these pairs out.

Tasks on which the entries differ in correctness: 5 of 15 (X13, X14, X15, X4, X7).

| task | claude-code | gauss | steak-pi |
|---|---|---|---|
| X1 | 2/2 | 2/2 | 2/2 |
| X10 | 2/2 | 2/2 | 2/2 |
| X11 | 2/2 | 2/2 | 2/2 |
| X12 | 2/2 | 2/2 | 2/2 |
| X13 | 2/2 | 1/2 | 0/2 |
| X14 | 2/2 | 1/2 | 1/2 |
| X15 | 1/2 | 1/2 | 2/2 |
| X2 | 2/2 | 2/2 | 2/2 |
| X3 | 2/2 | 2/2 | 2/2 |
| X4 | 2/2 | 2/2 | 1/2 |
| X5 | 2/2 | 2/2 | 2/2 |
| X6 | 2/2 | 2/2 | 2/2 |
| X7 | 2/2 | 1/2 | 2/2 |
| X8 | 2/2 | 2/2 | 2/2 |
| X9 | 2/2 | 2/2 | 2/2 |

