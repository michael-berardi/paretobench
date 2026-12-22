# Claude Sonnet 5.5: harness run, short set, 2026-12-22 (second run)

Answer first: every harness solved every task. Against Claude Code, Gauss 2.1.24 cost 0.41 (0.38 to 0.44) times as much and
Steak Pi 0.54.4 0.68 (0.61 to 0.76) times as much.

This run replaces the one of the same morning (Gauss 2.1.21, Steak Pi 0.54.3), which stays in the `v0.9.2` tag.

## What was run

- Model: Claude Sonnet 5.5 (Claude Code subscription login). Reasoning effort medium. Short set, 20 tasks, three repetitions each,
  180 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers. Two parallel lanes per harness.
- Harness versions as reported by the tools: claude-code 2.1.354 (Claude Code), gauss 2.1.24, steak-pi 1.0.4 steak-pi 0.54.4.
  ParetoBench 0.9.3.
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
| Claude Code 2.1.354 | 60/60 | $0.0213 | 18.1 s | 1.00 | 1.00 | - |
| Gauss 2.1.24 | 60/60 | $0.0088 | 15.4 s | 0.41 (0.38 to 0.44) | 0.82 (0.68 to 0.96) | 60/60 |
| Steak Pi 0.54.4 | 60/60 | $0.0146 | 64.2 s | 0.68 (0.61 to 0.76) | 3.77 (3.07 to 4.62) | 53/60 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Where the difference comes from

Input tokens per run, all kinds: 81,215 for Claude Code, 10,601 for Gauss and 15,040 for Steak Pi. On a
Claude login Gauss works through the Claude Code program, with its own short instructions and five tools in place of
Claude Code's.

## Limits

- One machine, one day, three repetitions. The Mac was busy with other work and at times short of memory (load average mostly 33 to 93 on 18 cores). **Read the
  times as rough.** They hit a harness that starts more programs harder. Token counts and cost do not depend on load.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
- For comparison, the run of the same morning, with less other work on the Mac, had median times of 8.1 s for Claude Code, 7.9 s for Gauss 2.1.21 and 12.6 s for Steak Pi 0.54.3.
- Gauss reports one turn per run on a Claude login, so its turns column is not comparable with the other harnesses.
