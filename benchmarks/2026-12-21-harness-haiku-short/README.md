# Claude Haiku 5.5: harness run, short set, 2026-12-21

Answer first: every harness solved every task. Gauss 2.1.19 cost 1.56x as much as Claude Code and took 1.50x the
time. Steak Pi cost 0.62x as much as Claude Code and took 1.29x the time.

## What was run

- Model: Claude Haiku 5.5 (Claude Code subscription login). Reasoning effort medium. Short set, 20 tasks, two repetitions each,
  120 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers. Two parallel lanes per harness.
- Harness versions as reported by the tools: claude-code 2.1.354 (Claude Code), gauss 2.1.19, steak-pi 1.0.4 steak-pi 0.54.3. Gauss is
  the published native release.
- Gauss ran with `--json --no-session` through the updated `gauss` adapter. The rows carry `pb_version` 0.9.0 because the
  adapter fix was applied to a 0.9.0 checkout before ParetoBench 0.9.1 was released.
- One Claude Code login served every run, with the Claude account fixed for every tool. For Gauss that meant naming the
  login folder with `--config-dir` and turning its account router off (`GAUSS_CLAUDE_ACCOUNT_ROUTER=off`).
- Cost is list price per token applied to the token counts. On a subscription nothing was charged per token, so cost is
  an estimate for comparison, not a bill.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.354 | 40/40 | $0.0027 | 8.2 s | 1.00 | 1.00 | - |
| Gauss 2.1.19 | 40/40 | $0.0042 | 13.8 s | 1.56 (1.41 to 1.76) | 1.50 (1.37 to 1.65) | 4/40 |
| Steak Pi 0.54.3 | 40/40 | $0.0017 | 10.6 s | 0.62 (0.51 to 0.75) | 1.29 (1.20 to 1.40) | 39/40 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Why Gauss cost more

On a Claude login Gauss now works through the Claude Code program, with its own tools offered over a loopback bridge. Its
runs wrote 13,034 tokens each to the prompt cache on average (3,313 to 22,335), against 4,542 for Claude Code
and 4,324 for Steak Pi. Cache writes are the most expensive input tokens, and they account for the higher cost.
The 0.46x figure measured on Gauss 0.4.2 no longer describes the current release.

## Limits

- One machine, one day, two repetitions. Time depends on subscription load; read time ratios as indicative.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
- Gauss reports one turn per run on a Claude login, so its turns column is not comparable with the other harnesses.
- The start of this run overlapped the end of the DeepSeek run on the same machine by about two and a half minutes.
