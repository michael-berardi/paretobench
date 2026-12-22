# Claude Sonnet 5.5: harness run, short set, 2026-12-11

Superseded by the [2026-12-21 run](../2026-12-21-harness-sonnet-short) on newer releases; kept as history.

Answer first: every harness solved every task, so correctness does not separate them; cost and time do.

## What was run

- Model: Claude Sonnet 5.5 (Claude Code subscription login). Reasoning effort medium (high on DeepSeek V4.1 Flash). Short set, 20 tasks, two repetitions each,
  120 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers.
- Harness versions as reported by the tools: claude-code 2.1.345 (Claude Code), gauss 0.4.2, steak-pi 1.0.4 steak-pi 0.50.2. Steak DSH is the 0.22.0
  plugin bundle on DeepSeek Harness. Gauss ran with `--bare` through the new `gauss` harness adapter (released as ParetoBench 0.9.0; the rows carry `pb_version` 0.8.2 because the version bump came after the runs).
- Cost is list price per token applied to the token counts. On a subscription nothing was charged per token, so cost is
  an estimate for comparison, not a bill.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.345 | 40/40 | $0.0192 | 11.1 s | 1.00 | 1.00 | - |
| Gauss 0.4.2 | 40/40 | $0.0094 | 10.8 s | 0.49 (0.45 to 0.53) | 0.94 (0.85 to 1.05) | 40/40 |
| Steak Pi 0.50.2 | 40/40 | $0.0099 | 14.9 s | 0.52 (0.46 to 0.58) | 1.29 (1.17 to 1.43) | 39/40 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Limits

- One machine, one day, two repetitions. Time depends on subscription and route load; read time ratios as indicative.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
- List-price cost on a subscription login is an estimate; the ranking follows how much each arm reads from and writes
  to the prompt cache.
