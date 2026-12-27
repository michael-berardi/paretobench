# Changelog

## 0.10.1 - 2026-12-27

- **Archived local inference series for Jet 0.2.0 (`benchmarks/2026-12-27-jet-0.2.0/`).** Adds a repeatable local throughput panel (`panel.py`, `summarize.py`, `rows.jsonl`, `summary.json`, `summary.md`) on Apple M5 Max with pinned stock controls (`baselines.json`) for Splash 1.9.0 and llama.cpp 1.2.0, linked from `benchmarks/README.md` and `docs/RESULTS.md`.
- **Docs.** Refreshed `README.md` to lead with verified results, and added a note in `docs/RESULTS.md` explaining why a paired ratio can differ from the quotient of averages when one run reports no usage.

## 0.10.0 - 2026-12-23

- **New: a hard task set.** `--task-set hard-v1` has 15 tasks, each aimed at one part of an agent that real work depends on: hanging programs,
  long silent builds, background services, terminal programs, 40 MB of output, odd encodings, long specifications, git history and merges,
  rules hidden in data, long reading. Every current agent solves all of the short set, so that set could compare cost and time only.
- **First hard results.** On Claude Sonnet 5.6 Claude Code solved 30 of 30, Gauss 2.1.31 29 of 30 and Steak Pi 0.54.7 30 of 30; on Claude Haiku 5.5 Claude Code 29 of 30,
  Gauss 26 of 30 and Steak Pi 0.54.8 26 of 30. The set led to fixes in Gauss 2.1.31 and Steak Pi 0.54.8 and 0.54.9.
- **Fixed: the intervals were too narrow.** Repeats of one task were counted as independent evidence. The report now resamples whole tasks, and the
  test for correctness has one unit per task. The price and time ratios themselves do not change.
- **Fixed: some Steak Pi runs were counted too low.** When its finish guard makes the agent go on, one process holds two agent runs, and only the last
  was counted. Every reply counts now. The short runs on both Claude models were made again.
- **A failed run is not a free run.** A run ended by the time limit keeps the usage known until then. When a harness tells nothing, the report says so
  and leaves the pair out of the ratios of cost and tokens; until now such a run cost $0.
- **The report says why runs failed** (wrong result, error of the harness, time limit) and on which tasks the entries differ. When there
  are none, it says that the run shows nothing about ability.
- **Paid models need a cap.** A model charged per token starts only with `--max-dollars`, and the run stops there. Logins and flat plans need none.
- **New arm: `agy`,** Google's Antigravity CLI, for Gemini models on a Google login, with a private home folder; Gauss can use the same login.
- **Turns and tool calls are comparable.** Claude Code's tool calls are counted, and those of Gauss 2.1.31 and newer. Older Gauss rows leave
  turns empty instead of saying 1.
- **Agents cannot end each other.** No task of the hard set runs twice at the same time: an agent that cleaned up with `pkill -f server.py` ended two
  others whose command line held the same task.
- **Nothing an agent started outlives its run.** A shell command has a process group of its own, so a hung one kept running after the time limit had
  ended its agent, and took processor time from the runs after it. The whole process tree now ends.
- **An agent cannot see the bench.** Variables that name ParetoBench's folders and settings are removed from its environment.
- A Claude Code run that ends in an error is counted as an error, not as a wrong answer.

## 0.9.5 - 2026-12-23

- **Fresh published runs on Claude Sonnet 5.6,** Claude Haiku 5.5 and DeepSeek V4.1 Flash with Gauss 2.1.27, Steak Pi 0.54.7, Claude Code 2.1.357, stock
  Pi 1.11.0 and stock DeepSeek Harness 0.3.0-rc.4. Against Claude Code, Gauss cost 0.48 (0.40 to 0.57) times as much on Sonnet 5.6 and
  0.40 (0.35 to 0.44) on Haiku 5.5, Steak Pi 0.58 (0.47 to 0.73) and 0.51 (0.41 to 0.60). Against stock DeepSeek Harness on
  DeepSeek V4.1 Flash, Gauss cost 0.42 (0.35 to 0.50) times as much.
- On Sonnet 5.6 the median run takes 6.4 s in Claude Code, 4.9 s in Gauss and 8.8 s in Steak Pi.
- The runs on Claude Sonnet 5.5, which is retired here, stay in the `v0.9.4` tag.

