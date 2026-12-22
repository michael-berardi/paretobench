# DeepSeek V4.1 Flash: harness run, short set, 2026-12-22

Answer first: every harness solved every task. Against stock DeepSeek Harness, Steak DSH (0.67x), Steak Pi (0.68x) and stock
Pi (0.72x) cost less. Gauss cost more (1.78 (1.27 to 2.52)).

## What was run

- Model: DeepSeek V4.1 Flash (OpenRouter route). Reasoning effort high. Short set, 20 tasks, two repetitions each,
  200 runs, paired on (task, repetition), fresh fixture per run, hidden deterministic checkers. Two parallel lanes per harness.
- Harness versions as reported by the tools: dsh 0.2.2-rc.1, gauss 2.1.21, pi 1.0.4, steak-dsh 0.2.2-rc.1 steak-dsh, steak-pi 1.0.4
  steak-pi 0.54.3. Steak DSH is the 0.25.0 plugin bundle (release checkout) on DeepSeek Harness; the rows do not record the
  bundle version. The rows carry `pb_version` 0.9.1; 0.9.2 changed nothing for these arms.
- Cost is the route's list price per token applied to the token counts.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs stock DSH (95%) | Time vs stock DSH (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| DeepSeek Harness 0.2.2-rc.1 (stock) | 40/40 | $0.00094 | 9.2 s | 1.00 | 1.00 | - |
| Gauss 2.1.21 | 40/40 | $0.00167 | 10.8 s | 1.78 (1.27 to 2.52) | 1.48 (1.15 to 1.92) | 13/40 |
| Pi 1.0.4 (stock) | 40/40 | $0.00068 | 7.7 s | 0.72 (0.63 to 0.84) | 0.84 (0.75 to 0.94) | 33/40 |
| Steak DSH 0.25.0 | 40/40 | $0.00063 | 7.8 s | 0.67 (0.61 to 0.75) | 0.82 (0.76 to 0.90) | 34/40 |
| Steak Pi 0.54.3 | 40/40 | $0.00064 | 9.4 s | 0.68 (0.60 to 0.77) | 0.99 (0.91 to 1.07) | 36/40 |

Ratios are paired on (task, repetition) against the baseline row with 95% bootstrap intervals (5000 resamples, seed 1).
Below 1.00 is cheaper or faster. Full tables, token counts and frontiers: `summary.md` and `summary.json`. Raw rows:
`rows.jsonl`.

## Gauss on this route

Gauss moved a lot between runs on this route. On 2026-12-21 Gauss 2.1.19 cost $0.00092 per run and showed no clear difference from stock
DeepSeek Harness. In this run Gauss 2.1.21 cost $0.00167. Run side by side half an hour later, both versions cost about the same,
$0.00132 and $0.00129, so the difference does not come from the newer Gauss. The run is published as it came out, with both repeats beside it
(`repeat-gauss-2.1.19.jsonl`, `repeat-gauss-2.1.21.jsonl`).

## Limits

- One machine, one night, two repetitions. The Mac was busy with other work (load average between 45 and 75 on 18 cores), so
  read time ratios as indicative. Token counts and cost do not depend on that.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
