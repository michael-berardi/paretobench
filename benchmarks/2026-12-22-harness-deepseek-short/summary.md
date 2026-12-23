ParetoBench harness bench, task set 3c3185f48a7f97a0, 200 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 200 rows, pb 0.9.3. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model deepseek (per-token prices of the route; DSH cannot send the gateway's session-affinity headers on a declared route, Steak Pi does)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dsh | 40/40 | 0.91-1.00 | 196,924 | 1,535,488/0 | 47,209 | 0.0382 | 0.0010 | 0.0382 | 8.8 | 16.0 | 5.0 | no | no |
| gauss | 40/40 | 0.91-1.00 | 130,662 | 271,104/0 | 21,530 | 0.0167 | 0.0004 | 0.0167 | 5.9 | 11.1 | 3.5 | yes | yes |
| pi | 40/40 | 0.91-1.00 | 106,939 | 641,280/0 | 38,374 | 0.0261 | 0.0007 | 0.0261 | 6.8 | 13.6 | 4.0 | no | no |
| steak-dsh | 40/40 | 0.91-1.00 | 167,529 | 736,256/0 | 34,368 | 0.0267 | 0.0007 | 0.0267 | 9.1 | 13.4 | 5.0 | no | no |
| steak-pi | 40/40 | 0.91-1.00 | 62,937 | 693,120/0 | 33,095 | 0.0222 | 0.0006 | 0.0222 | 7.7 | 15.1 | 4.5 | no | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| dsh | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| gauss | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-dsh | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |

gauss vs dsh, paired on 40 (task, rep) pairs; gauss cheaper in 37/40 pairs; correct 40 vs 40

| measure | gauss/dsh | 95% CI |
|---|---|---|
| cost $ | 0.44 | 0.37-0.51 |
| total_input | 0.23 | 0.20-0.27 |
| output | 0.46 | 0.37-0.55 |
| wall_time | 0.57 | 0.49-0.64 |

Verdict: **better**.

pi vs dsh, paired on 40 (task, rep) pairs; pi cheaper in 36/40 pairs; correct 40 vs 40

| measure | pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.68 | 0.53-0.88 |
| total_input | 0.43 | 0.32-0.57 |
| output | 0.81 | 0.60-1.10 |
| wall_time | 0.82 | 0.67-1.02 |

Verdict: **better**.

steak-dsh vs dsh, paired on 40 (task, rep) pairs; steak-dsh cheaper in 34/40 pairs; correct 40 vs 40

| measure | steak-dsh/dsh | 95% CI |
|---|---|---|
| cost $ | 0.70 | 0.61-0.79 |
| total_input | 0.52 | 0.47-0.58 |
| output | 0.73 | 0.62-0.85 |
| wall_time | 0.84 | 0.76-0.92 |

Verdict: **better**.

steak-pi vs dsh, paired on 40 (task, rep) pairs; steak-pi cheaper in 39/40 pairs; correct 40 vs 40

| measure | steak-pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.58 | 0.49-0.67 |
| total_input | 0.44 | 0.37-0.52 |
| output | 0.70 | 0.58-0.83 |
| wall_time | 0.82 | 0.73-0.91 |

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

