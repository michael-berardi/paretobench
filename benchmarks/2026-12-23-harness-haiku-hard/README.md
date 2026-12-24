# Claude Haiku 5.5: harness run, hard set, 2026-12-23

Answer first: Claude Code 2.1.357 solved 29 of 30, Gauss 2.1.31 26 of 30 and Steak Pi 0.54.8 26 of 30. The differences are too
small to rank the harnesses on ability. Against Claude Code, Gauss cost 0.72 (0.54 to 0.88) times as much and Steak Pi 0.73 (0.40 to 1.32).

## What was run

- Model: Claude Haiku 5.5 (Claude Code subscription login), reasoning effort medium. Hard set `hard-v1`, 15 tasks, two repetitions each, 90 runs, paired on
  (task, repetition). No task ran twice at the same time.
- Stock harnesses, set up as in the [short run](../2026-12-23-harness-haiku-short/README.md): no operator settings, `CLAUDE.md`, hooks or plugins. Steak Pi ran on Pi 1.0.4.
- Cost is list price applied to the token counts, an estimate for comparison. On a subscription nothing was charged per token.

## Results

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.357 | 29/30 | $0.0392 | 68 s | 1.00 | 1.00 | - |
| Gauss 2.1.31 | 26/30 | $0.0234 | 49 s | 0.72 (0.54 to 0.88) | 0.93 (0.73 to 1.07) | 26/29 |
| Steak Pi 0.54.8 | 26/30 | $0.0287 | 91 s | 0.73 (0.40 to 1.32) | 1.55 (1.23 to 2.14) | 25/30 |

Ratios are paired on (task, repetition) with 95% bootstrap intervals (5000 resamples of whole tasks, seed 1). Below 1.00 is cheaper or faster.

## Every run that was not correct

- Claude Code 2.1.357, X15 (the access rules), repeat 1: missing [], wrong ['assign_patient', 'import_room', 'import_staff']
- Gauss 2.1.31, X15 (the access rules), repeat 2: missing ['close_patient'], wrong []
- Steak Pi 0.54.8, X4 (the interactive setup program), repeat 1: stopped at the time limit
- Gauss 2.1.31, X14 (the chat of 900 messages), repeat 2: 1 wrong: school fence: day is Tuesday, not Monday
- Steak Pi 0.54.8, X14 (the chat of 900 messages), repeat 1: 5 wrong: swimming pool filter: who is Greta, not Wen; swimming pool filter: day is Tuesday, not Thursday; harbour survey: who is Omar, not Wen; court house boiler: who is Tariq, not Priya; bakery oven
- Gauss 2.1.31, X7 (the interpreter), repeat 2: 1 of 62 programs differ: index_errors
- Gauss 2.1.31, X13 (the lost price list), repeat 2: stopped at the time limit
- Steak Pi 0.54.8, X13 (the lost price list), repeat 1: stopped at the time limit
- Steak Pi 0.54.8, X13 (the lost price list), repeat 2: stopped at the time limit

## What the misses mean

- Three Steak Pi runs hit the time limit. In X4 a command hung for the whole time, and in one X13 run a search script ran for eight minutes: nothing
  stopped a command without a time limit. Steak Pi 0.54.9 stops it after 300 seconds. In the other X13 run the model had asked for 15 minutes.
- Steak Pi 0.54.7 solved 13 of 25 before this run, mostly because Haiku could not think in it: 7 of the 12 misses ended in a refused
  or cut-off reply. 0.54.8 repairs that and was used here.
- A Gauss run that is ended by the time limit tells nothing about its use, so its cost is unknown; its average cost and the cost and token ratios leave
  that run out.
- The other misses are mistakes of the model in reading rules or data.

## Limits

- Steak Pi rows were counted again from their raw logs where ParetoBench had left out what came before the finish guard spoke or before the time limit.
  One Claude Code run of X10 was graded again: a check that the prompt did not justify was removed.
- Two repetitions show faults; they do not settle small differences in ability.
- One machine, which did other work too: read the times as rough.
- The tasks were made by the authors of Gauss and Steak Pi, and earlier runs of the set led to fixes in both before this run.
