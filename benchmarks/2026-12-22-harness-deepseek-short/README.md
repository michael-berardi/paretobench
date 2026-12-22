# DeepSeek V4.1 Flash: harness run, short set, 2026-12-22 (second run)

Answer first: every harness solved every task. Against stock DeepSeek Harness every other harness cost less: Gauss 0.53 (0.41 to 0.67),
Steak Pi 0.72 (0.60 to 0.86), Steak DSH 0.76 (0.65 to 0.87) and stock Pi 0.82 (0.72 to 0.95) times as much.

This run replaces the one of the same morning (Gauss 2.1.21), which stays in the `v0.9.2` tag.

## What was run

- Model: DeepSeek V4.1 Flash (OpenRouter route). Reasoning effort high. Short set, 20 tasks, two repetitions each,
  200 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers. Two parallel lanes per harness.
- Harness versions as reported by the tools: dsh 0.2.2-rc.1, gauss 2.1.24, pi 1.0.4, steak-dsh 0.2.2-rc.1 steak-dsh, steak-pi 1.0.4
  steak-pi 0.54.3. Steak DSH is the 0.25.0 plugin bundle (release checkout) on DeepSeek Harness; the rows do not record the
  bundle version. Steak Pi 0.54.4 changes only the Claude route, so it was not run again here. The rows carry `pb_version` 0.9.2;
  0.9.3 changed nothing for these arms.
- Cost is the route's list price per token applied to the token counts.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs stock DSH (95%) | Time vs stock DSH (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| DeepSeek Harness 0.2.2-rc.1 (stock) | 40/40 | $0.00094 | 13.4 s | 1.00 | 1.00 | - |
| Gauss 2.1.24 | 40/40 | $0.00050 | 6.8 s | 0.53 (0.41 to 0.67) | 0.57 (0.50 to 0.64) | 37/40 |
| Pi 1.0.4 (stock) | 40/40 | $0.00077 | 9.6 s | 0.82 (0.72 to 0.95) | 0.84 (0.74 to 0.93) | 32/40 |
| Steak DSH 0.25.0 | 40/40 | $0.00071 | 12.3 s | 0.76 (0.65 to 0.87) | 0.94 (0.86 to 1.03) | 31/40 |
| Steak Pi 0.54.3 | 40/40 | $0.00067 | 11.3 s | 0.72 (0.60 to 0.86) | 0.97 (0.89 to 1.07) | 34/40 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Gauss on this route

The same morning Gauss 2.1.21 cost $0.00167 per run here, 1.78 times stock DeepSeek Harness. Gauss 2.1.24 cost $0.00050 in this run. To see
whether that was the version or the day, both ran side by side an hour later on the same 40 pairs: 2.1.21 cost $0.00132 and 2.1.24
$0.00049, 0.37 (0.30 to 0.46) times as much, cheaper in 37 of 40. Those rows are beside the run (`repeat-gauss-2.1.21.jsonl`,
`repeat-gauss-2.1.24.jsonl`).

## Limits

- One machine, one day, two repetitions. The Mac was busy with other work. **Read the
  times as rough.** They hit a harness that starts more programs harder. Token counts and cost do not depend on load.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
