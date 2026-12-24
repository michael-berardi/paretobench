# Claude Sonnet 5.6: harness run, short set, 2026-12-23

Answer first: every harness solved every task. Against Claude Code, Gauss 2.1.32 cost 0.47 (0.39 to 0.56) times as much and
Steak Pi 0.54.9 0.66 (0.49 to 0.84) times as much.

This run replaces the one of earlier the same day (Gauss 2.1.27, Steak Pi 0.54.7; kept in the `v0.9.5` tag). In it ParetoBench could count a Steak
Pi run too low: when Steak Pi's finish guard made the agent go on, only the part after that was counted. At least one Haiku run was affected.

## What was run

- Model: Claude Sonnet 5.6 (Claude Code subscription login). Reasoning effort medium. Short set, 20 tasks, three repetitions each,
  180 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers. Two parallel lanes per harness.
- Harness versions as reported by the tools: claude-code 2.1.357, gauss 2.1.32, steak-pi 0.54.9 on the Pi 1.0.4 package from npm.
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
| Claude Code 2.1.357 | 60/60 | $0.0256 | 6.5 s | 1.00 | 1.00 | - |
| Gauss 2.1.32 | 60/60 | $0.0120 | 5.3 s | 0.47 (0.39 to 0.56) | 0.76 (0.71 to 0.82) | 58/60 |
| Steak Pi 0.54.9 | 60/60 | $0.0168 | 10.3 s | 0.66 (0.49 to 0.84) | 1.48 (1.35 to 1.62) | 56/60 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples of whole tasks, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Where the difference comes from

Input tokens per run, all kinds: 80,435 for Claude Code, 12,012 for Gauss and 15,589 for Steak Pi. On a
Claude login Gauss works through the Claude Code program, with its own short instructions and five tools in place of
Claude Code's.

## Limits

- One machine, one day, three repetitions. Both Claude models and part of the hard set ran at the same time, on a Mac that did other work too.
  **Read the times as rough.** Token counts and cost do not depend on load.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
