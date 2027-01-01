# Published results

One folder per dated run, for example `2026-12-23-harness-sonnet-short/`. Each folder holds the raw rows
(`rows.jsonl`, or the imported legacy file) plus `summary.json` and `summary.md` written by
`paretobench report`.

Every row carries `task_set`, `pb_version`, `harness_version` and a timestamp, so results from different
task sets or versions are never mixed. Rows without a task-set hash are the legacy steak-dsh set
(`legacy-steak-dsh-bench`).

Do not edit published rows. A changed task set starts a new series in a new folder.

The [local inference panel](2026-12-27-jet-0.4.0/) is a separate series: its streaming timings use the included `summarize.py`, not the coding-agent report format.
The [3D physics engines series](2027-01-01-clack3d-0.2.0/) is a separate series comparing Clack3D 0.2.0 against stock C17 Box3D and Rapier 0.21 WASM on macOS (Apple Silicon).
