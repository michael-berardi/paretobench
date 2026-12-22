ParetoBench harness bench, task set 3c3185f48a7f97a0, 180 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 180 rows, pb 0.9.3. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model sonnet (Claude subscription model (Claude Code login). Rates are the public list price per token, for comparison only; runs draw on the plan. Stock pi and stock dsh have no route to it.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 60/60 | 0.94-1.00 | 418 | 4,783,630/88,872 | 44,260 | 1.2773 | 0.0213 | 1.2773 | 18.1 | 32.5 | 4.0 | no | no |
| gauss | 60/60 | 0.94-1.00 | 390 | 590,761/44,909 | 28,663 | 0.5261 | 0.0088 | 0.5261 | 15.4 | 30.6 | 1.0 | yes | yes |
| steak-pi | 60/60 | 0.94-1.00 | 354 | 779,308/122,724 | 30,490 | 0.8744 | 0.0146 | 0.8744 | 64.2 | 174.7 | 3.0 | no | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| claude-code | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| gauss | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| steak-pi | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |

gauss vs claude-code, paired on 60 (task, rep) pairs; gauss cheaper in 60/60 pairs; correct 60 vs 60

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.41 | 0.38-0.44 |
| total_input | 0.13 | 0.12-0.14 |
| output | 0.65 | 0.60-0.70 |
| wall_time | 0.82 | 0.68-0.96 |

Verdict: **better**.

steak-pi vs claude-code, paired on 60 (task, rep) pairs; steak-pi cheaper in 53/60 pairs; correct 60 vs 60

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.68 | 0.61-0.76 |
| total_input | 0.19 | 0.17-0.20 |
| output | 0.69 | 0.62-0.77 |
| wall_time | 3.77 | 3.07-4.62 |

Verdict: **better**.

| task | claude-code | gauss | steak-pi |
|---|---|---|---|
| h1 | 3/3 | 3/3 | 3/3 |
| h10 | 3/3 | 3/3 | 3/3 |
| h11 | 3/3 | 3/3 | 3/3 |
| h12 | 3/3 | 3/3 | 3/3 |
| h2 | 3/3 | 3/3 | 3/3 |
| h3 | 3/3 | 3/3 | 3/3 |
| h4 | 3/3 | 3/3 | 3/3 |
| h5 | 3/3 | 3/3 | 3/3 |
| h6 | 3/3 | 3/3 | 3/3 |
| h7 | 3/3 | 3/3 | 3/3 |
| h8 | 3/3 | 3/3 | 3/3 |
| h9 | 3/3 | 3/3 | 3/3 |
| t1 | 3/3 | 3/3 | 3/3 |
| t2 | 3/3 | 3/3 | 3/3 |
| t3 | 3/3 | 3/3 | 3/3 |
| t4 | 3/3 | 3/3 | 3/3 |
| t5 | 3/3 | 3/3 | 3/3 |
| t6 | 3/3 | 3/3 | 3/3 |
| t7 | 3/3 | 3/3 | 3/3 |
| t8 | 3/3 | 3/3 | 3/3 |

