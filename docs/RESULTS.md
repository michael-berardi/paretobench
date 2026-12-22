# Published results

[Setup and usage](../README.md) · [Methodology](METHODOLOGY.md)

## Results, 2026-12-22: Gauss, Steak Pi, Steak DSH and Claude Code on three models

Three harness runs on the short set (20 tasks; three repeats on the Claude models, two on DeepSeek), paired on task and repeat, on
Claude Code 2.1.354, Gauss 2.1.24, Steak Pi 0.54.4 (0.54.3 on DeepSeek) on Pi 1.0.4, Steak DSH 0.25.0 and DeepSeek Harness
0.2.2-rc.1. Every harness solved every run, so these runs compare cost and time, not ability. Ratios below 1.00 are cheaper or faster.

**Corrections.** ParetoBench 0.9.2 charged cache writes on Sonnet 5.5 at the five-minute price ($2.50 per million tokens). Every harness on a
Claude login writes the one-hour cache, which costs $4, so all Sonnet costs in that release were too low. These runs use the right price, and
`paretobench report` now refuses the wrong one (`cache-rate-too-low`). The runs of 2026-12-21 and earlier with a Claude Code arm stay
removed: they had loaded the operator's own `CLAUDE.md`, hooks and plugins, which is not stock.

### Claude Sonnet 5.5

Rows and write-up: [rows](../benchmarks/2026-12-22-harness-sonnet-short).

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.354 | 60/60 | $0.0213 | 18.1 s | 1.00 | 1.00 | - |
| Gauss 2.1.24 | 60/60 | $0.0088 | 15.4 s | 0.41 (0.38 to 0.44) | 0.82 (0.68 to 0.96) | 60/60 |
| Steak Pi 0.54.4 | 60/60 | $0.0146 | 64.2 s | 0.68 (0.61 to 0.76) | 3.77 (3.07 to 4.62) | 53/60 |

### Claude Haiku 5.5

Rows and write-up: [rows](../benchmarks/2026-12-22-harness-haiku-short).

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.354 | 60/60 | $0.0027 | 12.4 s | 1.00 | 1.00 | - |
| Gauss 2.1.24 | 60/60 | $0.0011 | 8.3 s | 0.42 (0.34 to 0.52) | 0.78 (0.73 to 0.85) | 58/60 |
| Steak Pi 0.54.4 | 60/60 | $0.0013 | 38.3 s | 0.50 (0.43 to 0.59) | 3.30 (2.96 to 3.68) | 58/60 |

### DeepSeek V4.1 Flash

Rows and write-up: [rows](../benchmarks/2026-12-22-harness-deepseek-short).

