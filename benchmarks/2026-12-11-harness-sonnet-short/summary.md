ParetoBench harness bench, task set 3c3185f48a7f97a0, 120 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 120 rows, pb 0.8.2. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model sonnet (Claude subscription model (Claude Code login). Rates are the public list price per token, for comparison only; runs draw on the plan. Stock pi and stock dsh have no route to it.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 40/40 | 0.91-1.00 | 282 | 3,200,629/70,152 | 27,178 | 0.7678 | 0.0192 | 0.7678 | 11.1 | 19.3 | 4.0 | no | no |
| gauss | 40/40 | 0.91-1.00 | 358 | 198,098/52,349 | 22,571 | 0.3771 | 0.0094 | 0.3771 | 10.8 | 16.2 | 3.5 | yes | yes |
| steak-pi | 40/40 | 0.91-1.00 | 288 | 579,129/51,874 | 20,814 | 0.3963 | 0.0099 | 0.3963 | 14.9 | 24.3 | 3.0 | no | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| claude-code | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| gauss | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |

gauss vs claude-code, paired on 40 (task, rep) pairs; gauss cheaper in 40/40 pairs; correct 40 vs 40

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.49 | 0.45-0.53 |
| total_input | 0.08 | 0.07-0.08 |
| output | 0.83 | 0.74-0.93 |
| wall_time | 0.94 | 0.85-1.05 |

Verdict: **better**.

steak-pi vs claude-code, paired on 40 (task, rep) pairs; steak-pi cheaper in 39/40 pairs; correct 40 vs 40

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.52 | 0.46-0.58 |
| total_input | 0.19 | 0.17-0.22 |
| output | 0.77 | 0.68-0.87 |
| wall_time | 1.29 | 1.17-1.43 |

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

