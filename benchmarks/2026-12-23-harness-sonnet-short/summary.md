ParetoBench harness bench, task set 3c3185f48a7f97a0, 180 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 180 rows, pb 0.9.4. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model sonnet (Claude subscription model (Claude Code login). Rates are the public list price per token, for comparison only; runs draw on the plan. Stock pi and stock dsh have no route to it.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 60/60 | 0.94-1.00 | 402 | 4,715,531/161,095 | 42,427 | 1.5410 | 0.0257 | 1.5410 | 6.4 | 9.8 | 3.0 | no | no |
| gauss | 60/60 | 0.94-1.00 | 352 | 594,570/109,849 | 24,355 | 0.7431 | 0.0124 | 0.7431 | 4.9 | 6.4 | 1.0 | yes | yes |
| steak-pi | 60/60 | 0.94-1.00 | 354 | 750,870/127,267 | 30,129 | 0.8862 | 0.0148 | 0.8862 | 8.8 | 11.4 | 3.0 | no | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| claude-code | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| gauss | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| steak-pi | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |

gauss vs claude-code, paired on 60 (task, rep) pairs; gauss cheaper in 58/60 pairs; correct 60 vs 60

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.48 | 0.40-0.57 |
| total_input | 0.14 | 0.13-0.16 |
| output | 0.57 | 0.53-0.62 |
| wall_time | 0.71 | 0.67-0.75 |

Verdict: **better**.

steak-pi vs claude-code, paired on 60 (task, rep) pairs; steak-pi cheaper in 58/60 pairs; correct 60 vs 60

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.58 | 0.47-0.73 |
| total_input | 0.18 | 0.16-0.22 |
| output | 0.71 | 0.66-0.77 |
| wall_time | 1.27 | 1.19-1.35 |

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

