ParetoBench harness bench, task set 3c3185f48a7f97a0, 180 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 180 rows, pb 0.9.3. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model sonnet (Claude subscription model (Claude Code login). Rates are the public list price per token, for comparison only; runs draw on the plan. Stock pi and stock dsh have no route to it.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 60/60 | 0.94-1.00 | 426 | 4,835,530/130,337 | 43,764 | 1.4434 | 0.0241 | 1.4434 | 6.8 | 11.2 | 4.0 | no | yes |
| gauss | 60/60 | 0.94-1.00 | 390 | 604,474/50,312 | 29,580 | 0.5583 | 0.0093 | 0.5583 | 6.9 | 9.5 | 1.0 | yes | no |
| steak-pi | 60/60 | 0.94-1.00 | 346 | 703,948/111,298 | 29,371 | 0.8100 | 0.0135 | 0.8100 | 9.8 | 12.0 | 3.0 | no | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| claude-code | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| gauss | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |
| steak-pi | 1.00 (k=3) | 1.00 | 0 | r0=1.00 r1=1.00 r2=1.00 |

gauss vs claude-code, paired on 60 (task, rep) pairs; gauss cheaper in 60/60 pairs; correct 60 vs 60

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.39 | 0.36-0.42 |
| total_input | 0.13 | 0.12-0.14 |
| output | 0.68 | 0.63-0.72 |
| wall_time | 0.93 | 0.88-0.98 |

Verdict: **better**.

steak-pi vs claude-code, paired on 60 (task, rep) pairs; steak-pi cheaper in 57/60 pairs; correct 60 vs 60

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.56 | 0.49-0.63 |
| total_input | 0.16 | 0.15-0.17 |
| output | 0.67 | 0.61-0.74 |
| wall_time | 1.28 | 1.18-1.39 |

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

