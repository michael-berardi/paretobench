ParetoBench harness bench, task set 3c3185f48a7f97a0, 120 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 120 rows, pb 0.9.2. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model haiku (Claude subscription model. Stock pi has no route to it; the steak-pi arm reaches it through Steak Pi's own provider.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 40/40 | 0.91-1.00 | 322 | 3,945,188/175,583 | 66,463 | 0.1078 | 0.0027 | 0.1078 | 8.6 | 16.0 | 5.0 | no | no |
| gauss | 40/40 | 0.91-1.00 | 344 | 800,098/178,251 | 62,455 | 0.0749 | 0.0019 | 0.0749 | 8.3 | 18.4 | 1.0 | no | yes |
| steak-pi | 40/40 | 0.91-1.00 | 320 | 724,297/145,350 | 41,749 | 0.0572 | 0.0014 | 0.0572 | 11.6 | 23.9 | 3.5 | yes | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| claude-code | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| gauss | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |

gauss vs claude-code, paired on 40 (task, rep) pairs; gauss cheaper in 34/40 pairs; correct 40 vs 40

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.69 | 0.60-0.78 |
| total_input | 0.24 | 0.20-0.28 |
| output | 0.94 | 0.84-1.06 |
| wall_time | 1.04 | 0.96-1.14 |

Verdict: **better**.

steak-pi vs claude-code, paired on 40 (task, rep) pairs; steak-pi cheaper in 38/40 pairs; correct 40 vs 40

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.53 | 0.45-0.61 |
| total_input | 0.21 | 0.18-0.25 |
| output | 0.63 | 0.55-0.72 |
| wall_time | 1.56 | 1.29-1.96 |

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

wrote /Users/libertydesignstudio/.cache/agent-scratch/pareto-overhaul/paretobench-release/benchmarks/2026-12-22-harness-haiku-short/summary.json and /Users/libertydesignstudio/.cache/agent-scratch/pareto-overhaul/paretobench-release/benchmarks/2026-12-22-harness-haiku-short/summary.md