| Harness | Correct | Cost per run | Median time | Cost vs stock DSH (95%) | Time vs stock DSH (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| DeepSeek Harness 0.2.2-rc.1 (stock) | 40/40 | $0.00094 | 13.4 s | 1.00 | 1.00 | - |
| Gauss 2.1.24 | 40/40 | $0.00050 | 6.8 s | 0.53 (0.41 to 0.67) | 0.57 (0.50 to 0.64) | 37/40 |
| Pi 1.0.4 (stock) | 40/40 | $0.00077 | 9.6 s | 0.82 (0.72 to 0.95) | 0.84 (0.74 to 0.93) | 32/40 |
| Steak DSH 0.25.0 | 40/40 | $0.00071 | 12.3 s | 0.76 (0.65 to 0.87) | 0.94 (0.86 to 1.03) | 31/40 |
| Steak Pi 0.54.3 | 40/40 | $0.00067 | 11.3 s | 0.72 (0.60 to 0.86) | 0.97 (0.89 to 1.07) | 34/40 |

The same morning Gauss 2.1.21 cost $0.00167 per run here, 1.78 times stock DeepSeek Harness. Gauss 2.1.24 cost $0.00050 in this run. To see
whether that was the version or the day, both ran side by side an hour later on the same 40 pairs: 2.1.21 cost $0.00132 and 2.1.24
$0.00049, 0.37 (0.30 to 0.46) times as much, cheaper in 37 of 40. Those rows are beside the run (`repeat-gauss-2.1.21.jsonl`,
`repeat-gauss-2.1.24.jsonl`).

### Limits of these runs

- One machine, one day, two or three repetitions. The Mac was busy with other work and at times short of memory (load average mostly 33 to 93 on 18 cores) during the Claude runs. **Read the
  times as rough.** They hit a harness that starts more programs harder. Token counts and cost do not depend on load.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
- One Claude Code login served all Claude runs, with the account fixed for every tool; for Gauss that meant `--config-dir`
  and `GAUSS_CLAUDE_ACCOUNT_ROUTER=off`. DeepSeek ran through OpenRouter.

## Archive: DeepSeek V4.1 Flash, 2026-12-21 and 2026-12-11 (superseded)

Older releases on the same set: [2026-12-21](../benchmarks/2026-12-21-harness-deepseek-short) with Gauss 2.1.19,
[2026-12-11](../benchmarks/2026-12-11-harness-deepseek-short) with Gauss 0.4.2, Steak Pi 0.50.2 and Steak DSH 0.22.0.

## Archive: results, 2026-11-12: six harnesses on one model

Superseded, measured on the releases it names.

Stock Pi, Codex CLI, stock DeepSeek Harness, Steak DSH 0.3.3, Steak Pi 0.28.5 and Steak Pi run lean
(`steak-pi run --lean`), all on DeepSeek V4.1 Flash, three repeats, paired on task and repeat. Rows and summaries:
[short set](../benchmarks/2026-11-12-harness-deepseek-short), [long set](../benchmarks/2026-11-12-harness-deepseek-long-v1).

| Harness | Short set: correct | Short set: cost vs stock Pi (95%) | Long set: correct | Long set: cost vs stock Pi (95%) |
|---|---|---|---|---|
| Stock Pi | 60/60 | 1.00 | 33/33 | 1.00 |
| Steak Pi, lean | 60/60 | 0.80 (0.67 to 0.96), better | 32/33 | 0.80 (0.63 to 1.00), no clear difference |
| Steak DSH | 60/60 | 1.01 (0.81 to 1.22), no clear difference | 33/33 | 1.20 (0.89 to 1.69), no clear difference |
| Stock DeepSeek Harness | 60/60 | 1.41 (1.16 to 1.70), worse | 33/33 | 1.50 (1.26 to 1.84), worse |
| Steak Pi, default | 60/60 | 1.55 (1.33 to 1.79), worse | 33/33 | 0.88 (0.64 to 1.15), no clear difference |
| Codex CLI | 60/60 | 2.43 (1.96 to 2.99), worse | 32/33 | 2.09 (1.68 to 2.64), worse |

- Steak DSH against stock DeepSeek Harness: 0.71 times the cost on the short set (0.62 to 0.83), better; 0.80 times on
  the long set (0.63 to 1.02), no clear difference, and 0.68 times the time (0.60 to 0.79).
- Every Steak arm, and stock Pi, was cheaper than Codex CLI on both sets (0.33 to 0.64 times its cost).
- What this does not show: one model, one machine. Every harness solved nearly everything, so this compares cost and
  time, not ability on hard problems. The long set did not separate harnesses on correctness in its pilot, so its
  correct counts carry little weight; the two misses were both on the same task (L6). Codex CLI ran stock with an
  empty home on a model it was not built for, and its turn count is a lower bound.

**Quality, speed and cost together, 2026-11-12.** Stock Pi, Codex CLI, stock DeepSeek Harness, Steak DSH 0.5.0 and
Steak Pi 0.29.0, each with no flags, on DeepSeek V4.1 Flash, three repeats, paired. Ratios are against stock Pi; below
1.00 is cheaper or faster. Rows: [short](../benchmarks/2026-11-12-triple-deepseek-short),
[long](../benchmarks/2026-11-12-triple-deepseek-long-v1),
[long, reasoning off](../benchmarks/2026-11-12-triple-deepseek-long-v1-reasoning-off).

| Harness | Short: correct | Short: cost | Short: time | Long: correct | Long: cost | Long: time |
|---|---|---|---|---|---|---|
| Stock Pi | 60/60 | 1.00 | 1.00 | 33/33 | 1.00 | 1.00 |
| Steak Pi | 60/60 | 1.04 (0.94 to 1.15) | 1.10 (0.88 to 1.37) | 33/33 | 0.85 (0.74 to 1.03) | 0.83 (0.64 to 1.09) |
| Steak DSH | 60/60 | 1.05 (0.95 to 1.18) | 1.09 (0.86 to 1.39) | 31/33 | 1.07 (0.83 to 1.36) | 1.03 (0.82 to 1.31) |
| Stock DeepSeek Harness | 60/60 | 1.64 (1.46 to 1.82) | 1.37 (1.06 to 1.73) | 33/33 | 1.73 (1.23 to 2.58) | 1.47 (1.02 to 2.08) |
| Codex CLI | 60/60 | 2.24 (1.88 to 2.62) | 1.58 (1.28 to 1.94) | 32/33 | 1.81 (1.40 to 2.21) | 2.45 (1.72 to 3.65) |

- Steak Pi and Steak DSH are level with stock Pi on all three axes: no interval excludes 1.00, and no quality
  difference excludes zero. Stock DeepSeek Harness and Codex CLI are worse than stock Pi on cost and on time.
- Steak DSH against stock DeepSeek Harness: 0.64 times the cost on short tasks (0.58 to 0.72) and, on long tasks, 0.62
  times the cost (0.43 to 0.90) and 0.70 times the time (0.53 to 0.93), with 31 of 33 correct against 33 of 33. Both
  misses were one task (L6); eight more repeats of it gave Steak DSH 8 of 8.
- Quality: to move correctness off the ceiling the long set was run with reasoning switched off. Correct out of 33:
  Codex CLI 32, Steak Pi 31, stock Pi 30, Steak DSH 29, stock DeepSeek Harness 28. No paired difference excludes zero
  (the intervals are about 15 points either way), so this does not rank the harnesses on quality.
- One model, one machine, one benchmark at a time. Time is comparable within a run, not across runs.

**A second model, all six harnesses, 2026-11-12.** Claude Haiku 5.5 on a per-token route, short set, three repeats
([rows](../benchmarks/2026-11-12-harness-haiku-openrouter-short)).

| Harness | Correct | Cost vs stock Pi (95%) |
|---|---|---|
| Stock Pi | 60/60 | 1.00 |
| Steak Pi, lean | 60/60 | 0.83 (0.65 to 1.03), no clear difference |
| Steak Pi, default | 59/60 | 0.94 (0.77 to 1.15), no clear difference |
| Steak DSH | 60/60 | 1.34 (1.19 to 1.51), worse |
| Stock DeepSeek Harness | 60/60 | 1.41 (1.22 to 1.64), worse |
| Codex CLI | 60/60 | 1.94 (1.56 to 2.38), worse |

- Steak DSH against stock DeepSeek Harness: 0.95 times the cost (0.84 to 1.10), no clear difference. Its clear win on
  the first model (0.71 times) did not carry over to this one.
- Steak Pi run lean against the default run: 0.88 times the cost (0.77 to 1.00), better.
- Every other arm was cheaper than Codex CLI (0.43 to 0.73 times its cost).
- The one Steak Pi miss was a run killed at the 600-second hard timeout with nothing recorded, not a wrong answer. The
  same task run 12 more times finished 12 of 12 in at most 23 seconds, so the cause is unknown. The runner used to
  drop the log of a timed-out run; since 0.4.1 it keeps it.

