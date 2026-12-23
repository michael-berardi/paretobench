# DeepSeek V4.1 Flash: harness run, short set, 2026-12-22 (third run)

Answer first: every harness solved every task. Against stock DeepSeek Harness every other harness cost less: Gauss 0.44 (0.37 to 0.51),
Steak Pi 0.58 (0.49 to 0.67), stock Pi 0.68 (0.53 to 0.88) and Steak DSH 0.70 (0.61 to 0.79) times as much.

This run replaces the one of the same morning (Gauss 2.1.24, Steak Pi 0.54.3), which stays in the `v0.9.3` tag.

## What was run

- Model: DeepSeek V4.1 Flash (OpenRouter route). Reasoning effort high. Short set, 20 tasks, two repetitions each,
  200 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers. Two parallel lanes per harness.
- Harness versions as reported by the tools: dsh 0.2.2-rc.1, gauss 2.1.26, pi 1.0.4, steak-dsh 0.2.2-rc.1 steak-dsh, steak-pi 1.0.4
  steak-pi 0.54.5. Steak DSH is the 0.25.0 plugin bundle (release checkout) on DeepSeek Harness; the rows do not record the
  bundle version. Pi is the 1.0.4 package from npm. The rows carry `pb_version` 0.9.3; 0.9.4 changed no program code.
- Cost is the route's list price per token applied to the token counts.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs stock DSH (95%) | Time vs stock DSH (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| DeepSeek Harness 0.2.2-rc.1 (stock) | 40/40 | $0.00095 | 8.8 s | 1.00 | 1.00 | - |
| Gauss 2.1.26 | 40/40 | $0.00042 | 5.9 s | 0.44 (0.37 to 0.51) | 0.57 (0.49 to 0.64) | 37/40 |
| Pi 1.0.4 (stock) | 40/40 | $0.00065 | 6.8 s | 0.68 (0.53 to 0.88) | 0.82 (0.67 to 1.02) | 36/40 |
| Steak DSH 0.25.0 | 40/40 | $0.00067 | 9.1 s | 0.70 (0.61 to 0.79) | 0.84 (0.76 to 0.92) | 34/40 |
| Steak Pi 0.54.5 | 40/40 | $0.00056 | 7.7 s | 0.58 (0.49 to 0.67) | 0.82 (0.73 to 0.91) | 39/40 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Limits

- One machine, one day, two repetitions. All three models ran at the same time, 560 runs in seven minutes, on a Mac that did little else
  (load average 8 at the start and 15 at the end, on 18 cores). **Read the times as rough** all the same. Token counts and cost do not depend on load.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
