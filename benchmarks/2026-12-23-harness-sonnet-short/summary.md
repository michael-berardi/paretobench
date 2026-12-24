ParetoBench harness bench, task set 3c3185f48a7f97a0, 180 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 180 rows, pb 0.10.0. Bootstrap: 5000 resamples of tasks with all their repeats, seed 1.

model sonnet (Claude subscription model (Claude Code login). Rates are the public list price per token, for comparison only; runs draw on the plan. Stock pi and stock dsh have no route to it.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 60/60 | 0.94-1.00 | 396 | 4,660,337/165,379 | 40,640 | 1.5347 | 0.0256 | 1.5347 | 6.5 | 9.8 | 3.0 | no | no |
| gauss | 60/60 | 0.94-1.00 | 352 | 617,282/103,108 | 24,801 | 0.7229 | 0.0120 | 0.7229 | 5.3 | 7.2 | 3.0 | yes | yes |
| steak-pi | 60/60 | 0.94-1.00 | 350 | 778,056/156,977 | 30,439 | 1.0108 | 0.0168 | 1.0108 | 10.3 | 13.0 | 3.0 | no | no |

| harness | pass@k | pass^k | timeouts | harness errors | correct per repeat |
|---|---|---|---|---|---|
| claude-code | 1.00 (k=3) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| gauss | 1.00 (k=3) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| steak-pi | 1.00 (k=3) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 r2=1.00 |

gauss vs claude-code, paired on 60 (task, rep) pairs; gauss cheaper in 58/60 pairs; correct 60 vs 60

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.47 | 0.39-0.56 |
| total_input | 0.15 | 0.13-0.17 |
| output | 0.61 | 0.55-0.68 |
| wall_time | 0.76 | 0.71-0.82 |

Verdict: **better**.

steak-pi vs claude-code, paired on 60 (task, rep) pairs; steak-pi cheaper in 56/60 pairs; correct 60 vs 60

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.66 | 0.49-0.84 |
| total_input | 0.19 | 0.16-0.24 |
| output | 0.75 | 0.67-0.85 |
| wall_time | 1.48 | 1.35-1.62 |

Verdict: **better**.

Tasks on which the entries differ in correctness: 0 of 20. This run compares cost and time; it says nothing about ability.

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

