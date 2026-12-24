ParetoBench harness bench, task set 3c3185f48a7f97a0, 200 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 200 rows, pb 0.10.0. Bootstrap: 5000 resamples of tasks with all their repeats, seed 1.

model deepseek (per-token prices of the route; DSH cannot send the gateway's session-affinity headers on a declared route, Steak Pi does)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dsh | 40/40 | 0.91-1.00 | 210,310 | 1,675,776/0 | 47,958 | 0.0397 | 0.0010 | 0.0397 | 10.8 | 19.6 | 6.0 | no | no |
| gauss | 40/40 | 0.91-1.00 | 121,879 | 275,456/0 | 22,362 | 0.0168 | 0.0004 | 0.0168 | 6.2 | 12.7 | 3.5 | yes | yes |
| pi | 40/40 | 0.91-1.00 | 104,794 | 513,920/0 | 36,377 | 0.0244 | 0.0006 | 0.0244 | 8.2 | 13.0 | 5.0 | no | no |
| steak-dsh | 40/40 | 0.91-1.00 | 177,692 | 707,584/0 | 35,516 | 0.0275 | 0.0007 | 0.0275 | 9.9 | 16.2 | 5.0 | no | no |
| steak-pi | 40/40 | 0.91-1.00 | 60,671 | 642,816/0 | 32,768 | 0.0217 | 0.0005 | 0.0217 | 7.2 | 12.7 | 4.5 | no | no |

| harness | pass@k | pass^k | timeouts | harness errors | correct per repeat |
|---|---|---|---|---|---|
| dsh | 1.00 (k=2) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 |
| gauss | 1.00 (k=2) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 |
| pi | 1.00 (k=2) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 |
| steak-dsh | 1.00 (k=2) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 |
| steak-pi | 1.00 (k=2) | 1.00 | 0 | 0 | r0=1.00 r1=1.00 |

gauss vs dsh, paired on 40 (task, rep) pairs; gauss cheaper in 40/40 pairs; correct 40 vs 40

| measure | gauss/dsh | 95% CI |
|---|---|---|
| cost $ | 0.42 | 0.34-0.53 |
| total_input | 0.21 | 0.17-0.27 |
| output | 0.47 | 0.36-0.59 |
| wall_time | 0.61 | 0.54-0.68 |

Verdict: **better**.

pi vs dsh, paired on 40 (task, rep) pairs; pi cheaper in 29/40 pairs; correct 40 vs 40

| measure | pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.61 | 0.52-0.72 |
| total_input | 0.33 | 0.29-0.38 |
| output | 0.76 | 0.62-0.91 |
| wall_time | 0.72 | 0.65-0.81 |

Verdict: **better**.

steak-dsh vs dsh, paired on 40 (task, rep) pairs; steak-dsh cheaper in 37/40 pairs; correct 40 vs 40

| measure | steak-dsh/dsh | 95% CI |
|---|---|---|
| cost $ | 0.69 | 0.65-0.74 |
| total_input | 0.47 | 0.44-0.50 |
| output | 0.74 | 0.68-0.82 |
| wall_time | 0.87 | 0.83-0.93 |

Verdict: **better**.

steak-pi vs dsh, paired on 40 (task, rep) pairs; steak-pi cheaper in 37/40 pairs; correct 40 vs 40

| measure | steak-pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.55 | 0.44-0.70 |
| total_input | 0.37 | 0.31-0.47 |
| output | 0.68 | 0.54-0.87 |
| wall_time | 0.75 | 0.62-0.93 |

Verdict: **better**.

Tasks on which the entries differ in correctness: 0 of 20. This run compares cost and time; it says nothing about ability.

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

