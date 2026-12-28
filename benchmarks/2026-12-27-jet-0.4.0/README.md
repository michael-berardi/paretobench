# Local inference, Jet 0.4.0 (December 27, 2026)

[Jet](https://paretocybernetics.com/projects/jet/) 0.4.0 against stock Splash 1.9.0 and stock llama.cpp 1.2.0 (build 13368) on one Apple M5 Max (32-core GPU, 36 GB unified memory, macOS 27.0.1).

[Results](summary.md) · [Round data](rows.jsonl) · [Means and per-round scores](summary.json) · [Benchmark runner](panel.py)

## Method

- **Model and settings:** `Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS` (14.5 GiB split GGUF), 32,768 context, 8 slots, greedy decoding (`temperature=0`), thinking disabled.
- **Drafting:** Jet 0.4.0 and Splash 1.9.0 use `DFlash2-Q8_0` (411 MiB). Stock llama.cpp 1.2.0 has no DFlash2 support and runs without a draft. Splash ran offline, text-only, without its web UI or disk cache.
- **Baselines:** Splash 1.9.0 and llama.cpp 1.2.0 controls in [baselines.json](baselines.json) are three-round means from the December 26 stock run on the same Mac. Jet 0.4.0 ran three fresh server launches on the identical panel used for Jet 0.2.0 and 0.3.0 (one unmeasured warm-up per launch, unique prompt prefixes to prevent prefix caching).
- **Metrics:** Single-stream decode is `(completion_tokens - 1) / (last_text - first_text)` (512-token cap). Four- and eight-stream totals divide all completion tokens by wall time from earliest request send to last stream finish (256 tokens/stream). First text (TTFT) is send-to-first-content latency on a 64-token prompt. Prompt rates divide reported prompt tokens (3,281 and 6,844) by time to first text; stock llama.cpp 1.2.0 splits 32k context across 8 slots (4,096 tokens/slot), so the 6.8k prompt exceeds its per-slot limit. Startup measures process launch to `/health` 200.
- **Install size:** Jet 0.4.0 is 8,274,898 bytes (`jet` 1,037,080 + `jet.metallib` 7,237,818, MB = 1,000,000 bytes, excluding model weights).

## Reproduce

```sh
python3 summarize.py                 # rebuild summary.json and summary.md from rows.jsonl
export MODEL=/path/to/first-shard.gguf DRAFT=/path/to/draft.gguf
mkdir rerun
python3 panel.py rerun/rows.jsonl    # runs Jet 0.4.0 only across 3 rounds
python3 summarize.py rerun
```
