ParetoBench harness bench, task set 3c3185f48a7f97a0, 120 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 120 rows, pb 0.9.0. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model sonnet (Claude subscription model (Claude Code login). Rates are the public list price per token, for comparison only; runs draw on the plan. Stock pi and stock dsh have no route to it.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 40/40 | 0.91-1.00 | 280 | 3,183,227/78,095 | 29,558 | 0.8097 | 0.0202 | 0.8097 | 7.7 | 10.7 | 4.0 | no | yes |
| gauss | 40/40 | 0.91-1.00 | 268 | 1,579,368/433,354 | 27,038 | 1.5122 | 0.0378 | 1.5122 | 10.4 | 15.0 | 1.0 | no | no |
| steak-pi | 40/40 | 0.91-1.00 | 236 | 460,706/104,160 | 19,924 | 0.5062 | 0.0127 | 0.5062 | 9.1 | 12.1 | 3.0 | yes | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| claude-code | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| gauss | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |

gauss vs claude-code, paired on 40 (task, rep) pairs; gauss cheaper in 5/40 pairs; correct 40 vs 40

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 1.87 | 1.66-2.09 |
| total_input | 0.62 | 0.57-0.67 |
| output | 0.91 | 0.83-1.01 |
| wall_time | 1.42 | 1.32-1.52 |

Verdict: **worse**.

steak-pi vs claude-code, paired on 40 (task, rep) pairs; steak-pi cheaper in 36/40 pairs; correct 40 vs 40

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.63 | 0.50-0.77 |
| total_input | 0.17 | 0.16-0.19 |
| output | 0.67 | 0.60-0.76 |
| wall_time | 1.19 | 1.09-1.30 |

Verdict: **better**.

| task | claude-code | gauss | steak-pi |
|---|---|---|---|
| h1 | 2/2 | 2/2 | 2/2 |
| h10 | 2/2 | 2/2 | 2/2 |
| h11 | 2/2 | 2/2 | 2/2 |
| h12 | 2/2 | 2/2 | 2/2 |
| h2 | 2/2 | 2/2 | 2/2 |
| h3 | 2/2 | 2/2 | 2/2 |
| h4 | 2/2 | 2/2 | 2/2 |
| h5 | 2/2 | 2/2 | 2/2 |
| h6 | 2/2 | 2/2 | 2/2 |
| h7 | 2/2 | 2/2 | 2/2 |
| h8 | 2/2 | 2/2 | 2/2 |
| h9 | 2/2 | 2/2 | 2/2 |
| t1 | 2/2 | 2/2 | 2/2 |
| t2 | 2/2 | 2/2 | 2/2 |
| t3 | 2/2 | 2/2 | 2/2 |
| t4 | 2/2 | 2/2 | 2/2 |
| t5 | 2/2 | 2/2 | 2/2 |
| t6 | 2/2 | 2/2 | 2/2 |
| t7 | 2/2 | 2/2 | 2/2 |
| t8 | 2/2 | 2/2 | 2/2 |

