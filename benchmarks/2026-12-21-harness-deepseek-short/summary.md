ParetoBench harness bench, task set 3c3185f48a7f97a0, 200 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 200 rows, pb 0.9.0. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model deepseek (per-token prices of the route; DSH cannot send the gateway's session-affinity headers on a declared route, Steak Pi does)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dsh | 40/40 | 0.91-1.00 | 193,505 | 1,346,048/0 | 43,892 | 0.0354 | 0.0009 | 0.0354 | 9.0 | 15.4 | 5.0 | no | no |
| gauss | 40/40 | 0.91-1.00 | 196,443 | 521,984/0 | 54,927 | 0.0369 | 0.0009 | 0.0369 | 8.4 | 18.4 | 5.0 | no | no |
| pi | 40/40 | 0.91-1.00 | 321,913 | 369,536/0 | 32,542 | 0.0294 | 0.0007 | 0.0294 | 7.7 | 13.7 | 5.0 | no | yes |
| steak-dsh | 40/40 | 0.91-1.00 | 180,063 | 832,512/0 | 41,107 | 0.0310 | 0.0008 | 0.0310 | 8.6 | 13.1 | 5.0 | no | no |
| steak-pi | 40/40 | 0.91-1.00 | 302,497 | 391,552/0 | 30,537 | 0.0278 | 0.0007 | 0.0278 | 8.5 | 15.4 | 5.0 | yes | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| dsh | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| gauss | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-dsh | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |

gauss vs dsh, paired on 40 (task, rep) pairs; gauss cheaper in 25/40 pairs; correct 40 vs 40

| measure | gauss/dsh | 95% CI |
|---|---|---|
| cost $ | 1.04 | 0.82-1.31 |
| total_input | 0.47 | 0.37-0.59 |
| output | 1.25 | 0.98-1.60 |
| wall_time | 1.01 | 0.83-1.22 |

Verdict: **no clear difference**.

pi vs dsh, paired on 40 (task, rep) pairs; pi cheaper in 31/40 pairs; correct 40 vs 40

| measure | pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.83 | 0.73-0.94 |
| total_input | 0.45 | 0.39-0.54 |
| output | 0.74 | 0.63-0.87 |
| wall_time | 0.89 | 0.77-1.02 |

Verdict: **better**.

steak-dsh vs dsh, paired on 40 (task, rep) pairs; steak-dsh cheaper in 30/40 pairs; correct 40 vs 40

| measure | steak-dsh/dsh | 95% CI |
|---|---|---|
| cost $ | 0.88 | 0.70-1.06 |
| total_input | 0.66 | 0.56-0.79 |
| output | 0.94 | 0.73-1.16 |
| wall_time | 0.98 | 0.85-1.11 |

Verdict: **no clear difference**.

steak-pi vs dsh, paired on 40 (task, rep) pairs; steak-pi cheaper in 29/40 pairs; correct 40 vs 40

| measure | steak-pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.78 | 0.65-0.95 |
| total_input | 0.45 | 0.38-0.55 |
| output | 0.70 | 0.56-0.86 |
| wall_time | 0.99 | 0.85-1.14 |

Verdict: **better**.

| task | dsh | gauss | pi | steak-dsh | steak-pi |
|---|---|---|---|---|---|
| h1 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| h10 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| h11 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| h12 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| h2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| h3 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| h4 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| h5 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| h6 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| h7 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| h8 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| h9 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| t1 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| t2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| t3 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| t4 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| t5 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| t6 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| t7 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| t8 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |

