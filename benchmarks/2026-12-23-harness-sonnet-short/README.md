# Claude Sonnet 5.6: harness run, short set, 2026-12-23

Answer first: every harness solved every task. Against Claude Code, Gauss 2.1.27 cost 0.48 (0.40 to 0.57) times as much and
Steak Pi 0.54.7 0.58 (0.47 to 0.73) times as much.

This run replaces the one on Claude Sonnet 5.5, which stays in the `v0.9.4` tag. There Gauss 2.1.26 cost 0.39 times as much as Claude Code. The
difference is not Gauss: side by side on Sonnet 5.6, 60 runs each, 2.1.26 cost $0.0122 per run and 2.1.27 $0.0109.

## What was run

- Model: Claude Sonnet 5.6 (Claude Code subscription login). Reasoning effort medium. Short set, 20 tasks, three repetitions each,
  180 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers. Two parallel lanes per harness.
- Harness versions as reported by the tools: claude-code 2.1.357 (Claude Code), gauss 2.1.27, steak-pi 1.0.4 steak-pi 0.54.7.
  The rows carry `pb_version` 0.9.4; 0.9.5 changed no program code. Steak Pi ran on the Pi 1.0.4 package from npm.
- **Kept out of Claude Code, and of Gauss on a Claude login: the operator's own configuration.** `CLAUDE.md` files, settings,
  hooks and plugins do not belong to a stock harness. Claude Code runs with `--setting-sources ""` and
  `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`; Gauss starts the same program with the same two settings.
- One Claude Code login served every run, with the Claude account fixed for every tool. For Gauss that meant naming the
  login folder with `--config-dir` and turning its account router off (`GAUSS_CLAUDE_ACCOUNT_ROUTER=off`).
- Cost is list price per token applied to the token counts. On a subscription nothing was charged per token, so cost is
  an estimate for comparison, not a bill.
- **Cache writes are charged at the one-hour price.** On a Claude login all three harnesses write the one-hour cache, which list prices
  charge at twice the input price. ParetoBench 0.9.2 charged Sonnet at the five-minute price, so its costs there were too low.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.357 | 60/60 | $0.0257 | 6.4 s | 1.00 | 1.00 | - |
| Gauss 2.1.27 | 60/60 | $0.0124 | 4.9 s | 0.48 (0.40 to 0.57) | 0.71 (0.67 to 0.75) | 58/60 |
| Steak Pi 0.54.7 | 60/60 | $0.0148 | 8.8 s | 0.58 (0.47 to 0.73) | 1.27 (1.19 to 1.35) | 58/60 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Where the difference comes from

Input tokens per run, all kinds: 81,284 for Claude Code, 11,746 for Gauss and 14,642 for Steak Pi. On a
Claude login Gauss works through the Claude Code program, with its own short instructions and five tools in place of
Claude Code's.

## Limits

- One machine, one day, three repetitions. All three models ran at the same time, 560 runs in six and a half minutes, on a Mac that did little else
  (load average 7.5 at the start and 8.3 at the end, on 18 cores). **Read the times as rough** all the same. Token counts and cost do not depend on load.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
- Gauss reports one turn per run on a Claude login, so its turns column is not comparable with the other harnesses.
