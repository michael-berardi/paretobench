# 3D physics engines on Apple M5 Max — Clack3D 0.2.0

Interleaved back-to-back 1:1-matched minimum wall-clock milliseconds across 3 repeats on Apple M5 Max (18 cores: 6 Super + 12 Performance, 36 GB RAM, macOS 27.0.1 — macOS (Apple Silicon)). Stock Clack (`--release`, `-O3 -fno-math-errno`, default `-ffp-contract=off`, `#![forbid(unsafe_code)]`) vs stock upstream C17 Box3D (`erincatto/box3d`, Release, AppleClang 21.0.0 `-O3 -DNDEBUG -ffp-contract=off`, 4-wide NEON SIMD) at 60 Hz, 4 substeps. [Conditions and reproduction](README.md).

- **1T geometric mean:** **1.22x faster** than stock Box3D (wins **5 of 7** scenes: `joint_grid` 2.40x, `mesh_drop` 1.32x, `sleep` 1.25x, `many_pyramids` 1.18x, `buoyancy` 1.13x).
- **6T geometric mean:** **1.06x faster** than stock Box3D (wins **4 of 7** scenes: `joint_grid` 1.62x, `sleep` 1.19x, `buoyancy` 1.17x, `mesh_drop` 1.05x).
- **12T geometric mean:** **1.01x overall** (wins **3 of 7** scenes: `buoyancy` 1.37x, `sleep` 1.32x, `joint_grid` 1.29x; virtual tie on `convex_pile` 742.84 vs 730.79 ms).
- **vs Clack3D 0.1.1:** **1.6x–3.8x faster** across all 7 scenes at 12T (`convex_pile` 3.77x, `buoyancy` 3.07x, `large_pyramid` 2.04x, `many_pyramids` 2.03x, `mesh_drop` 1.98x, `joint_grid` 1.98x, `sleep` 1.62x).

## Single-threaded (1T)

| Scene | Bodies / Constraints | Steps | Clack3D 0.2.0 (ms) | Box3D stock (ms) | Ratio (Box3D / Clack3D) |
|---|---|---:|---:|---:|---:|
| `joint_grid` | 10,000 bodies, 19,800 joints | 100 | **191.87** | 460.75 | **2.40x** |
| `sleep` | 2,101 bodies, 5,900 contacts (thresh 1.0) | 300 | **277.62** | 346.99 | **1.25x** |
| `buoyancy` | 4,001 bodies, sloshing 5-shape tank, sleep OFF | 600 | **811.41** | 918.35 | **1.13x** |
| `mesh_drop` | 10,001 bodies (0 tunneling) | 170 | **644.53** | 853.42 | **1.32x** |
| `many_pyramids` | 10,781 bodies, 28,420 contacts | 100 | **645.55** | 761.68 | **1.18x** |
| `large_pyramid` | 5,051 bodies, 15,288 contacts | 200 | 798.18 | 720.70 | 0.90x |
| `convex_pile` | 5,121 bodies, 32-pt hulls | 500 | 3,277.84 | 2,916.23 | 0.89x |

## Multi-threaded (6T and 12T)

| Scene | Clack3D 6T (ms) | Box3D 6T (ms) | 6T Ratio | Clack3D 12T (ms) | Box3D 12T (ms) | 12T Ratio | Clack3D 1T == 6T == 12T Hash |
|---|---:|---:|---:|---:|---:|---:|---|
| `joint_grid` | **76.03** | 123.29 | **1.62x** | **74.28** | 95.63 | **1.29x** | `0xf2af6e3e14ab21c5` (bit-exact) |
| `sleep` | **145.85** | 173.48 | **1.19x** | **128.85** | 170.27 | **1.32x** | `0x5b4fd5c57d0b27fc` (bit-exact) |
| `buoyancy` | **407.74** | 475.78 | **1.17x** | **365.55** | 501.38 | **1.37x** | `0xbe7456b02346a787` (bit-exact) |
| `mesh_drop` | **222.19** | 233.25 | **1.05x** | 184.62 | 170.29 | 0.92x | `0xef876a65e0c1e85d` (bit-exact) |
| `many_pyramids` | 222.50 | 185.92 | 0.84x | 164.79 | 133.65 | 0.81x | `0xdb402a4273cfed9f` (bit-exact) |
| `large_pyramid` | 330.79 | 241.25 | 0.73x | 319.51 | 213.23 | 0.67x | `0xb1f3f0dcb83df743` (bit-exact) |
| `convex_pile` | 824.65 | 790.29 | 0.96x | 742.84 | 730.79 | 0.98x | `0xb68cb5e52603ade9` (bit-exact) |

## Accuracy, verification, and WebAssembly footprint

| Check | Result | Baseline / Reference |
|---|---|---|
| `make test` | 26 / 26 pass | Full Clack3D unit & integration test suite |
| `make verify` | exit 0 (`390 proved`, `0` unsafe) | `#![forbid(unsafe_code)]`, zero external runtime deps |
| `stack_10` physical validation | `top_y = 9.4832`, `slept = true [PASS]` | 1.68 mm/box compression across 10 stacked boxes (expected ~9.50) |
| `mesh_drop_int` tunneling check | `min_y = -0.4416`, `below_terrain = 0 [PASS]` | 0 tunneling through wave terrain |
| Cross-thread determinism | 7 / 7 scenes bit-exact (`1T == 6T == 12T`) | 64-bit full-world state hash (Box3D also supports MT determinism via `DeterminismTest`) |
| Castles of Sand unit tests | 293 / 293 pass (1 ignored) | Native binary builds cleanly |
| WebAssembly + JS bundle size | 516 KB total (`502 KB` / `513,557 B` `.wasm` + `14 KB` / `14,338 B` `.js`, `190 KB` / `194,247 B` tar.gz) | 3.52 MB Rapier 0.21 WASM+JS (6.8x smaller; 30-fn C ABI/WASM core vs full native Clack library) |
