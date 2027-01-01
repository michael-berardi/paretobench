# 3D physics engines on Apple M5 Max

Back-to-back 1:1-matched minimum wall-clock milliseconds across 2 repeats on Apple M5 Max (18 cores: 6 Super + 12 Performance, 36 GB RAM, macOS 27.0.1 Apple Silicon, AppleClang 21.0.0, 60 Hz, 4 substeps). Clack3D 0.1.1 (`#![forbid(unsafe_code)]`, 4-wide F4 NEON SIMD) vs stock C17 Box3D (Release, NEON SIMD width 4). [Conditions and reproduction](README.md).

## Single-threaded (1T)

| Scene | Bodies | Steps | Clack3D 0.1.1 (ms) | Box3D stock (ms) | Ratio (Box3D / Clack3D) |
|---|---:|---:|---:|---:|---:|
| `large_pyramid` | 5,051 | 200 | 1,337.44 | 739.50 | 0.55x |
| `many_pyramids` | 10,781 | 100 | 1,084.60 | 791.86 | 0.73x |
| `joint_grid` | 10,000 | 100 | 311.33 | 476.42 | 1.53x |
| `sleep` | 2,101 | 300 | 512.26 | 359.09 | 0.70x |
| `mesh_drop` | 10,001 | 170 | 1,184.43 | 883.08 | 0.75x |
| `buoyancy` | 4,001 | 600 | 2,029.90 | 937.48 | 0.46x |
| `convex_pile` | 5,121 | 500 | 5,428.02 | 2,792.79 | 0.51x |

## Multi-threaded (6T and 12T)

| Scene | Clack3D 6T (ms) | Box3D 6T (ms) | Clack3D 12T (ms) | Box3D 12T (ms) | Clack3D 1T == 6T == 12T Hash |
|---|---:|---:|---:|---:|---|
| `large_pyramid` | 665.74 | 153.05 | 637.68 | 173.41 | `0x2065ba08fe724bf9` (bit-exact) |
| `many_pyramids` | 423.31 | 135.17 | 358.26 | 122.60 | `0x8950e1094be5a8da` (bit-exact) |
| `joint_grid` | 174.17 | 97.75 | 169.81 | 91.66 | `0x9a7a08d7d79f0325` (bit-exact) |
| `sleep` | 210.70 | 102.81 | 194.72 | 217.37 | `0xa4e88da7a56ccb1b` (bit-exact) |
| `mesh_drop` | 395.80 | 181.71 | 355.76 | 176.98 | `0xa80811bdef9b05df` (bit-exact) |
| `buoyancy` | 1,180.57 | 432.71 | 1,121.22 | 481.68 | `0xe44615b6ddc1fd36` (bit-exact) |
| `convex_pile` | 2,967.77 | 684.73 | 2,807.39 | 647.55 | `0x13c4bb8e51e5147d` (bit-exact) |

## Accuracy and WebAssembly footprint

| Check | Result | Baseline / Reference |
|---|---|---|
| `stack_10` physical validation | `top_y = 9.4832`, `slept = true [PASS]` | 1.68 mm/box compression across 10 stacked boxes (expected ~9.50) |
| `mesh_drop_int` tunneling check | `min_y = -0.4398`, `below_terrain = 0 [PASS]` | 0 of 10,000 spinning boxes tunnel through `±0.5 m` wave terrain |
| Cross-thread determinism | 7 / 7 scenes bit-exact (`1T == 6T == 12T`) | 64-bit full-world state hash (Box3D also supports MT determinism via `DeterminismTest`) |
| WebAssembly + JS bundle size | 372 KB total (`357 KB` `.wasm` + `14 KB` `.js`, `138 KB` gzipped) | 3.52 MB Rapier 0.21 WASM+JS (9.5x smaller; 30-fn C ABI/WASM subset vs full native Clack library) |
