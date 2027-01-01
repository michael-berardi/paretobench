# 3D Physics Engines, Clack3D 0.1.0 (January 1, 2027)

Clack3D 0.1.0 (`#![forbid(unsafe_code)]`, pure Clack, 4-wide F4 NEON SIMD) against stock C17 Box3D (`erincatto/box3d`, Release, NEON SIMD width 4) across 7 identical 3D rigid-body scenes at 1, 6, and 12 threads, plus WebAssembly bundle size against Rapier 0.21, on one Apple M5 Max (18 cores: 6P + 12E, 36 GB unified memory, macOS 27.0.1 Apple Silicon).

[Results](summary.md) · [Raw rows](rows.jsonl) · [Structured summary](summary.json)

## Method

- **Hardware and toolchain:** Apple M5 Max (18 cores: 6 performance + 12 efficiency), 36 GB unified memory, macOS 27.0.1 (`macos-arm64`), AppleClang 21.0.0.
- **Simulation settings:** Identical 7-scene suite at fixed 60 Hz (`dt = 1/60 s`), 4 substeps per step, gravity `(0, -10, 0)`. Reported wall-clock time is the minimum milliseconds across 2 repeats per `(engine, scene, threads)` cell.
- **Stock baselines:** Upstream `erincatto/box3d` built stock in Release mode with default NEON SIMD width 4 and upstream scene definitions (no forks, patches, or solver tuning). Rapier 0.21 WASM+JS bundle size (3.52 MB) is the published stock build compared against Clack3D 0.1.0 `make wasm` (347 KB).
- **Determinism and physical checks:** Clack3D computes a 64-bit state hash over all body positions, orientations, linear velocities, and angular velocities at the end of every scene and verifies `hash(1T) == hash(6T) == hash(12T)`. Physical stability is checked on a 10-box vertical stack (`stack_10`: `top_y = 9.4832`, 1.68 mm/box compression, `slept = true`).
- **Contact count note:** Clack3D reports active contact manifolds on the final step; Box3D reports total contact pairs/points including resting manifold slots on mesh and convex-hull scenes. Both engines step the identical body and joint counts for the identical step counts.

## Reproduce

```sh
cd /path/to/clack3d
make build
./build/clack3d verify
./build/clack3d bench --bench all --workers 1 --repeats 2
./build/clack3d bench --bench all --workers 6 --repeats 2
./build/clack3d bench --bench all --workers 12 --repeats 2
make wasm && ls -lh build/wasm/clack3d.wasm
```
