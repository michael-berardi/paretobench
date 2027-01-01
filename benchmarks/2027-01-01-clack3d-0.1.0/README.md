# 3D Physics Engines, Clack3D 0.1.1 (January 1, 2027)

Clack3D 0.1.1 (`#![forbid(unsafe_code)]`, pure Clack, 4-wide F4 NEON SIMD) against stock C17 Box3D (`erincatto/box3d`, Release, NEON SIMD width 4) across 7 1:1-matched 3D rigid-body scenes at 1, 6, and 12 threads, plus apples-to-apples WebAssembly + JS bundle size against Rapier 0.21, on one Apple M5 Max (18 cores: 6 Super + 12 Performance, 36 GB unified memory, macOS 27.0.1 Apple Silicon).

[Results](summary.md) · [Raw rows](rows.jsonl) · [Structured summary](summary.json)

## Method

- **Hardware and toolchain:** Apple M5 Max (18 cores: 6 Super + 12 Performance), 36 GB unified memory, macOS 27.0.1 Apple Silicon (`macos-arm64`), AppleClang 21.0.0.
- **Simulation settings:** Back-to-back 1:1-matched 7-scene suite at fixed 60 Hz (`dt = 1/60 s`), 4 substeps per step, gravity `(0, -10, 0)`. Scene parity includes `sleep` (`sleep threshold = 1.0`), `mesh_drop` (`±0.5 m` wave terrain, 0 tunneling), `buoyancy` (sleep OFF, `hw = 30`, sloshing water plane `density = 2.0`, `drag = 4.0 / 4.0`, 5 shape classes: sphere/capsule/box/cylinder/4 convex rocks), and `convex_pile` (32-point hull, `amp = 2.0`). Reported wall-clock time is the minimum milliseconds across 2 repeats per `(engine, scene, threads)` cell.
- **Stock baselines:** Upstream `erincatto/box3d` built stock in Release mode with default NEON SIMD width 4 and upstream scene definitions (no forks, patches, or solver tuning). Note that Box3D supports multithreaded determinism via `DeterminismTest`. Rapier 0.21 WASM+JS bundle size (`3.52 MB`) is the published stock build compared apples-to-apples against Clack3D 0.1.1 `make wasm` (`357,290 B` `clack3d.wasm` + `14,338 B` `clack3d.js` = `371,628 B` / `372 KB` total, `138 KB` gzipped tar.gz; **9.5x smaller**). Clack3D's C ABI / WebAssembly surface currently exposes 30 functions covering box, sphere, and capsule shapes and 3 joint types (spherical, revolute, distance), while the full native Clack library adds all 14 joint types, character controller, vehicle controller, ragdoll builder, 3D Voronoi fracture + support graph, XPBD soft ropes/cloth, live HeightField craters, and deterministic snapshots.
- **Determinism and physical checks:** Clack3D computes a 64-bit state hash over all body positions, orientations, linear velocities, and angular velocities at the end of every scene and verifies `hash(1T) == hash(6T) == hash(12T)` across all 7/7 scenes. Physical validation (`clack3d verify`) checks both `stack_10` (`top_y = 9.4832`, 1.68 mm/box compression, `slept = true [PASS]`) and `mesh_drop_int` (`min_y = -0.4398`, `below_terrain = 0 [PASS]`, 0 of 10,000 spinning boxes tunneling through the `±0.5 m` wave terrain).
- **Contact count note:** Clack3D reports active contact manifolds on the final step; Box3D reports total contact pairs/points including resting manifold slots on mesh and convex-hull scenes. Both engines step the identical body and joint counts for the identical step counts.

## Reproduce

```sh
cd /path/to/clack3d
make build
./build/clack3d verify
./build/clack3d bench --bench all --workers 1 --repeats 2
./build/clack3d bench --bench all --workers 6 --repeats 2
./build/clack3d bench --bench all --workers 12 --repeats 2
make wasm && ls -lh build/wasm/clack3d.wasm build/wasm/clack3d.js
```
