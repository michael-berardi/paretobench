# DeepSeek V4.1 Flash: harness run, short set, 2026-12-11

Superseded by the [2026-12-21 run](../2026-12-21-harness-deepseek-short) on newer releases; kept as history.

Answer first: every harness solved every task, so correctness does not separate them; cost and time do.

## What was run

- Model: DeepSeek V4.1 Flash (OpenRouter route). Reasoning effort medium (high on DeepSeek V4.1 Flash). Short set, 20 tasks, two repetitions each,
  200 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers.
- Harness versions as reported by the tools: dsh 0.2.2-rc.1, gauss 0.4.2, pi 1.0.4, steak-dsh 0.2.2-rc.1 steak-dsh, steak-pi 1.0.4 steak-pi 0.50.2. Steak DSH is the 0.22.0
  plugin bundle on DeepSeek Harness. Gauss ran with `--bare` through the new `gauss` harness adapter (released as ParetoBench 0.9.0; the rows carry `pb_version` 0.8.2 because the version bump came after the runs).
- Cost is list price per token applied to the token counts. On a subscription nothing was charged per token, so cost is
  an estimate for comparison, not a bill.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs stock DSH (95%) | Time vs stock DSH (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| DeepSeek Harness 0.2.2-rc.1 (stock) | 40/40 | $0.00104 | 33.6 s | 1.00 | 1.00 | - |
| Gauss 0.4.2 | 40/40 | $0.00078 | 23.4 s | 0.75 (0.57 to 0.95) | 0.69 (0.58 to 0.82) | 30/40 |
| Pi 1.0.4 (stock) | 40/40 | $0.00073 | 25.8 s | 0.71 (0.57 to 0.84) | 0.78 (0.66 to 0.90) | 30/40 |
| Steak DSH 0.22.0 | 40/40 | $0.00056 | 31.6 s | 0.54 (0.45 to 0.67) | 0.83 (0.70 to 0.99) | 32/40 |
| Steak Pi 0.50.2 | 40/40 | $0.00058 | 27.5 s | 0.56 (0.45 to 0.72) | 0.71 (0.60 to 0.83) | 34/40 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Limits

- One machine, one day, two repetitions. Time depends on subscription and route load; read time ratios as indicative.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
- List-price cost on a subscription login is an estimate; the ranking follows how much each arm reads from and writes
  to the prompt cache.
