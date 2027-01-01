# 3D physics engines on Apple M5 Max

Minimum wall-clock milliseconds across 2 repeats on Apple M5 Max (18 cores: 6P + 12E, 36 GB RAM, macOS 27.0.1 Apple Silicon, AppleClang 21.0.0, 60 Hz, 4 substeps). Clack3D 0.1.0 (`#![forbid(unsafe_code)]`, 4-wide F4 NEON SIMD) vs stock C17 Box3D (Release, NEON SIMD width 4). [Conditions and reproduction](README.md).

## Single-threaded (1T)

| Scene | Bodies | Steps | Clack3D 0.1.0 (ms) | Box3D stock (ms) | Ratio (Box3D / Clack3D) |
|---|---:|---:|---:|---:|---:|
| `large_pyramid` | 5,051 | 200 | 1,180.36 | 664.20 | 0.56x |
| `many_pyramids` | 10,781 | 100 | 974.54 | 686.50 | 0.70x |
| `joint_grid` | 10,000 | 100 | 273.48 | 460.00 | 1.68x |
| `sleep` | 2,101 | 300 | 506.49 | 340.60 | 0.67x |
| `mesh_drop` | 10,001 | 170 | 834.17 | 841.10 | 1.01x |
| `buoyancy` | 4,001 | 600 | 1,214.22 | 921.30 | 0.76x |
| `convex_pile` | 5,121 | 500 | 3,339.64 | 2,869.90 | 0.86x |

## Multi-threaded (6T and 12T)

| Scene | Clack3D 6T (ms) | Box3D 6T (ms) | Clack3D 12T (ms) | Box3D 12T (ms) | Clack3D 1T == 6T == 12T Hash |
|---|---:|---:|---:|---:|---|
| `large_pyramid` | 581.14 | 162.70 | 643.68 | 170.64 | `0x2065ba08fe724bf9` (bit-exact) |
| `many_pyramids` | 376.29 | 145.90 | 335.81 | 130.31 | `0x8950e1094be5a8da` (bit-exact) |
| `joint_grid` | 132.91 | 131.70 | 140.91 | 87.80 | `0x9a7a08d7d79f0325` (bit-exact) |
| `sleep` | 209.39 | 156.40 | 200.69 | 155.98 | `0x9e053a36fcc12fb1` (bit-exact) |
| `mesh_drop` | 300.31 | 220.50 | 279.43 | 176.16 | `0x0302d681b62e41a8` (bit-exact) |
| `buoyancy` | 584.05 | 507.80 | 596.33 | 478.48 | `0x9240a11ad7074b48` (bit-exact) |
| `convex_pile` | 2,239.02 | 801.00 | 2,116.03 | 670.07 | `0xa0676df78005614f` (bit-exact) |

## Accuracy and WebAssembly footprint

| Check | Result | Baseline / Reference |
|---|---|---|
| `stack_10` physical validation | `top_y = 9.4832`, `slept = true` | 1.68 mm/box compression across 10 stacked boxes |
| Cross-thread determinism | 7 / 7 scenes bit-exact (`1T == 6T == 12T`) | 64-bit full-world state hash |
| WebAssembly bundle size | 347 KB (`clack3d.wasm`) | 3.52 MB Rapier 0.21 WASM+JS (10.1x smaller) |
