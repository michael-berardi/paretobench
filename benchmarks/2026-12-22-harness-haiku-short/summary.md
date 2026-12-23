ParetoBench harness bench, task set 3c3185f48a7f97a0, 180 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 180 rows, pb 0.9.3. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model haiku (Claude subscription model. Stock pi has no route to it; the steak-pi arm reaches it through Steak Pi's own provider.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 60/60 | 0.94-1.00 | 488 | 5,989,522/246,191 | 103,734 | 0.1610 | 0.0027 | 0.1610 | 7.6 | 16.4 | 5.0 | no | no |
| gauss | 60/60 | 0.94-1.00 | 428 | 847,660/148,166 | 48,299 | 0.0623 | 0.0010 | 0.0623 | 5.4 | 10.1 | 1.0 | yes | yes |
| steak-pi | 60/60 | 0.94-1.00 | 502 | 1,177,677/172,010 | 63,442 | 0.0779 | 0.0013 | 0.0779 | 11.2 | 22.8 | 3.0 | no | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| claude-code | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| gauss | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| steak-pi | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |

gauss vs claude-code, paired on 60 (task, rep) pairs; gauss cheaper in 59/60 pairs; correct 60 vs 60

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.39 | 0.34-0.44 |
| total_input | 0.16 | 0.14-0.18 |
| output | 0.47 | 0.41-0.53 |
| wall_time | 0.67 | 0.61-0.73 |

Verdict: **better**.

steak-pi vs claude-code, paired on 60 (task, rep) pairs; steak-pi cheaper in 60/60 pairs; correct 60 vs 60

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.48 | 0.42-0.55 |
| total_input | 0.22 | 0.19-0.25 |
| output | 0.61 | 0.54-0.68 |
| wall_time | 1.39 | 1.27-1.51 |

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