## 0.9.4 - 2026-12-22

- **Fresh published runs** on Claude Sonnet 5.5, Claude Haiku 5.5 and DeepSeek V4.1 Flash with Gauss 2.1.26, Steak Pi 0.54.5 and Claude Code 2.1.356.
  Against Claude Code, Gauss cost 0.39 (0.36 to 0.42) times as much on Sonnet 5.5 and 0.39 (0.34 to 0.44) on Haiku 5.5, Steak Pi 0.56 (0.49 to 0.63) and
  0.48 (0.42 to 0.55). Against stock DeepSeek Harness on DeepSeek V4.1 Flash, Gauss cost 0.44 (0.37 to 0.51) times as much.
- **Better times.** The earlier runs of this day shared the Mac with heavy work, which probably slowed Steak Pi most. On a quieter Mac all harnesses are
  much closer: on Sonnet 5.5 the median run takes 6.8 s in Claude Code, 6.9 s in Gauss and 9.8 s in Steak Pi.

## 0.9.3 - 2026-12-22

- **Fixed: cache writes on Claude Sonnet 5.5 were charged at the wrong price.** Every harness on a Claude login writes the one-hour cache,
  which costs twice the input price; the 0.9.2 runs were priced at the five-minute rate, so every Sonnet cost was too low. Rows now
  record one-hour writes (`cw1h`), and `paretobench report` stops with `cache-rate-too-low` when the configured price does not fit them.
- **Fresh published runs** on Claude Sonnet 5.5, Claude Haiku 5.5 and DeepSeek V4.1 Flash with Gauss 2.1.24 and Steak Pi 0.54.4. On Sonnet 5.5
  Gauss cost 0.41 (0.38 to 0.44) and Steak Pi 0.68 (0.61 to 0.76) times as much as Claude Code; on Haiku 5.5 0.42 (0.34 to 0.52) and 0.50 (0.43 to 0.59).
- **No published file names the folder of the machine it ran on.** Three summaries did; a test now checks every published file.

## 0.9.2 - 2026-12-22

- **Fixed: the Claude Code and Gauss arms were not stock.** Both loaded the operator's own `CLAUDE.md` files, and Gauss on a Claude login
  also the hooks and plugins. Both now run without them (`CLAUDE_CODE_DISABLE_CLAUDE_MDS=1` and `--setting-sources ""`; Gauss
  through a two-line wrapper around the same program). A Gauss model on a Claude login now needs `claude` on PATH or
  `PB_CLAUDE_BIN`, and stops with `claude-bin-missing` without it. Tests added.
- **Corrected claim.** 0.9.1 said Gauss costs 1.87x as much as Claude Code on Sonnet 5.5 and 1.56x on Haiku 5.5. Measured stock, Gauss
  2.1.21 costs 0.51 (0.45 to 0.57) and 0.69 (0.60 to 0.78) times as much.
- **Fresh published runs (2026-12-22)** on Claude Sonnet 5.5, Claude Haiku 5.5 and DeepSeek V4.1 Flash with Gauss 2.1.21. Every
  earlier run with a Claude Code arm is removed from the repository, because it had the same fault.

## 0.9.1 - 2026-12-21

- **The `gauss` adapter runs Gauss 2.x.** Gauss 2.x dropped `--mode json` and `--bare`, so the adapter now passes `--json`
  and `--no-session` and reads the single JSON result. A non-zero exit, a `stopReason` of `error` or output with no result
  is a named harness failure. Older Gauss releases that need `--mode json` are no longer supported. Tests added.
- **Fresh published runs (2026-12-21)** on Claude Sonnet 5.5, Claude Haiku 5.5 and DeepSeek V4.1 Flash with Claude Code
  2.1.354, Gauss 2.1.19, Steak Pi 0.54.3, Steak DSH 0.25.0, Pi 1.0.4 and DeepSeek Harness 0.2.2-rc.1. README and
  `docs/RESULTS.md` now lead with them; the 2026-12-11 runs are superseded and kept as an archive.
- **Corrected claims.** On a Claude login Gauss now costs more than Claude Code (1.87x on Sonnet 5.5, 1.56x on Haiku 5.5),
  not less. Steak DSH shows no clear cost difference from stock DeepSeek Harness (0.88, 0.70 to 1.06).

