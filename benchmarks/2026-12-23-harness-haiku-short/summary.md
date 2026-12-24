ParetoBench harness bench, task set 3c3185f48a7f97a0, 180 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 180 rows, pb 0.10.0. Bootstrap: 5000 resamples of tasks with all their repeats, seed 1.

model haiku (Claude subscription model. Stock pi has no route to it; the steak-pi arm reaches it through Steak Pi's own provider.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 60/60 | 0.94-1.00 | 480 | 5,894,334/248,976 | 100,018 | 0.1588 | 0.0026 | 0.1588 | 7.8 | 15.7 | 5.0 | no | no |
| gauss | 60/60 | 0.94-1.00 | 462 | 998,747/173,176 | 53,338 | 0.0713 | 0.0012 | 0.0713 | 5.8 | 11.5 | 3.0 | yes | yes |
| steak-pi | 60/60 | 0.94-1.00 | 448 | 1,064,486/186,175 | 76,601 | 0.0862 | 0.0014 | 0.0862 | 11.3 | 19.5 | 3.0 | no | no |

| harness | pass@k | pass^k | timeouts | harness errors | correct per repeat |
|---|---|---|---|---|---|
| claude-code | 1.00 (k=3) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| gauss | 1.00 (k=3) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| steak-pi | 1.00 (k=3) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 r2=1.00 |

gauss vs claude-code, paired on 60 (task, rep) pairs; gauss cheaper in 58/60 pairs; correct 60 vs 60

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.45 | 0.37-0.53 |
| total_input | 0.19 | 0.15-0.24 |
| output | 0.53 | 0.47-0.59 |
| wall_time | 0.72 | 0.66-0.79 |

Verdict: **better**.

steak-pi vs claude-code, paired on 60 (task, rep) pairs; steak-pi cheaper in 58/60 pairs; correct 60 vs 60

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.54 | 0.40-0.70 |
| total_input | 0.20 | 0.16-0.25 |
| output | 0.77 | 0.61-0.90 |
| wall_time | 1.37 | 1.23-1.53 |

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

