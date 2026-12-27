# Local inference on Apple M5 Max

Three-run means on Apple M5 Max (32-core GPU, 36 GB, macOS 27.0.1). Jet 0.3.0 measured Dec 27, 2026; stock Splash 1.9.0 and llama.cpp 1.2.0 controls measured Dec 26, 2026. [Conditions and reproduction](README.md).

| Workload | Jet 0.3.0 | Splash 1.9.0 | llama.cpp 1.2.0 |
|---|---:|---:|---:|
| Prose, tok/s | 170.7 | 173.4 | 69.0 |
| Rust, tok/s | 271.9 | 205.0 | 69.3 |
| Python, tok/s | 308.0 | 210.0 | 69.0 |
| Rust refactor, tok/s | 680.1 | 579.0 | 71.1 |
| Four streams total, tok/s | 390.5 | 364.0 | 154.0 |
| Eight streams total, tok/s | 517.9 | 556.0 | 207.0 |
| Prompt (~3.3k), tok/s | 5,391.9 | 4,636.0 | 1,503.0 |
| Prompt (~6.8k), tok/s | 5,347.1 | 4,579.0 | Context limit |
| First text, ms | 40.4 | 43.5 | 159.0 |
| Process to ready, s | 5.2 | 12.0 | 14.0 |
| Install excluding models, MB | 8.2 | 322.0 | 23.3 |