## 0.9.0 - 2026-12-11

- **New `gauss` harness adapter.** Runs Gauss (`gauss-harness`) with `--bare`, `--mode json` and `--no-session`, parses its
  pi-json event stream like Pi, and takes its model arguments from a `gauss` list in the models file. Set `PB_GAUSS_BIN`
  or put `gauss` on PATH. Adapters that only sometimes need the model's key (Gauss, when the args carry `--api-key-env`)
  can now declare `needs_key` as a function. Tests added.
- **Fresh published runs (2026-12-11)** on Claude Sonnet 5.5, Claude Haiku 5.5 and DeepSeek V4.1 Flash with Claude Code
  2.1.345, Gauss 0.4.2, Steak Pi 0.50.2, Steak DSH 0.22.0, Pi 1.0.4 and DeepSeek Harness 0.2.2-rc.1. README and
  `docs/RESULTS.md` now lead with them; the 2026-11-14 run is kept as an archive.
- **Removed runs on a retired model.** `2026-11-11-steak-dsh-launch` and `2026-11-11-model-steak-pi` (both include Qwen 4
  Max, which is no longer served) are deleted from the repository; no result is published for a retired model.

## 0.8.2 - 2026-12-04

- **Relative Steak Pi package paths now resolve.** When Pi's `settings.json` lists the Steak Pi
  package as a path relative to the Pi agent directory (for example
  `../../.local/share/steak-pi/releases/.../package`), the `steak-pi` arm now resolves it against
  that agent directory instead of failing with `steak-pi-package-missing`. One new test.

## 0.8.1 - 2026-11-26

- **Privacy hardening.** Every child process started by a bench, a review, a local model server or a
  harness version check now gets `DO_NOT_TRACK=1` and `HF_HUB_DISABLE_TELEMETRY=1`; the DSH arms keep
  `DSH_TELEMETRY_MODE=DISABLED`. Both installers set the same off switches, create private config
  files (0600, config directories 0700 on Unix; current-user ACLs on Windows), and keep `umask 077`
  on Unix. No telemetry or analytics code is present.
- Result directories created by a run are 0700, and rows, summaries and raw logs are 0600. Raw logs
  under `PB_LOG_DIR` can be bounded with `PB_LOG_KEEP=<n>` (keep the newest n `.jsonl` files).
  Per-lane agent and harness homes are private as well.
- `PRIVACY.md` documents these defaults. Added
  offline regression tests for forbidden telemetry imports/endpoints, socket-free offline commands,
  telemetry-off child environments and private file permissions.

## 0.8.0 - 2026-11-26

- **Update notices and `paretobench update`.** Once a day, an interactive command makes one
  anonymous GitHub release check in the background and, when a newer stable release exists,
  prints a two-line notice on stderr after the command (never in `--json` output or results
  files; off in CI, agent shells, non-terminals and with `PARETOBENCH_NO_UPDATE_CHECK=1`).
  `update` installs it; `--check` exits 0/10/1, `--skip` hides a version, `--auto on|off|status`
  turns on automatic installs (off by default), `--rollback` restores the previous bundle.
- **Verified installs.** Installer bundles are checked against the release's `SHA256SUMS`
  before unpacking and started once before the swap; one `app.previous` is kept until the new
  version has run a command (seven days at most). uv tool, pipx and pip installs run their
  package manager pinned to the GitHub release tag. Details in `docs/updates.md` and `PRIVACY.md`.

## 0.7.0 - 2026-11-20

- **New bench: `paretobench review` with task set `review-v1`.** It measures whether a
  reviewer invents bugs on correct changes (false alarms) and still finds real bugs on
  broken changes (hits). The 33-case corpus is adapted from oh-my-hermes' MIT-licensed
  review-false-alarms corpus; attribution, the three corrected cases and the re-check
  of the other traps are in `tasks/review-v1/README.md`. Two traps were mislabelled:
  `trap-lock-held-by-caller` now clears `_total` in `reset()`, and
  `trap-lazy-open-closed-by-exit` now refuses writes after `close()` instead of
  reopening and truncating the file. The float trap now records the caller's quota
  bound that makes its equality exact.
