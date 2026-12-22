ParetoBench harness bench, task set 3c3185f48a7f97a0, 200 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 200 rows, pb 0.9.3. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model deepseek (per-token prices of the route; DSH cannot send the gateway's session-affinity headers on a declared route, Steak Pi does)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dsh | 40/40 | 0.91-1.00 | 203,186 | 1,409,024/0 | 46,626 | 0.0375 | 0.0009 | 0.0375 | 13.4 | 20.5 | 5.0 | no | no |
| gauss | 40/40 | 0.91-1.00 | 129,741 | 283,136/0 | 28,019 | 0.0200 | 0.0005 | 0.0200 | 6.8 | 12.2 | 4.0 | yes | yes |
| pi | 40/40 | 0.91-1.00 | 281,676 | 412,800/0 | 37,760 | 0.0308 | 0.0008 | 0.0308 | 9.6 | 19.0 | 5.0 | no | no |
| steak-dsh | 40/40 | 0.91-1.00 | 179,032 | 790,272/0 | 36,430 | 0.0284 | 0.0007 | 0.0284 | 12.2 | 20.7 | 5.0 | no | no |
| steak-pi | 40/40 | 0.91-1.00 | 235,886 | 514,688/0 | 32,097 | 0.0269 | 0.0007 | 0.0269 | 11.3 | 21.1 | 5.0 | no | no |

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
| cost $ | 0.53 | 0.41-0.67 |
| total_input | 0.26 | 0.21-0.31 |
| output | 0.60 | 0.44-0.78 |
| wall_time | 0.57 | 0.50-0.64 |

Verdict: **better**.

pi vs dsh, paired on 40 (task, rep) pairs; pi cheaper in 32/40 pairs; correct 40 vs 40

| measure | pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.82 | 0.72-0.95 |
| total_input | 0.43 | 0.37-0.50 |
| output | 0.81 | 0.70-0.94 |
| wall_time | 0.84 | 0.74-0.93 |

Verdict: **better**.

steak-dsh vs dsh, paired on 40 (task, rep) pairs; steak-dsh cheaper in 31/40 pairs; correct 40 vs 40

| measure | steak-dsh/dsh | 95% CI |
|---|---|---|
| cost $ | 0.76 | 0.65-0.87 |
| total_input | 0.60 | 0.52-0.70 |
| output | 0.78 | 0.66-0.91 |
| wall_time | 0.94 | 0.86-1.03 |

Verdict: **better**.

steak-pi vs dsh, paired on 40 (task, rep) pairs; steak-pi cheaper in 34/40 pairs; correct 40 vs 40

| measure | steak-pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.72 | 0.60-0.86 |
| total_input | 0.47 | 0.37-0.58 |
| output | 0.69 | 0.60-0.78 |
| wall_time | 0.97 | 0.89-1.07 |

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

