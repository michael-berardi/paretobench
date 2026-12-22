# Claude Sonnet 5.5: harness run, short set, 2026-12-22

Answer first: every harness solved every task. Against Claude Code, Gauss 2.1.21 cost 0.51 (0.45 to 0.57) times as much with no clear
time difference, 1.03 (0.96 to 1.12). Steak Pi cost 0.70 (0.57 to 0.84) times as much and took 1.62 (1.48 to 1.77) times as long.

This run replaces the one of 2026-12-21, which has been removed: there, Claude Code and Gauss had also loaded the operator's own
`CLAUDE.md`, and Gauss also the hooks and plugins. That made Gauss look more expensive than Claude Code.

## What was run

- Model: Claude Sonnet 5.5 (Claude Code subscription login). Reasoning effort medium. Short set, 20 tasks, two repetitions each,
  120 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers. Two parallel lanes per harness.
- Harness versions as reported by the tools: claude-code 2.1.354 (Claude Code), gauss 2.1.21, steak-pi 1.0.4 steak-pi 0.54.3.
  ParetoBench 0.9.2.
- **Kept out of Claude Code, and of Gauss on a Claude login: the operator's own configuration.** `CLAUDE.md` files, settings,
  hooks and plugins do not belong to a stock harness. Claude Code runs with `--setting-sources ""` and
  `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`; Gauss starts the same program with the same two settings.
- One Claude Code login served every run, with the Claude account fixed for every tool. For Gauss that meant naming the
  login folder with `--config-dir` and turning its account router off (`GAUSS_CLAUDE_ACCOUNT_ROUTER=off`).
- Cost is list price per token applied to the token counts. On a subscription nothing was charged per token, so cost is
  an estimate for comparison, not a bill.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.354 | 40/40 | $0.0199 | 8.1 s | 1.00 | 1.00 | - |
| Gauss 2.1.21 | 40/40 | $0.0101 | 7.9 s | 0.51 (0.45 to 0.57) | 1.03 (0.96 to 1.12) | 40/40 |
| Steak Pi 0.54.3 | 40/40 | $0.0140 | 12.6 s | 0.70 (0.57 to 0.84) | 1.62 (1.48 to 1.77) | 33/40 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Where the difference comes from

Input tokens per run, all kinds: 77,851 for Claude Code, 11,304 for Gauss and 14,942 for Steak Pi. On a
Claude login Gauss works through the Claude Code program, with its own short instructions and five tools in place of
Claude Code's.

## Limits

- One machine, one night, two repetitions. The Mac was busy with other work (load average between 45 and 75 on 18 cores), so
  read time ratios as indicative. Token counts and cost do not depend on that.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
- Gauss reports one turn per run on a Claude login, so its turns column is not comparable with the other harnesses.