- The command grades a neutral one-shot review through `pi`, `steak-pi` or
  `claude-code` with read-only tools, random workspace names, process-group timeouts,
  resume from rows and scrubbed logs. `--reps` defaults to 3; `--model-id` runs a model
  named on the command line with no config entry. The report gives per-arm false-alarm
  and hit rates, no-verdict and wrong-location counts, flips and usage, plus the
  two-sided win rule (`noise` when any case has fewer than three runs).
- Offline `review --validate`, `review --dry-run` and `selftest --task-set review-v1`,
  with a shipped recorded-verdicts fixture. Corpus validation checks every patch
  against its context and every control's bug location. Twenty offline tests.

## 0.6.2 - 2026-11-20

- **Local models run in Pi-family lanes.** Each lane's private agent dir now links the operator's `local/` folder (Steak
  Pi local model profiles, holds and server leases), so a `local/<id>` model is no longer refused as an unknown model
  in every warm-up. Two tests.

## 0.6.1 - 2026-11-20

- **The Steak Pi arm no longer breaks when its pinned release is pruned.** `PB_STEAK_PI_PACKAGE` pointing at a release
  directory that no longer exists (Steak Pi keeps only recent releases) now falls back to the Steak Pi package the
  operator's own Pi loads (`packages` in the Pi agent dir's `settings.json`), instead of failing every run with
  `steak-pi-package-missing`. A pin that exists still wins; nothing usable is still that named error. Four tests.

## 0.6.0 - 2026-11-19

- **Local models.** A model entry can carry a `serve` block (`start`, optional `stop`, and a `timeout` for `start`) that
  brings a local model server up before that model's rows and down after them, and on a failed start, Ctrl-C or
  SIGTERM. Hosted models run first; each served model then runs as one block (its harnesses interleave inside it, task
  order alternates between repeats, block order alternates between runs), one server at a time. A failed start or stop
  ends the run with `serve-failed` naming the command's output; two or more served models need a `stop` each
  (`serve-stop-missing`). Served rows carry `"served": true`, and METHODOLOGY says what block order does to time
  comparisons. Nine tests.

## 0.5.1 - 2026-11-15

- Fixed an overflow in the exact paired sign test for large discordant samples.
  Integer division now avoids converting the binomial sum to a float before scaling.
- Moved historical results into `docs/RESULTS.md` without changing their numbers.
  The README now starts with installation and offline checks, and distinguishes
  exploratory long-set results from passing the admission gate.

## 0.5.0 - 2026-11-14

- Models on a Claude Code subscription (`dsh.provider` `claude-code`, no `route`, no `key`) can run the `steak-dsh`
  and `codex` arms. Stock `dsh` is refused on them with `harness-unavailable-for-model`. The runner injects no key
  for such a model.
- The `codex` arm on a subscription model needs a bridge you supply: set `PB_CODEX_BRIDGE` to its script. ParetoBench
  ships none. Unset stops the arm with `codex-bridge-unset`; a path that is not a file stops it with
  `codex-bridge-missing`; no `node` stops it with `node-missing`. The contract is in `docs/METHODOLOGY.md`.
- Fixed the `codex` arm's accounting: Codex counts cache writes inside `input_tokens`, and only the reads were
  subtracted, so cache writes were counted twice (once as uncached input). Rows from 0.4.2 and earlier with cache
  writes overstate uncached input.
- Published results: five harnesses on Claude Sonnet 5.5 through a subscription, short set, in
  `benchmarks/2026-11-14-harness-sonnet-short/`. 300 of 300 runs correct. Stock Pi and stock DeepSeek Harness were not
  run: neither can use a subscription route.

## 0.4.2 - 2026-11-12

- The `codex` arm sends the reasoning effort in the route's own wire spelling (its `reasoningEfforts` map, for example
  `off` as `none`). The route refused the unmapped word, so a model entry with reasoning off could not run this arm.
- Published results on three axes (correct, cost, time): five harnesses with no flags on the short set, the long set,
  and the long set with reasoning off, in `benchmarks/2026-11-12-triple-deepseek-*`.

## 0.4.1 - 2026-11-12

- A run killed at the hard timeout now keeps its raw event stream under `PB_LOG_DIR`, like every other run. It used to
  be dropped, which left a hang with no evidence: one such run in the results below could not be explained.
