# DeepSeek V4.1 Flash: harness run, short set, 2026-12-21

Answer first: every harness solved every task. Against stock DeepSeek Harness, Steak Pi (0.78x) and stock Pi (0.83x) cost less.
Steak DSH (0.88, 0.70 to 1.06) and Gauss (1.04, 0.82 to 1.31) show no clear cost difference. No time ratio
excludes 1.00.

## What was run

- Model: DeepSeek V4.1 Flash (OpenRouter route). Reasoning effort high. Short set, 20 tasks, two repetitions each,
  200 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers. Two parallel lanes per harness, three for part of the run.
- Harness versions as reported by the tools: dsh 0.2.2-rc.1, gauss 2.1.19, pi 1.0.4, steak-dsh 0.2.2-rc.1 steak-dsh, steak-pi 1.0.4
  steak-pi 0.54.3. Steak DSH is the 0.25.0 plugin bundle (release checkout) on DeepSeek Harness; the rows do not record the
  bundle version. Gauss is the published native release.
- Gauss ran with `--json --no-session` through the updated `gauss` adapter. The rows carry `pb_version` 0.9.0 because the
  adapter fix was applied to a 0.9.0 checkout before ParetoBench 0.9.1 was released.
- Cost is the route's list price per token applied to the token counts.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs stock DSH (95%) | Time vs stock DSH (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| DeepSeek Harness 0.2.2-rc.1 (stock) | 40/40 | $0.00089 | 9.0 s | 1.00 | 1.00 | - |
| Gauss 2.1.19 | 40/40 | $0.00092 | 8.4 s | 1.04 (0.82 to 1.31) | 1.01 (0.83 to 1.22) | 25/40 |
| Pi 1.0.4 (stock) | 40/40 | $0.00073 | 7.7 s | 0.83 (0.73 to 0.94) | 0.89 (0.77 to 1.02) | 31/40 |
| Steak DSH 0.25.0 | 40/40 | $0.00078 | 8.6 s | 0.88 (0.70 to 1.06) | 0.98 (0.85 to 1.11) | 30/40 |
| Steak Pi 0.54.3 | 40/40 | $0.00070 | 8.5 s | 0.78 (0.65 to 0.95) | 0.99 (0.85 to 1.14) | 29/40 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Steak DSH against stock DeepSeek Harness

Cost is 0.88 (0.70 to 1.06): no clear difference. Steak DSH does send fewer input tokens, 0.66 (0.56 to 0.79)
times stock, but most input is cached and cheap on this route, and output tokens show no clear difference (0.94, 0.73 to 1.16).

## Limits

- One machine, one day, two repetitions. Time depends on route load; read time ratios as indicative.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
- The Steak DSH rows were run after the first rows of the other harnesses. A first partial set had used an older Steak DSH
  checkout and was discarded unread. Read the Steak DSH time ratio with extra care.
- The end of this run overlapped the start of the Haiku run on the same machine by about two and a half minutes.
