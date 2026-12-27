# Local inference, December 27, 2026

[Jet](https://paretocybernetics.com/projects/jet/) 0.2.0, Splash 1.9.0 and llama.cpp 1.2.0 (build 13368) on one Apple M5 Max, 32 GPU cores, 36 GB unified memory, macOS 27.0.1. We make Jet. This is a **separate local throughput series**, not a coding-agent score or a model quality test. The original Jet 0.1.0 launch prompts were not archived. This panel defines new repeatable prompts, so don't treat changes from that table as version gains.

[Results](summary.md) · [Round data](rows.jsonl) · [Means and individual scores](summary.json) · [Requests and server commands](panel.py)

## Saved controls

The December 27 publication refresh measures only Jet. [Saved controls](baselines.json) transcribes the [December 26 release table](https://github.com/michael-berardi/jet/blob/888dff4dcec819740d3eadea4a0c4ce68fe3429e/docs/benchmarks.md), including its rounding. Its Splash and llama.cpp numbers are three-round arithmetic means; no baseline raw rows were reconstructed. The earlier 6,845-token prompt did not fit llama.cpp’s 4,096 tokens per slot. The original startup figures were reported as cold starts. Exact prompt text, timer boundaries and host load were not retained. Use these references for context, **not** for a matched speedup claim.

For a Jet-only release, rerun only Jet. Keep this control file pinned and reuse the prompt generator, model, settings, metric definitions and machine. Refresh a control only when its selected version or the benchmark conditions change, or a measurement is invalid. Archive a new series before making a matched comparison if the old protocol cannot be reproduced.

## Conditions

- Stock Jet, three process launches with different ticket IDs. One short warm-up is recorded but not scored. Machine reserved against queued builds; other desktop activity can affect results. The per-start `load1` is the one-minute OS load average, not GPU utilization.
- Same `Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS` split GGUF, 32,768 context setting, eight slots, temperature zero, thinking disabled. Jet uses `DFlash2-Q8_0`; the saved Splash run used DFlash2 and llama.cpp ran without a draft. These compare complete engines, not individual kernels. Splash ran offline, text-only, without its web UI or disk cache. See `command()` for Jet’s flags.
- For one stream, decode is `(completion tokens − 1) / (last text − first text)` from streaming HTTP, with a 512-token cap. For four or eight streams, total completion tokens divided by wall time from the earliest send through the last finished stream, including prompt processing (256 tokens per stream maximum). The repetitive Rust rename is especially suitable for lookup, not a general code-writing speed.
- First text is the delay from sending a short request to receiving nonempty content. Effective prompt rate divides reported input tokens by that delay on a longer request, **including** transport and first-token work. It is not a kernel timer. Startup is process launch to successful HTTP readiness (`/health`); no filesystem cache flush. Means are arithmetic, not peaks. Individual sample times are seconds relative to each case's earliest send.
- Jet 0.2.0 is 8,126,263 bytes: executable 1,014,040 plus Metal library 7,112,223. MB means 1,000,000 bytes, excluding model weights. Other package sizes are from the archived table.

## Reproduce

Use Python 3.11+ on a compatible Mac. Install Jet 0.2.0 on PATH. From this directory:

```sh
python3 summarize.py                 # rebuild summaries without running any engine
export MODEL=/path/to/first-shard.gguf DRAFT=/path/to/draft.gguf
mkdir rerun
python3 panel.py rerun/rows.jsonl   # only Jet; refuses an existing output path
python3 summarize.py rerun         # automatically reads the pinned controls
```

The recorder keeps usage, timing and a digest of output text, not the answers. No baseline servers, model downloads or paid API calls are part of the refresh.