- Published results: all six harnesses on a second model, short set, in
  `benchmarks/2026-11-12-harness-haiku-openrouter-short/`, and three arms on the same model through a subscription in
  `benchmarks/2026-11-12-harness-haiku-short/`.

## 0.4.0 - 2026-11-12

- New harness arm `codex`: stock Codex CLI (`codex exec --json --skip-git-repo-check --ephemeral`), found with
  `PB_CODEX_BIN` or `codex` on PATH. Each lane gets a private `CODEX_HOME` with only a generated `config.toml` built
  from the model's existing `dsh` object and `key`, so no new config keys; the key is never written to disk or argv.
  Cached tokens are subtracted from Codex's `input_tokens`; turns are tools + 1, a lower bound, because Codex reports
  usage per user turn. Added to `HARNESS_NAMES`, the models-file validation, `pb doctor` and the docs (eight adapters).
- The runner injects a model's key when the adapter sets `needs_key = True` (dsh, steak-dsh, steak-dsh-long, codex)
  instead of by the family name `dsh`. Behaviour for existing arms is unchanged; the pi family still gets no key.
- `steak-pi-lean` now matches `steak-pi run --lean` since Steak Pi 0.28.5: `--exclude-tools
  ultraterm_subagents,ultraterm_hub,todo` and `STEAK_PI_WORK_RULES_BRIEF=1`. Rows from the earlier definition (0.3.x)
  are not the same arm.
- Published results: six harnesses on one model, short set and long set, in
  `benchmarks/2026-11-12-harness-deepseek-short/` and `benchmarks/2026-11-12-harness-deepseek-long-v1/`.

## 0.3.1 - 2026-11-12

- The `long-v1` pilot ran (five arms, one model, two repeats; outcome in `tasks-long/pilot/`, rows in `benchmarks/2026-11-12-long-v1-pilot-deepseek/`). Every arm
  passed every repeat of every task, so under admission rule 6 no task is admitted on that model, the long gate was not
  run and no long-set result is published.
- Fixed the L8 prompt: it asked for `<parsed entries>` where the checker and the reference expect the number of parsed
  entries. The `long-v1` hash changes from `b9348b7c3c551ad3` to `669740c30d0f28b8`. The short set is unchanged.
- Lean gate result published in `benchmarks/2026-11-12-lean-gate-deepseek/`: `steak-pi-lean` against `steak-pi` is
  "better" (60 of 60 correct on both, cost ratio 0.46, 95% interval 0.36 to 0.63), so the arm is kept. Against stock
  `pi` there is no clear difference (cost ratio 1.07, interval 0.83 to 1.34).

## 0.3.0 - 2026-11-12

- New task set `long-v1` in `tasks-long/`: eleven long, multi-step tasks (feature, bug hunt, refactor, read-only
  scouting, mutation-judged test writing, compaction stress, hard codegen, delegated wave, edit batch, tool-loop
  recovery, finish-guard trap) on a seeded generated repository (about 9,400 lines, 7 packages, a 2 MB log), with
  hidden deterministic checkers that run outside the agent's tree, a full-tree SHA comparison, scripted reference
  solutions with recorded tool-step counts and a per-task wall budget. Select with `--task-set long-v1`; the default
  short set and its hash are unchanged. The set is unpiloted: see the admission rule and gates in
  `docs/METHODOLOGY.md`.
- `pb selftest --task-set long-v1` covers the long set: every reference passes, every untouched fixture fails, obvious
  wrong solutions fail, step counts match `steps.json`, two generations with one seed are byte-identical.
