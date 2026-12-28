# Local inference on Apple M5 Max

Three-run means on Apple M5 Max (32-core GPU, 36 GB, macOS 27.0.1). Jet 0.4.0 measured Dec 27, 2026; stock Splash 1.9.0 and llama.cpp 1.2.0 controls measured Dec 26, 2026. [Conditions and reproduction](README.md).

| Workload | Jet 0.4.0 | Splash 1.9.0 | llama.cpp 1.2.0 |
|---|---:|---:|---:|
| Prose, tok/s | 174.1 | 173.4 | 69.0 |
| Rust, tok/s | 287.1 | 205.0 | 69.3 |
| Python, tok/s | 313.7 | 210.0 | 69.0 |
| Rust refactor, tok/s | 689.3 | 579.0 | 71.1 |
| Four streams total, tok/s | 395.8 | 364.0 | 154.0 |
| Eight streams total, tok/s | 558.3 | 556.0 | 207.0 |
| Prompt (~3.3k), tok/s | 5,470.2 | 4,636.0 | 1,503.0 |
| Prompt (~6.8k), tok/s | 5,374.2 | 4,579.0 | Context limit |
| First text, ms | 40.5 | 43.5 | 159.0 |
| Process to ready, s | 5.4 | 12.0 | 14.0 |
| Install excluding models, MB | 8.3 | 322.0 | 23.3 |
