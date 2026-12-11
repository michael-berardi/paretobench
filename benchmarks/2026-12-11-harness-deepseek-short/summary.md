ParetoBench harness bench, task set 3c3185f48a7f97a0, 200 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 200 rows, pb 0.8.2. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model deepseek (per-token prices of the route; DSH cannot send the gateway's session-affinity headers on a declared route, Steak Pi does)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dsh | 40/40 | 0.91-1.00 | 201,525 | 1,472,163/0 | 54,135 | 0.0415 | 0.0010 | 0.0415 | 33.6 | 68.7 | 5.0 | no | no |
| gauss | 40/40 | 0.91-1.00 | 118,622 | 347,264/0 | 50,437 | 0.0311 | 0.0008 | 0.0311 | 23.4 | 50.3 | 4.0 | no | yes |
| pi | 40/40 | 0.91-1.00 | 121,847 | 648,197/0 | 43,570 | 0.0293 | 0.0007 | 0.0293 | 25.8 | 42.5 | 5.0 | no | no |
| steak-dsh | 40/40 | 0.91-1.00 | 117,447 | 750,340/0 | 29,301 | 0.0225 | 0.0006 | 0.0225 | 31.6 | 51.8 | 4.0 | yes | no |
| steak-pi | 40/40 | 0.91-1.00 | 127,181 | 608,451/0 | 31,676 | 0.0233 | 0.0006 | 0.0233 | 27.5 | 43.1 | 4.0 | no | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| dsh | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| gauss | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-dsh | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |

gauss vs dsh, paired on 40 (task, rep) pairs; gauss cheaper in 30/40 pairs; correct 40 vs 40

| measure | gauss/dsh | 95% CI |
|---|---|---|
| cost $ | 0.75 | 0.57-0.95 |
| total_input | 0.28 | 0.21-0.35 |
| output | 0.93 | 0.68-1.24 |
| wall_time | 0.69 | 0.58-0.82 |

Verdict: **better**.

pi vs dsh, paired on 40 (task, rep) pairs; pi cheaper in 30/40 pairs; correct 40 vs 40

| measure | pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.71 | 0.57-0.84 |
| total_input | 0.46 | 0.37-0.56 |
| output | 0.80 | 0.65-0.97 |
| wall_time | 0.78 | 0.66-0.90 |

Verdict: **better**.

steak-dsh vs dsh, paired on 40 (task, rep) pairs; steak-dsh cheaper in 32/40 pairs; correct 40 vs 40

| measure | steak-dsh/dsh | 95% CI |
|---|---|---|
| cost $ | 0.54 | 0.45-0.67 |
| total_input | 0.52 | 0.45-0.60 |
| output | 0.54 | 0.43-0.71 |
| wall_time | 0.83 | 0.70-0.99 |

Verdict: **better**.

steak-pi vs dsh, paired on 40 (task, rep) pairs; steak-pi cheaper in 34/40 pairs; correct 40 vs 40

| measure | steak-pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.56 | 0.45-0.72 |
| total_input | 0.44 | 0.37-0.54 |
| output | 0.59 | 0.47-0.76 |
| wall_time | 0.71 | 0.60-0.83 |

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