- New harness arms `steak-pi-lean` (`steak-pi` with `--exclude-tools ultraterm_subagents,todo`) and `steak-dsh-long`
  (`steak-dsh` plus the bundle's `long.patch.yml`, named error when the bundle has none).
- Reports and summaries add pass@k, pass^k, timeouts and the correct rate per repeat (`stats.pass_at_k`,
  `stats.timeouts`, `stats.per_rep_correct`).
- `--timeout` now defaults to the task set's `budgets.json` (600 s for the short set, as before).

## 0.2.3 - 2026-11-11

- Windows installer fix. `install.ps1` 0.2.2 read the user PATH unexpanded but wrote it back as a plain string, so a
  stock entry such as `%USERPROFILE%\AppData\Local\Microsoft\WindowsApps` stopped expanding and new terminals could
  lose winget and the Store Python. The PATH is now written back with its original registry type, and the change is
  broadcast. This is fixed.
- `install.ps1` now runs inside one function that is called last, so piping it into `iex` no longer leaves
  `$ErrorActionPreference = 'Stop'` or its variables in your session.
- `install.sh` uses portable `grep -e` options (the `\|` alternation was a GNU extension), only treats an existing
  launcher as its own when it mentions both `paretobench.cli` and `PARETOBENCH_TASKS`, and names the launchers it wrote.
- New tests cover these.

## 0.2.2 - 2026-11-11

- Installer fixes. On Windows the `paretobench` and `pb` launchers baked the absolute install path in ASCII, so a profile
  folder with accented characters (for example `C:\Users\José`) produced a launcher that pointed nowhere and the
  install failed after the user PATH had been changed. The launchers now locate the app relative to themselves, and
  use the OEM code page when `PARETOBENCH_BIN_DIR` puts them elsewhere. They also run in `setlocal`, so repeated runs
  no longer grow the session PYTHONPATH.
- Both installers (`install.sh`, `install.ps1`) no longer overwrite a `pb` or `paretobench` in the bin folder that they
  did not write; they say so and leave it. Launchers carry a marker line, and launchers from 0.2.0 and 0.2.1 are
  still recognised as ours and upgraded.
- `install.ps1` unpacks directly into a staging folder inside the install home (no cross-drive move out of %TEMP%),
  removes the staging folder and restores the previous release if an install is interrupted, reads the user PATH
  without expanding `%VAR%` entries, prefers the system `tar.exe`, and enables TLS 1.2 on Windows PowerShell.
  `install.sh` cleans its staging folder on every exit, restores the previous release if interrupted mid-swap, and
  only restricts the install home to its owner when it created that folder.
- New `tests/test_installers.py` covers these.

## 0.2.1 - 2026-11-11

- README results lead with the highlights: Steak Pi and Steak DSH against stock DeepSeek Harness on
  Qwen 4 Max and DeepSeek V4.1 Flash, and Steak Pi against Claude Code on Claude Haiku 5.5. Adds the
  launch-run tables from `benchmarks/2026-11-11-steak-dsh-launch`. Every figure is unchanged and matches
  the published summaries; the short-task DeepSeek table keeps its context.

## 0.2.0 - 2026-11-11

- One-step installers: `scripts/install.sh` (macOS, Linux) and `scripts/install.ps1` (Windows,
  also runs under PowerShell 7 on Linux). They download the release bundle, verify its SHA-256,
  install under `~/.paretobench` (`%LOCALAPPDATA%\ParetoBench` on Windows) and put `paretobench`
  and `pb` shims on the user's PATH. Python 3.11+ is required; when it is missing the installer
  names the one-line install command for the platform and stops. Re-running upgrades in place.
- `scripts/build-release.sh` builds deterministic release assets (paretobench.tar.gz, install.sh,
  install.ps1, SHA256SUMS) into `dist/release/`.
- `scripts/test-install.sh` tests the installers against a local release base on macOS, in an
  ubuntu:24.04 container and under PowerShell 7, including checksum refusal and missing or
  too-old Python.
- README gains an Install section with the two one-liners.

## 0.1.0 - 2026-11-11

Initial release. Generalized from the steak-dsh bench (same runner behaviour, tasks, checkers and
statistics), with:

- Two benches: `paretobench harness` (one model across harnesses) and `paretobench model` (one harness
  across models), sharing tasks, checkers, runner and statistics.
- Five harness adapters: pi (stock, `-ne`, no packages), steak-pi, claude-code, dsh, steak-dsh.
- Row schema adds `bench`, `harness`, `model`, `harness_version`, `pb_version`, `task_set`.
- Reports mark the Pareto frontiers (correct vs cost, correct vs time), give Wilson intervals, paired
  bootstrap ratios (5000 resamples, seed 1), exact paired sign tests and plain verdicts.
- Legacy steak-dsh rows import: old arm names map to harness names, missing task set means
  `legacy-steak-dsh-bench`, mixing task sets is refused.
- Config moved out of the repo: `~/.config/paretobench/models.json` and an optional `env` file.
- `selftest`, `doctor`, `validate` commands; `./pb` wrapper runs with no install.
