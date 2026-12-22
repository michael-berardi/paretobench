ParetoBench harness bench, task set 3c3185f48a7f97a0, 200 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 200 rows, pb 0.9.2. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model deepseek (per-token prices of the route; DSH cannot send the gateway's session-affinity headers on a declared route, Steak Pi does)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dsh | 40/40 | 0.91-1.00 | 196,047 | 1,433,856/0 | 47,212 | 0.0376 | 0.0009 | 0.0376 | 9.2 | 17.3 | 5.0 | no | no |
| gauss | 40/40 | 0.91-1.00 | 266,008 | 1,126,144/0 | 103,760 | 0.0668 | 0.0017 | 0.0668 | 10.8 | 27.4 | 6.0 | no | no |
| pi | 40/40 | 0.91-1.00 | 263,296 | 350,592/0 | 32,568 | 0.0273 | 0.0007 | 0.0273 | 7.7 | 15.1 | 4.0 | no | yes |
| steak-dsh | 40/40 | 0.91-1.00 | 158,236 | 689,408/0 | 32,807 | 0.0254 | 0.0006 | 0.0254 | 7.8 | 12.4 | 4.5 | yes | no |
| steak-pi | 40/40 | 0.91-1.00 | 223,354 | 456,576/0 | 31,278 | 0.0257 | 0.0006 | 0.0257 | 9.4 | 14.0 | 5.0 | no | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| dsh | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| gauss | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-dsh | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |

gauss vs dsh, paired on 40 (task, rep) pairs; gauss cheaper in 13/40 pairs; correct 40 vs 40

| measure | gauss/dsh | 95% CI |
|---|---|---|
| cost $ | 1.78 | 1.27-2.52 |
| total_input | 0.85 | 0.57-1.22 |
| output | 2.20 | 1.56-3.19 |
| wall_time | 1.48 | 1.15-1.92 |

Verdict: **worse**.

pi vs dsh, paired on 40 (task, rep) pairs; pi cheaper in 33/40 pairs; correct 40 vs 40

| measure | pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.72 | 0.63-0.84 |
| total_input | 0.38 | 0.33-0.43 |
| output | 0.69 | 0.59-0.81 |
| wall_time | 0.84 | 0.75-0.94 |

Verdict: **better**.

steak-dsh vs dsh, paired on 40 (task, rep) pairs; steak-dsh cheaper in 34/40 pairs; correct 40 vs 40

| measure | steak-dsh/dsh | 95% CI |
|---|---|---|
| cost $ | 0.67 | 0.61-0.75 |
| total_input | 0.52 | 0.47-0.58 |
| output | 0.69 | 0.62-0.79 |
| wall_time | 0.82 | 0.76-0.90 |

Verdict: **better**.

steak-pi vs dsh, paired on 40 (task, rep) pairs; steak-pi cheaper in 36/40 pairs; correct 40 vs 40

| measure | steak-pi/dsh | 95% CI |
|---|---|---|
| cost $ | 0.68 | 0.60-0.77 |
| total_input | 0.42 | 0.37-0.47 |
| output | 0.66 | 0.59-0.74 |
| wall_time | 0.99 | 0.91-1.07 |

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

wrote /Users/libertydesignstudio/.cache/agent-scratch/pareto-overhaul/paretobench-release/benchmarks/2026-12-22-harness-deepseek-short/summary.json and /Users/libertydesignstudio/.cache/agent-scratch/pareto-overhaul/paretobench-release/benchmarks/2026-12-22-harness-deepseek-short/summary.md
