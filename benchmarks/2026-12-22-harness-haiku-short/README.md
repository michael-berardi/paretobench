# Claude Haiku 5.5: harness run, short set, 2026-12-22 (third run)

Answer first: every harness solved every task. Against Claude Code, Gauss 2.1.26 cost 0.39 (0.34 to 0.44) times as much and
Steak Pi 0.54.5 0.48 (0.42 to 0.55) times as much.

This run replaces the one of the same morning (Gauss 2.1.24, Steak Pi 0.54.4), which stays in the `v0.9.3` tag.

## What was run

- Model: Claude Haiku 5.5 (Claude Code subscription login). Reasoning effort medium. Short set, 20 tasks, three repetitions each,
  180 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers. Two parallel lanes per harness.
- Harness versions as reported by the tools: claude-code 2.1.356 (Claude Code), gauss 2.1.26, steak-pi 1.0.4 steak-pi 0.54.5.
  The rows carry `pb_version` 0.9.3; 0.9.4 changed no program code. Steak Pi ran on the Pi 1.0.4 package from npm.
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
| Claude Code 2.1.356 | 60/60 | $0.0027 | 7.6 s | 1.00 | 1.00 | - |
| Gauss 2.1.26 | 60/60 | $0.0010 | 5.4 s | 0.39 (0.34 to 0.44) | 0.67 (0.61 to 0.73) | 59/60 |
| Steak Pi 0.54.5 | 60/60 | $0.0013 | 11.2 s | 0.48 (0.42 to 0.55) | 1.39 (1.27 to 1.51) | 60/60 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Where the difference comes from

Input tokens per run, all kinds: 103,937 for Claude Code, 16,604 for Gauss and 22,503 for Steak Pi. On a
Claude login Gauss works through the Claude Code program, with its own short instructions and five tools in place of
Claude Code's.

## Limits

- One machine, one day, three repetitions. All three models ran at the same time, 560 runs in seven minutes, on a Mac that did little else
  (load average 8 at the start and 15 at the end, on 18 cores). **Read the times as rough** all the same. Token counts and cost do not depend on load.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
- Gauss reports one turn per run on a Claude login, so its turns column is not comparable with the other harnesses.
