ParetoBench harness bench, task set 3c3185f48a7f97a0, 120 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 120 rows, pb 0.9.0. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model haiku (Claude subscription model. Stock pi has no route to it; the steak-pi arm reaches it through Steak Pi's own provider.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 40/40 | 0.91-1.00 | 306 | 3,724,350/181,683 | 66,211 | 0.1067 | 0.0027 | 0.1067 | 8.2 | 14.7 | 5.0 | no | yes |
| gauss | 40/40 | 0.91-1.00 | 344 | 2,433,709/521,349 | 76,739 | 0.1670 | 0.0042 | 0.1670 | 13.8 | 24.7 | 1.0 | no | no |
| steak-pi | 40/40 | 0.91-1.00 | 330 | 726,501/172,942 | 48,650 | 0.0662 | 0.0017 | 0.0662 | 10.6 | 18.4 | 4.0 | yes | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| claude-code | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| gauss | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |

gauss vs claude-code, paired on 40 (task, rep) pairs; gauss cheaper in 4/40 pairs; correct 40 vs 40

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 1.56 | 1.41-1.76 |
| total_input | 0.76 | 0.68-0.84 |
| output | 1.16 | 1.05-1.28 |
| wall_time | 1.50 | 1.37-1.65 |

Verdict: **worse**.

steak-pi vs claude-code, paired on 40 (task, rep) pairs; steak-pi cheaper in 39/40 pairs; correct 40 vs 40

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.62 | 0.51-0.75 |
| total_input | 0.23 | 0.20-0.27 |
| output | 0.73 | 0.64-0.82 |
| wall_time | 1.29 | 1.20-1.40 |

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

