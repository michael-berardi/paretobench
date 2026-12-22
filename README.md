# ParetoBench

[![Latest release](https://img.shields.io/github/v/release/michael-berardi/paretobench?style=flat-square&label=release)](https://github.com/michael-berardi/paretobench/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-macOS%20%C2%B7%20Linux%20%C2%B7%20Windows-555?style=flat-square)](#install)
[![Adapters](https://img.shields.io/badge/adapters-9-3178C6?style=flat-square)](#published-results-and-task-sets)

**Measure which coding-agent harness or model gets the job done for less — with hidden checkers and paired statistics.**

[Headline results](#headline-results) · [Install](#install) · [First use](#first-use) · [Published results](#published-results-and-task-sets) · [Privacy](#privacy)

Compare coding-agent harnesses on one model, or models under one harness. For people
choosing a coding-agent setup, it measures correctness, cost and time on the same tasks,
with hidden deterministic checkers and fresh fixtures. Reports include paired bootstrap
intervals and Pareto frontiers for correctness versus cost and time.

Python 3.11+. No runtime dependencies. By [Pareto Cybernetics](https://paretocybernetics.com).

## Headline results

Claude Sonnet 5.5 subscription, short set, three repeats (2026-12-22). Cost is list-price estimation, not
subscription billing; ratios compare with Claude Code, and below 1.00 is cheaper or faster. The computer was busy with other
work, so read the times as rough.

| Harness | Correct | Cost per run | Median time | Cost vs Claude Code (95%) | Time vs Claude Code (95%) | Cheaper in |
|---|---|---|---|---|---|---|
| Claude Code 2.1.354 | 60/60 | $0.0213 | 18.1 s | 1.00 | 1.00 | - |
| Gauss 2.1.24 | 60/60 | $0.0088 | 15.4 s | 0.41 (0.38 to 0.44) | 0.82 (0.68 to 0.96) | 60/60 |
| Steak Pi 0.54.4 | 60/60 | $0.0146 | 64.2 s | 0.68 (0.61 to 0.76) | 3.77 (3.07 to 4.62) | 53/60 |

- Every arm solved every task: this compares cost and time, not harder-task ability.
- **On Claude Haiku 5.5** Gauss cost 0.42 (0.34 to 0.52) and Steak Pi 0.50 (0.43 to 0.59) times as much as Claude Code.
- **DeepSeek V4.1 Flash, against stock DeepSeek Harness:** Gauss cost 0.53 (0.41 to 0.67), Steak Pi 0.72 (0.60 to 0.86), Steak DSH
  0.76 (0.65 to 0.87) and stock Pi 0.82 (0.72 to 0.95). Gauss 2.1.21 cost 1.78 the same morning; side by side, 2.1.24
  costs 0.37 (0.30 to 0.46) times as much as 2.1.21.
- **Corrected in 0.9.3:** 0.9.2 charged Sonnet cache writes at the five-minute price, while every harness on a Claude login writes the
  one-hour cache, at twice the input price. All Sonnet costs were too low; they are measured again here at the right price.

All three runs: [Full results and limitations](docs/RESULTS.md) and the
[live benchmarks page](https://paretocybernetics.com/benchmarks/).

If these measurements informed your harness or model choice, starring the repo helps other engineers find reproducible benchmarks. Rough edges → [open an issue](https://github.com/michael-berardi/paretobench/issues).

## Install

macOS and Linux:

```sh
curl -fsSL https://github.com/michael-berardi/paretobench/releases/latest/download/install.sh | sh
```

Windows (PowerShell 5.1 or 7):

```powershell
irm https://github.com/michael-berardi/paretobench/releases/latest/download/install.ps1 | iex
```

Requires Python 3.11+. Downloads the bundle and verifies its SHA-256, installs `paretobench`
and `pb` in `~/.local/bin` (Windows: `%LOCALAPPDATA%\ParetoBench\bin`), and seeds
`~/.config/paretobench/models.json` if absent. Edit that config before benchmarking.
The bundle lives in `~/.paretobench/app` (Windows: `%LOCALAPPDATA%\ParetoBench\app`).
No sudo or venv. Update with `paretobench update` or by re-running the installer; your
config is kept. To uninstall, remove the bundle, shims, `~/.config/paretobench` and the
update cache ([paths](docs/updates.md#files-and-uninstall)). [Installer details and overrides](scripts/install.sh).

### From source

From a checkout, `./pb` needs no install. `pip install .` installs the console script only;
set `PARETOBENCH_TASKS` to the checkout’s `tasks/` directory to use its task sets.

## Updates

Interactive commands print a short notice on stderr when a newer release exists. Run
`paretobench update` to install it, `paretobench update --skip` to hide that version, or
`paretobench update --auto on` to install future updates automatically (off by default).
Details, `--check` exit codes and rollback: [docs/updates.md](docs/updates.md).

## First use

After installing, run the offline checks. They do not call a model:

```sh
paretobench validate
paretobench selftest
paretobench selftest --task-set long-v1
```

From a fresh checkout, use `./pb` instead of `paretobench`. Validate the example config with
`PARETOBENCH_CONFIG=configs/models.example.json ./pb validate`; no local config is seeded
until you run the installer.

Edit the seeded models config with your routes and rates, install the harnesses you want
to compare, then run `paretobench doctor`. Benchmark commands below **call models and may
incur charges**; replace the example model keys with keys from your config:

```sh
paretobench harness --model example-paid --harnesses pi,steak-pi --reps 3 --par 2 --out runs/run1
paretobench report runs/run1 --md
paretobench model --harness steak-pi --models example-flat,example-paid --reps 3 --par 2 --out runs/run2
paretobench report runs/run2 --md
```

## Review bench

`paretobench review` measures a different question: does a reviewer invent bugs in a
correct change, and does it still find the real bug in a broken one? The `review-v1`
task set has 33 small changes in Python, JavaScript and Go. Every arm gets the same
neutral prompt, read-only file tools and a fresh random workspace. The reply must
end with `VERDICT: clean` or `VERDICT: bug <path>:<line>`; the answer file is never
shown to the reviewer. Each case runs three times by default.

```sh
paretobench review --validate
paretobench review --dry-run                 # offline grading of recorded replies
paretobench review --model example-flat --harness pi --reps 3 --par 2 --out runs/review
paretobench review --report runs/review      # re-grade and print the table
```

Use `--model-id provider/model` instead of `--model KEY` to try a model without a
config entry; that arm reports tokens, not dollars. The table gives false-alarm rate,
hit rate, no-verdict, wrong location, flips and usage per arm. With exactly two arms
it also states the two-sided rule: fewer false alarms **and** a hit rate not lower.
Fewer than three runs per case is labelled `noise`. Corpus attribution and the cases
corrected from the source corpus are in `tasks/review-v1/README.md`.

## Published results and task sets

[Published tables and limitations](docs/RESULTS.md) link to the unchanged raw rows and
summaries in [benchmarks/](benchmarks). These are historical runs, not current rankings.
`report DIR` writes `summary.json` and `summary.md` into DIR; copy published rows to a
scratch directory before generating a new report.

- `short` (default): 20 small Python tasks, mainly measuring overhead and reliability.
- `long-v1`: eleven multi-step tasks on a seeded multi-package Python fixture. Select with
  `--task-set long-v1` on `harness`, `model`, `validate` or `selftest`. Default hard budgets
  are 30 minutes per task, 60 for L6. The pilot passed every task in every arm, so it did
  not establish quality discrimination. Later exploratory long-set results are published;
  they do not establish that the admission gate passed.

Nine adapters: `pi`, `steak-pi`, `claude-code`, `dsh`, `steak-dsh`, `codex`,
`steak-pi-lean`, `steak-dsh-long`, `gauss`. A model's `harnesses` list controls availability.
Subscription Codex needs a bridge you supply; none is shipped. Exact commands, adapter
requirements, task definitions and statistical limits are in [the methodology](docs/METHODOLOGY.md).

## Configuration

No machine-specific path or secret lives in this repo.

- `configs/models.example.json` documents the models schema with placeholder routes.
- The real file is `$PARETOBENCH_CONFIG` or `~/.config/paretobench/models.json`: per model, a `harnesses`
  list, per-harness settings (`pi` model args, optional `steak_pi_extra`, `claude` args, a `dsh` route,
  `key.auth`/`key.env`) and one `rates` table applied to every harness.
- Executables come from env with PATH defaults: `PB_PI_BIN`, `PB_DSH_BIN`, `PB_CLAUDE_BIN`, `PB_CODEX_BIN`, `PB_GAUSS_BIN`,
  `PB_CODEX_BRIDGE` (only for the codex arm on a Claude Code subscription model: a bridge script you supply, see
  docs/METHODOLOGY.md; unset stops that arm with `codex-bridge-unset`),
  `PB_STEAK_PI_PACKAGE` (the Steak Pi package dir), `PB_STEAK_DSH_PATCH` (the bundle's cordis.patch.yml),
  `PB_PI_AGENT_DIR` (where auth.json/models.json are read; default `~/.pi/agent`).
- `~/.config/paretobench/env` (KEY=VALUE lines) is loaded by the CLI when present, so machine paths stay
  out of the repo and out of your shell history.

- **Local models.** A model entry may carry `"serve": {"start": [argv], "stop": [argv], "timeout": seconds}`: the
  runner runs `start` (bounded by `timeout`, default 600 s) before that model's rows and `stop` after them, and also on
  a failed start, Ctrl-C or SIGTERM. Hosted models run first; then each served model runs as one block (every harness
  on it shares the server and interleaves inside the block), since one machine holds one model server at a time. A
  failed start or stop ends the run with `serve-failed` and the command's last output; two or more served models need a
  `stop` each (`serve-stop-missing`). Served rows carry `"served": true`. With Steak Pi's local manager the commands
  are `steak-pi local start <id>` and `steak-pi local stop`; point the entry's `pi` args at `local/<id>` and set every
  rate to 0.

Keys are read from the Pi agent auth store at run time, passed only via the child environment, never
printed, stored or put on a command line, and scrubbed from raw logs (`PB_LOG_DIR`).

## What a run does

Fresh fixture per run. Private per-process work dir removed on exit. Hard timeout that kills the whole
child process group. Balanced entry order per (rep, task). One warm-up per lane; an arm whose every
warm-up fails aborts with a named error. Resume from existing rows. Rate-limit retries (30 s then 90 s,
at most 2). Failures stay in the sample as incorrect runs. See [docs/METHODOLOGY.md](docs/METHODOLOGY.md)
for the full method, the exact commands per harness, the statistics and the limits.

## Privacy

No telemetry, accounts or identifiers. Benchmarks talk only to the models you configure.
Once a day, an interactive command makes one anonymous request for the latest release on
GitHub; turn it off with `PARETOBENCH_NO_UPDATE_CHECK=1`. Details: [PRIVACY.md](PRIVACY.md).

## Tests

```sh
python3 -m unittest discover -s tests
```

Covers the statistics (bootstrap determinism, Wilson, sign test, frontier, verdict rule, pass@k, timeouts, per-repeat
correct), the long set (deterministic generator, every reference passes, every untouched fixture fails, a runner run
through scripted agents), the review bench (corpus and patch validation, verdict extraction, report math, the offline
dry run and a scripted live run with resume and a process-group timeout), legacy row
import, task-set mixing refusal, config validation, command construction for all nine harnesses with
fake executables (keys never in argv), resume, stop cleanup with a fake slow harness, and the update
check, notice and verified install against a fake release (no network).

## License

MIT, Pareto Cybernetics. See [LICENSE](LICENSE).

---

**Works well with** [Gauss](https://github.com/michael-berardi/gauss) (minimal harness) · [Steak Pi](https://github.com/michael-berardi/steak-pi) (Pi plugin) · [Steak DSH](https://github.com/michael-berardi/steak-dsh) (DeepSeek Harness plugin) · [All projects →](https://github.com/michael-berardi)

Part of [Pareto Cybernetics](https://paretocybernetics.com/benchmarks/): free, private, open-source tools for working with AI agents.
