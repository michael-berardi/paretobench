ParetoBench harness bench, task set 3c3185f48a7f97a0, 120 rows

ParetoBench **harness** bench. Task set `3c3185f48a7f97a0`, 120 rows, pb 0.9.2. Bootstrap: 5000 resamples of (task, rep) pairs, seed 1.

model sonnet (Claude subscription model (Claude Code login). Rates are the public list price per token, for comparison only; runs draw on the plan. Stock pi and stock dsh have no route to it.)

| harness | correct | Wilson 95% | uncached input | cached input (read/write) | output | cost $ | cost $/correct | list price $ | median s | p90 s | median turns | cost frontier | time frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-code | 40/40 | 0.91-1.00 | 268 | 3,024,610/89,172 | 27,161 | 0.7975 | 0.0199 | 0.7975 | 8.1 | 10.9 | 3.0 | no | no |
| gauss | 40/40 | 0.91-1.00 | 266 | 394,867/57,029 | 22,233 | 0.4049 | 0.0101 | 0.4049 | 7.9 | 11.8 | 1.0 | yes | yes |
| steak-pi | 40/40 | 0.91-1.00 | 240 | 474,315/123,111 | 20,564 | 0.5613 | 0.0140 | 0.5613 | 12.6 | 18.7 | 3.0 | no | no |

| harness | pass@k | pass^k | timeouts | correct per repeat |
|---|---|---|---|---|
| claude-code | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| gauss | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |
| steak-pi | 1.00 (k=2) | 1.00 | 0 | r0=1.00 r1=1.00 |

gauss vs claude-code, paired on 40 (task, rep) pairs; gauss cheaper in 40/40 pairs; correct 40 vs 40

| measure | gauss/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.51 | 0.45-0.57 |
| total_input | 0.15 | 0.13-0.16 |
| output | 0.82 | 0.74-0.91 |
| wall_time | 1.03 | 0.96-1.12 |

Verdict: **better**.

steak-pi vs claude-code, paired on 40 (task, rep) pairs; steak-pi cheaper in 33/40 pairs; correct 40 vs 40

| measure | steak-pi/claude-code | 95% CI |
|---|---|---|
| cost $ | 0.70 | 0.57-0.84 |
| total_input | 0.19 | 0.18-0.21 |
| output | 0.76 | 0.67-0.86 |
| wall_time | 1.62 | 1.48-1.77 |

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

wrote /Users/libertydesignstudio/.cache/agent-scratch/pareto-overhaul/paretobench-release/benchmarks/2026-12-22-harness-sonnet-short/summary.json and /Users/libertydesignstudio/.cache/agent-scratch/pareto-overhaul/paretobench-release/benchmarks/2026-12-22-harness-sonnet-short/summary.md
