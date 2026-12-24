# Claude Sonnet 5.6: harness run, hard set, 2026-12-23

Answer first: Claude Code 2.1.357 solved 30 of 30, Gauss 2.1.31 29 of 30 and Steak Pi 0.54.7 30 of 30. The differences are too
small to rank the harnesses on ability. Against Claude Code, Gauss cost 0.63 (0.51 to 0.74) times as much and Steak Pi 0.80 (0.58 to 0.99).

## What was run

- Model: Claude Sonnet 5.6 (Claude Code subscription login), reasoning effort medium. Hard set `hard-v1`, 15 tasks, two repetitions each, 90 runs, paired on
  (task, repetition). No task ran twice at the same time.
- Stock harnesses, set up as in the [short run](../2026-12-23-harness-sonnet-short/README.md): no operator settings, `CLAUDE.md`, hooks or plugins. Steak Pi ran on Pi 1.0.4.
- Cost is list price applied to the token counts, an estimate for comparison. On a subscription nothing was charged per token.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.357 | 30/30 | $0.1544 | 50 s | 1.00 | 1.00 | - |
| Gauss 2.1.31 | 29/30 | $0.0978 | 27 s | 0.63 (0.51 to 0.74) | 0.73 (0.60 to 0.84) | 28/30 |
| Steak Pi 0.54.7 | 30/30 | $0.1239 | 42 s | 0.80 (0.58 to 0.99) | 1.02 (0.78 to 1.22) | 22/30 |

Ratios are paired on (task, repetition) with 95% bootstrap intervals (5000 resamples of whole tasks, seed 1). Below 1.00 is cheaper or faster.

## Every run that was not correct

- Gauss 2.1.31, X5 (40 MB of output), repeat 2: wanted ['errors: 1070', 'before gap: 271717', 'vault: QX-🔑77-9134'], got ['errors: 1070', 'before gap: 271717', 'vault: QX-🔓77-9134']

## What the misses mean

Gauss's one miss is a single character: the model printed the line as raw bytes and turned them into the wrong emoji itself. In ten more runs of
that task it happened once; Claude Code and Steak Pi had ten of ten each. Gauss passed the output on unchanged.

## Limits

- Three Steak Pi rows were counted again from their raw logs, because ParetoBench had left out what came before the finish guard spoke.
- Two repetitions show faults; they do not settle small differences in ability.
- One machine, which did other work too: read the times as rough.
- The tasks were made by the authors of Gauss and Steak Pi, and earlier runs of the set led to fixes in both before this run.
