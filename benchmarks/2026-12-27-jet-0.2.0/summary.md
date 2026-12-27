# Local inference on Apple M5 Max

Jet: three new rounds. Splash and llama.cpp: archived means, not fresh runs. Prompts differ; these are reference values, not matched speedups. [Conditions and reproduction](README.md).

| Workload | Jet 0.2.0 | Splash 1.9.0 (saved) | llama.cpp 1.2.0 (saved) |
|---|---:|---:|---:|
| Prose, tok/s | 163.2 | 173.4 | 69.0 |
| Rust, tok/s | 247.6 | 205.0 | 69.3 |
| Python, tok/s | 291.1 | 210.0 | 69.0 |
| Rust refactor, tok/s | 649.9 | 579.0 | 71.1 |
| Four streams total, tok/s | 352.5 | 364.0 | 154.0 |
| Eight streams total, tok/s | 476.4 | 556.0 | 207.0 |
| Prompt (~3.3k), tok/s | 5,191.1 | 4,636.0 | 1,503.0 |
| Prompt (~6.8k), tok/s | 5,119.2 | 4,579.0 | Context limit |
| First text, ms | 41.2 | 43.5 | 159.0 |
| Process to ready, s | 7.3 | 12.0 | 14.0 |
| Install excluding models, MB | 8.1 | 322.0 | 23.3 |
