# 3D Physics Engines, Clack3D 0.2.0 (January 1, 2027)

Clack3D 0.2.0 (MIT, pure Clack `#![forbid(unsafe_code)]`, zero external runtime dependencies) against stock upstream C17 Box3D (`erincatto/box3d`, Release, 4-wide NEON SIMD) across 7 1:1-matched 3D rigid-body scenes at 1, 6, and 12 threads, plus apples-to-apples WebAssembly + JS bundle size against Rapier 0.21, on one Apple M5 Max (18 cores: 6 Super + 12 Performance, 36 GB RAM, macOS 27.0.1 — macOS (Apple Silicon)).

[Results](summary.md) · [Raw rows](rows.jsonl) · [Structured summary](summary.json)

## Method

- **Hardware and toolchain:** Apple M5 Max (18 cores: 6 Super + 12 Performance), 36 GB RAM, macOS 27.0.1 — macOS (Apple Silicon) (`macos-arm64`). Stock Clack (`--release`, `-O3 -fno-math-errno`, default `-ffp-contract=off`) vs stock upstream C17 Box3D (`erincatto/box3d`, Release, AppleClang 21.0.0 `-O3 -DNDEBUG -ffp-contract=off`, 4-wide NEON SIMD).
- **Simulation settings:** Interleaved back-to-back per scene across the 1:1-matched 7-scene suite at fixed 60 Hz (`dt = 1/60 s`), 4 substeps per step. Reported wall-clock time is the minimum milliseconds across 3 repeats per `(engine, scene, threads)` cell.
- **Stock baselines:** Upstream `erincatto/box3d` built stock in Release mode with default 4-wide NEON SIMD and upstream scene definitions (no forks, patches, or solver tuning). Box3D also supports multithreaded determinism via `DeterminismTest`. Rapier 0.21 WASM+JS bundle size (`3.52 MB`) is the published stock build compared apples-to-apples against Clack3D 0.2.0 `make wasm` (`513,557 B` / `502 KB` `clack3d.wasm` + `14,338 B` / `14 KB` `clack3d.js` = `527,895 B` / `516 KB` total, `194,247 B` / `190 KB` tar.gz; **6.8x smaller**). Clack3D's C ABI / WebAssembly surface exposes 30 core functions (box, sphere, capsule shapes; spherical, revolute, distance joints), while the full game suite lives in the native Clack library.
- **Determinism, proofs, and tests:** Clack3D computes a 64-bit full-world state hash at the end of every scene and verifies `hash(1T) == hash(6T) == hash(12T)` across all 7/7 scenes. `make test` passes 27/27, `make verify` exits 0 with `390 proved` and `0` unsafe, `clack3d verify` passes both `stack_10` (`top_y = 9.4832`, expected ~9.50, `slept = true [PASS]`) and `mesh_drop_int` (`min_y = -0.4416`, `below_terrain = 0 [PASS]`), and Castles of Sand passes 293/293 unit tests (1 ignored) with a clean native build.
- **Artifact sizes (macOS Apple Silicon):** Native CLI `build/clack3d` `851,200 B` (`831 KB`), shared lib `build/libclack3d.dylib` `1,010,640 B` (`987 KB`), static lib `build/libclack3d.a` `2,907,416 B` (`2.77 MB`), `clack3d-0.2.0-macos-arm64.tar.gz` `2,021,934 B` (`1.93 MB`).

## Reproduce

```sh
cd /path/to/clack3d
make build
make test
make verify
./build/clack3d verify
./build/clack3d bench --bench all --workers 1 --repeats 3
./build/clack3d bench --bench all --workers 6 --repeats 3
./build/clack3d bench --bench all --workers 12 --repeats 3
make wasm && ls -lh build/wasm/clack3d.wasm build/wasm/clack3d.js
```
