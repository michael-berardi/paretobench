# DeepSeek V4.1 Flash: harness run, short set, 2026-12-23

Answer first: every harness solved every task. Against stock DeepSeek Harness every other harness cost less: Gauss 0.42 (0.34 to 0.53),
Steak Pi 0.55 (0.44 to 0.70), stock Pi 0.61 (0.52 to 0.72) and Steak DSH 0.69 (0.65 to 0.74) times as much.

This run replaces the one of 2026-12-22 (Gauss 2.1.26, Steak Pi 0.54.5), which stays in the `v0.9.4` tag.

## What was run

- Model: DeepSeek V4.1 Flash (OpenRouter route). Reasoning effort high. Short set, 20 tasks, two repetitions each,
  200 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers. Two parallel lanes per harness.
- Harness versions as reported by the tools: dsh 0.3.0-rc.4, gauss 2.1.27, pi 1.11.0, steak-dsh 0.2.2-rc.1 steak-dsh, steak-pi 1.0.4
  steak-pi 0.54.7. Stock Pi and stock DeepSeek Harness are the newest releases on npm. Steak Pi ran on Pi 1.0.4 and Steak DSH 0.25.0 on
  DeepSeek Harness 0.2.2-rc.1, the versions they are made for. The rows do not record the version of the Steak DSH bundle.
  The rows carry `pb_version` 0.9.4; 0.9.5 changed no program code.
- Cost is the route's list price per token applied to the token counts.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs stock DSH (95%) | Time vs stock DSH (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| DeepSeek Harness 0.3.0-rc.4 (stock) | 40/40 | $0.00099 | 10.8 s | 1.00 | 1.00 | - |
| Gauss 2.1.27 | 40/40 | $0.00042 | 6.2 s | 0.42 (0.34 to 0.53) | 0.61 (0.54 to 0.68) | 40/40 |
| Pi 1.11.0 (stock) | 40/40 | $0.00061 | 8.2 s | 0.61 (0.52 to 0.72) | 0.72 (0.65 to 0.81) | 29/40 |
| Steak DSH 0.25.0 | 40/40 | $0.00069 | 9.9 s | 0.69 (0.65 to 0.74) | 0.87 (0.83 to 0.93) | 37/40 |
| Steak Pi 0.54.7 | 40/40 | $0.00054 | 7.2 s | 0.55 (0.44 to 0.70) | 0.75 (0.62 to 0.93) | 37/40 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples of whole tasks, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Limits

- **Read Steak Pi's cost here as a lower limit.** ParetoBench 0.9.5 counted only the last part of a Steak Pi run in which the finish guard made the
  agent go on. The other harnesses are not affected. This run is not made again, because this route is paid per token.
- One machine, one day, two repetitions. All three models ran at the same time, 560 runs in six and a half minutes, on a Mac that did little else
  (load average 7.5 at the start and 8.3 at the end, on 18 cores). **Read the times as rough** all the same. Token counts and cost do not depend on load.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
