# Published results

[Setup and usage](../README.md) · [Methodology](METHODOLOGY.md)

## Local inference, 2026-12-27

[Jet 0.2.0 with saved Splash 1.9.0 and llama.cpp 1.2.0 results](../benchmarks/2026-12-27-jet-0.2.0/summary.md) on one M5 Max. This separate test measures streaming speed and latency, not coding-task correctness. [Protocol and raw timings](../benchmarks/2026-12-27-jet-0.2.0/)

## Results, 2026-12-23: Gauss, Steak Pi, Steak DSH and Claude Code on three models

Three harness runs on the short set (20 tasks; three repeats on the Claude models, two on DeepSeek), paired on task and repeat. On the Claude
models: Claude Code 2.1.357, Gauss 2.1.32 and Steak Pi 0.54.9 on Pi 1.0.4. On DeepSeek: Gauss 2.1.27, Steak Pi 0.54.7 on Pi 1.0.4, Steak DSH
0.25.0 on DeepSeek Harness 0.2.2-rc.1, stock Pi 1.11.0 and stock DeepSeek Harness 0.3.0-rc.4. Every harness solved every run, so these runs
compare cost and time, not ability. Ratios below 1.00 are cheaper or faster. What the harnesses can and cannot do is in the [hard set](#hard-tasks).

**Corrected on 2026-12-23.** ParetoBench could count a Steak Pi run too low: when Steak Pi's finish guard made the agent go on, only the part after
that was counted. At least one Haiku run was affected. Both Claude runs were made again with 0.10.0. The DeepSeek run is the older one, because
we no longer pay per token for a benchmark: read its Steak Pi cost as a lower limit. Nothing else in it is affected.

### Claude Sonnet 5.6

Rows and write-up: [rows](../benchmarks/2026-12-23-harness-sonnet-short).

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.357 | 60/60 | $0.0256 | 6.5 s | 1.00 | 1.00 | - |
| Gauss 2.1.32 | 60/60 | $0.0120 | 5.3 s | 0.47 (0.39 to 0.56) | 0.76 (0.71 to 0.82) | 58/60 |
| Steak Pi 0.54.9 | 60/60 | $0.0168 | 10.3 s | 0.66 (0.49 to 0.84) | 1.48 (1.35 to 1.62) | 56/60 |

### Claude Haiku 5.5

Rows and write-up: [rows](../benchmarks/2026-12-23-harness-haiku-short).

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.357 | 60/60 | $0.0026 | 7.8 s | 1.00 | 1.00 | - |
| Gauss 2.1.32 | 60/60 | $0.0012 | 5.8 s | 0.45 (0.37 to 0.53) | 0.72 (0.66 to 0.79) | 58/60 |
| Steak Pi 0.54.9 | 60/60 | $0.0014 | 11.3 s | 0.54 (0.40 to 0.70) | 1.37 (1.23 to 1.53) | 58/60 |

### DeepSeek V4.1 Flash

Rows and write-up: [rows](../benchmarks/2026-12-23-harness-deepseek-short).

| Harness | Correct | Cost per run | Median time | Cost vs stock DSH (95%) | Time vs stock DSH (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| DeepSeek Harness 0.3.0-rc.4 (stock) | 40/40 | $0.00099 | 10.8 s | 1.00 | 1.00 | - |
| Gauss 2.1.27 | 40/40 | $0.00042 | 6.2 s | 0.42 (0.34 to 0.53) | 0.61 (0.54 to 0.68) | 40/40 |
| Pi 1.11.0 (stock) | 40/40 | $0.00061 | 8.2 s | 0.61 (0.52 to 0.72) | 0.72 (0.65 to 0.81) | 29/40 |
| Steak DSH 0.25.0 | 40/40 | $0.00069 | 9.9 s | 0.69 (0.65 to 0.74) | 0.87 (0.83 to 0.93) | 37/40 |
| Steak Pi 0.54.7 | 40/40 | $0.00054 | 7.2 s | 0.55 (0.44 to 0.70) | 0.75 (0.62 to 0.93) | 37/40 |

### Limits of these runs

- One machine, one day, two or three repetitions, on a Mac that did other work too. **Read the times as rough.** Token counts and cost do not
  depend on load.
- The short set is at ceiling (every run correct). It says nothing about harder-task ability.
- One Claude Code login served all Claude runs, with the account fixed for every tool; for Gauss that meant `--config-dir`
  and `GAUSS_CLAUDE_ACCOUNT_ROUTER=off`. DeepSeek ran through OpenRouter.

## Hard tasks

The 15 tasks of `hard-v1`, two repeats each, 90 runs per model. Each task aims at one part of an agent that real work depends on
([list](METHODOLOGY.md#the-hard-task-set-hard-v1)). They show where an agent fails; two repeats are too few to rank agents on ability.

### Claude Sonnet 5.6, hard set

[Rows and every miss](../benchmarks/2026-12-23-harness-sonnet-hard).

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.357 | 30/30 | $0.1544 | 50 s | 1.00 | 1.00 | - |
| Gauss 2.1.31 | 29/30 | $0.0978 | 27 s | 0.63 (0.51 to 0.74) | 0.73 (0.60 to 0.84) | 28/30 |
| Steak Pi 0.54.7 | 30/30 | $0.1239 | 42 s | 0.80 (0.58 to 0.99) | 1.02 (0.78 to 1.22) | 22/30 |

### Claude Haiku 5.5, hard set

[Rows and every miss](../benchmarks/2026-12-23-harness-haiku-hard).

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.357 | 29/30 | $0.0392 | 68 s | 1.00 | 1.00 | - |
| Gauss 2.1.31 | 26/30 | $0.0234 | 49 s | 0.72 (0.54 to 0.88) | 0.93 (0.73 to 1.07) | 26/29 |
| Steak Pi 0.54.8 | 26/30 | $0.0287 | 91 s | 0.73 (0.40 to 1.32) | 1.55 (1.23 to 2.14) | 25/30 |

One Gauss run on Haiku hit the time limit and did not report its cost. The ratios leave out that pair, so 0.72 differs from the quotient of the two
averages.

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

