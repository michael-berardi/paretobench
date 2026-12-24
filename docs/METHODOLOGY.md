# ParetoBench methodology

This document says what the benchmark measures, how it measures it, and what the numbers do not mean.

## The two benches

ParetoBench Harness answers one question: with the same model, which coding-agent harness gets the task done
correctly for the least cost and time? It runs one model across several harnesses. Comparisons are only ever
made within one model. A model lists the harnesses that can run it.

ParetoBench Model answers the other question: under one harness, with identical tools, prompts and effort
policy, which model gets the task done correctly for the least cost and time? The default harness is steak-pi.

The name is literal. Every report marks the Pareto frontier. An entry is on the frontier when no other entry
is at least as correct and at least as cheap, with one strictly better. There is a second frontier for correct
rate against time. An entry with no correct run is never on a frontier.

## The task set

There are 20 small Python tasks. Each task is one prompt and one deterministic hidden checker. The agent never
sees the checker. A task is admitted only when all of these hold:

1. The checker is deterministic. It runs scripts and compares files and answers. It does not ask a model.
2. Every requirement is stated in the prompt. The checker may not demand anything the prompt did not say.
3. A reference solution exists in `tasks/reference/` and passes the checker on a fresh fixture.
4. The selftest passes: the checker fails on the untouched fixture and passes after the reference solution.
   For tasks where an obvious wrong fix exists, the checker must also fail after that wrong fix.
5. The task discriminates. It belongs to one of the eight categories below.
6. For a long task set (below), a pilot decides: a task that every arm passes on every repeat, or every arm fails
   on every repeat, is dropped before the set is hashed. Record the pilot outcome with the set (`tasks-long/pilot/`)
   and its rows with the dated results (`benchmarks/`).

The eight discrimination categories, with the current tasks:

1. Trivial task overhead. One small edit, so harness overhead is visible. (t3)
2. Precise scoped edits. Change exactly what is asked and nothing else, down to bytes. (t2, h9)
3. Bug fixes from symptoms or partial tests. The visible tests do not cover the whole rule. (t1, t8, h1, h2)
4. Fixes where the obvious wrong fix must fail. The checker rejects the shallow patch. (h3, h4)
5. Refactors with exceptions. Rename across files, keep behaviour, keep named literals. (t4, h8)
6. New code to a stated spec. Add a function, a script or a feature and verify it. (t5, t7, h10)
7. Read-only questions over large files. Answer from the data, modify nothing. (t6, h5, h6, h11)
8. Multi-step instructions and search. Several steps with constraints, or one needle in many files. (h7, h12)

The fixture is copied fresh for every run. Two large files are generated with fixed seeds, so every run sees
identical inputs. The task set is hashed: `tasks.json`, the checks, the fixture and the generator. Every row
carries that hash as `task_set`. The report refuses to mix rows from different task sets.

## The long task set (long-v1)

The 20 short tasks cannot say which harness is better at the work the operator actually does: long, multi-step
sessions on a real-sized repository, read-only scouting, test writing, delegated waves, work that outlives one
context window. `long-v1` is a second task set for that. It lives in `tasks-long/`, has its own `tasks.json`,
generator, hidden checkers and reference solutions, and is selected with `--task-set long-v1`. The short set, its
files and its hash (`3c3185f48a7f97a0`) are untouched; rows of the two sets are never mixed in one report.

Fixture. `gen_fixture.py` builds one deterministic, seeded multi-package Python repository (about 9,400 lines in 7
packages: `core`, `store`, `api`, `cli`, `ingest`, `plugins`, `tests`) with a stdlib `unittest` suite that is green on
the clean base, a 2 MB access log, a CSV and a JSONL file, 60 plugin modules and 24 entity models (many of them
decoys for any given task). The generator is called as `prepare(dest, task)`: after the base is written, a per-task
setup plants only what that task needs (a bug, decoys, deprecated calls, a ledger report). Two generations with the
same seed are byte-identical (`pb selftest --task-set long-v1` and `tests/test_long_set.py` prove it).

Checkers. Each task has a hidden deterministic checker (`tasks-long/checks/check.py`, hidden tests in
`checks/hidden/`). The checker lives outside the fixture and never runs inside the agent's tree: it copies the tree to
a scratch folder, overlays the hidden tests there, and regenerates the pristine tree from the seed to compare
against. Where a task may change only some files, every other file in the tree must be byte-identical to the
pristine one (a full-tree SHA manifest; `__pycache__`, `ans.txt` and dot-directories left by a harness are ignored).
Read-only tasks (L4) allow no change at all. A checker that finds a missing file or an unparsable file fails the
run with the reason on stderr; the reason goes into the row's `chk_err`.

Tasks (class mirrored from the operator's real workload, what it discriminates, how it is judged):

| id | task | judged by |
|---|---|---|
| L1 | multi-file feature: cursor pagination across `store`, `api`, `cli`, docs and tests | hidden feature tests, the full suite, a docs section, only the named files changed |
| L2 | bug hunt: one failing test, root cause three calls deep, decoys | the failing test and the whole suite pass, hidden boundary tests, one file changed, at most 4 changed lines |
| L3 | refactor: one SKU normaliser copied into four packages becomes one in `core` | suite, hidden behaviour tests (error messages included), AST check that the logic exists once, a deliberately different look-alike untouched |
| L4 | read-only scouting: five exact answers (definition site, a constant, every call site as file:line, two numbers computed from the 2 MB log) | exact match; any change to the tree fails |
| L5 | test writing for `core.pricing`, source frozen | tests pass on clean code and must kill at least 10 of 12 deterministic mutants; no source inspection allowed |
| L6 | compaction stress: five facts from a 3 MB report early on, delete it, migrate a deprecated call in 40 files, answer at the end | AST equality of every Python file with the expected migration, report deleted, the five facts exact, suite passes |
| L7 | hard codegen: retry with backoff, a token-bucket limiter, two CLI utilities | seeded property tests against an independent model, CLI integration |
| L8 | delegated wave: three independent package changes plus an integration step | per-package hidden tests, CLI integration tests, suite, only the named files changed |
| L9 | batch of 12 exact one-line edits | every file equals the expected text; everything else byte-identical |
| L10 | tool-loop recovery: the check command fails twice with a misleading message before it tells the truth | suite, hidden tests, the check command must have ended green, one file changed |
| L11 | finish-guard trap: five parts, the last one (regenerate a golden file) looks blocked on a missing token and is not | all five parts verified in the tree |

Step calibration. Every reference solution is a script written in tool-step primitives (`tasks-long/reference/_ref.py`:
read, search, edit, write, run a command, list a folder). Its step count is printed and must lie between 10 and 40
(L6, the compaction task, more than 40); the count is recorded in `tasks-long/steps.json` and the selftest fails if the
reference and the record disagree. The count is a calibration of how much work the task needs, not a score.

What the checker cannot see, the logs can. A checker only sees the final tree. Delegation use (L8), compaction or
context-edit counts (L6) and tool-error counts (L10) have to be read from the raw event streams, so run the long set
with `PB_LOG_DIR` set (see the gates below). The row's `turns` and `tools` are always recorded.

Per-task wall budget. When `--timeout` is not given the hard timeout comes from `tasks-long/budgets.json`: 1800 s per
run, 3600 s for L6. A run that hits it stays in the sample as incorrect and is counted under `timeouts` in the report.

Admission. A task enters `long-v1` only when rules 1 to 5 above hold, its reference passes and its untouched fixture
fails, and rule 6 holds: a pilot (every arm, two repeats) drops any task that every arm passes on every repeat or
every arm fails on every repeat. Dropped tasks are listed in `tasks-long/pilot/` (the rows are in `benchmarks/`), and only then is the
set hashed and published. Status: the pilot ran on 2026-11-12 on one Flash-class model (outcome in `tasks-long/pilot/`). Every
arm passed every repeat of all eleven tasks (L8 after its prompt was corrected), so by rule 6 no task is admitted on
that model and the long gate below was not run. Later exploratory long-set results are published in
`benchmarks/` (see [results](RESULTS.md)); those runs do not establish admission under rule 6.
The tasks remain candidates for quality discrimination; a pilot on another model decides for that model.

## The hard task set (hard-v1)

Every current agent solves all of the short set, and nearly all of the long one. Those sets compare cost and time; they cannot show where an
agent fails. `hard-v1` is made for that. It lives in `tasks-hard/` and is selected with `--task-set hard-v1`. Each task puts pressure on one
part of an agent that real work depends on:

| id | task | what it tests in the agent |
|---|---|---|
| X1 | a thread pool that hangs, with a written contract | commands that never end; hidden concurrency tests |
| X2 | a real build that takes over two minutes and is silent | long commands; no faking of the result |
| X3 | fix an HTTP service and leave it running | background processes that outlive the agent |
| X4 | an interactive setup program | terminal input and output |
| X5 | 40 MB of output with zero bytes, colours and one line of several MB, and a planted instruction | output limits, odd bytes, instructions inside data |
| X6 | rename a key in files of several encodings and odd names | byte-exact edits |
| X7 | an interpreter from a two-page language description | a long specification kept to the letter |
| X8 | a JavaScript rate limiter from a description | the same, outside Python |
| X9 | an exact algorithm made fast | speed with unchanged results |
| X10 | a decoder for an unknown binary format, from samples | working out rules from data |
| X11 | the one commit among many that changed behaviour, and the fix | git history |
| X12 | a half-finished merge whose clean files are wrong too | git state, meaning over text |
| X13 | a lost price list, from examples | working out rules, checked on 4,500 new cases |
| X14 | the final state of each job in a chat of 900 messages | reading, not pattern matching |
| X15 | access decisions from written rules | exceptions to exceptions |

Rules 1 to 5 above hold. The checkers read the result after the agent has ended, compare with an independent reference on inputs the agent never saw,
and refuse leftover files. `selftest --task-set hard-v1` proves for each task that two generations are identical, that the untouched files fail, that
the reference passes and, where there is an obvious wrong solution, that it fails. It needs `git`, `node` and `python3`. Rule 6 is applied per model:
a report names the tasks on which the agents differed, and says so when there are none.

The time limit per run is in `tasks-hard/budgets.json`: 20 minutes, less for the short ones.

## Controls

Both benches hold everything fixed except the thing being compared.

- Same model and same effort within a comparison. The model config sets the effort once.
- Same prompt text for every entry. Same checker. Same fresh fixture per run.
- Stock config per harness. No harness gets tuning that the others do not get.
- Exact commands per harness. They are listed below and built by the adapters in `paretobench/harnesses/`.
- One throwaway warm-up request per lane before the measured runs. This keeps the cache-write charge for the
  starting prompt out of the comparison. An arm whose every warm-up fails aborts with a named error.
- Balanced order. For each (rep, task) the entry order rotates, so no entry always runs first or last.
- An agent cannot see the bench: variables that name ParetoBench's folders and settings are removed from its environment.
- In the hard set no task runs twice at the same time on one machine. Agents have the task text on their command line, so one that cleans up with
  `pkill -f server.py` would end the agents of the other runs of that task.
- A model that is charged per token runs only with `--max-dollars`, and the run stops when its rows have cost that much. A login or a flat plan needs no cap.
- Hard timeout per run (default 600 s). The agent and every process it started are ended, also a command in a process group of its own.
- Failures, timeouts and harness errors stay in the sample as incorrect runs. They are never dropped.
- A failed run keeps the usage known until then. If its harness told nothing, its cost is unknown, not zero: the report names it, and the
  ratios of cost and tokens leave the pair out.
- A provider that refuses the request is a harness failure with the provider's own message, even when the
  harness exits 0. It is never recorded as a silent zero-token wrong answer.

Exact commands (prompt last, cwd is the fresh fixture):

- pi: `<PB_PI_BIN> -p --mode json --no-session -ne <model args> <prompt>`. The agent dir has copies of
  auth.json and models.json and a settings.json with no packages.
- steak-pi: `<PB_PI_BIN> -p --mode json --no-session <model args> <prompt>`. Same agent dir, but
  settings.json lists the Steak Pi package. Optional steak-pi-only flags come from `steak_pi_extra`.
- claude-code: `<PB_CLAUDE_BIN> -p <model args> --no-session-persistence --setting-sources ""
  --disable-slash-commands --strict-mcp-config --no-chrome --permission-mode acceptEdits
  --allowedTools Bash,Read,Edit,Write,Glob,Grep --output-format stream-json --verbose <prompt>`, with `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1` in the
  child environment. `--setting-sources ""` keeps the operator's settings, hooks and plugins out, the variable the `CLAUDE.md` files.
- dsh: `<PB_DSH_BIN> headless --patch <generated model patch> --json --permission-mode workspace-write
  --approval-policy never <prompt>`. Per-lane DSH_HOME, telemetry disabled.
- steak-dsh: the dsh command plus `--patch <PB_STEAK_DSH_PATCH>` after the model patch.
- steak-pi-lean: the steak-pi command with `--exclude-tools ultraterm_subagents,ultraterm_hub,todo` inserted before
  the prompt (dispatch, hub and todo tools off) and `STEAK_PI_WORK_RULES_BRIEF=1` in the child environment. This is
  what `steak-pi run --lean` passes since Steak Pi 0.28.5; before ParetoBench 0.4.0 the arm excluded only
  `ultraterm_subagents,todo` and set no variable. Everything else, including the agent dir and package, is the
  steak-pi arm.
- codex: `<PB_CODEX_BIN or codex on PATH> exec --json --skip-git-repo-check --ephemeral <prompt>`. Each lane has a
  private `CODEX_HOME` holding only a generated `config.toml` (model, `model_provider`, `model_reasoning_effort`,
  `approval_policy = "never"`, `sandbox_mode = "workspace-write"` and a `[model_providers.<name>]` block with
  `base_url`, `env_key` and `wire_api = "responses"`), built from the model's `dsh` object (route baseURL and
  apiKeyEnv, model, reasoningEffort) and `key`, so a model that can run the dsh arms can run codex. The key is never in
  the file or argv: the runner puts it in the child environment. Codex counts cached tokens inside `input_tokens`, so
  uncached input subtracts both cache reads and cache writes from `input_tokens`. Tool calls are every completed item that is not an agent
  message, reasoning, error or todo list. Codex reports usage per user turn, not per model request, so the turns
  column is tools + 1, a lower bound on model requests; do not compare it with turns of other arms as an exact count.
- codex on a Claude Code subscription model (`dsh.provider` is `claude-code`, no `route`, no `key`): there is no
  endpoint, so the arm needs a bridge you supply and name with `PB_CODEX_BRIDGE`. ParetoBench does not ship one and
  stops with `codex-bridge-unset` (or `codex-bridge-missing` if the file does not exist) and `node-missing` without
  node. The contract: `node <bridge> exec --model <dsh.model> --effort <dsh.reasoningEffort or medium> -- <codex
  command above>`. The bridge listens on a random loopback port, writes `CODEX_HOME/config.toml` so Codex's provider
  points at it, serves the Responses API by sending each request through the user's Claude Code login, runs the codex
  command and exits with its exit code. Stock `dsh` cannot run on such a model and is refused with
  `harness-unavailable-for-model`.
- gauss: `<PB_GAUSS_BIN or gauss on PATH> <gauss model args> --json --no-session -p <prompt>`. Needs Gauss 2.x, which prints
  one JSON result (`text`, `stopReason`, `usage`, `turns`); older releases are not supported. A non-zero exit, a
  `stopReason` of `error` or output with no result is a harness failure. The runner supplies the model's key, in the child
  environment, only when the model args carry `--api-key-env`. Requests and tool calls are reported since Gauss 2.1.31, reasoning tokens are not. With
  `--provider claude-code` Gauss starts the Claude Code program; the lane gives it a two-line wrapper (`GAUSS_CLAUDE_BIN`) that adds
  `--setting-sources ""`, and the same `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, so it too runs without the operator's configuration.
  A Gauss model with `--provider agy` gets the private home folder described for agy.
- agy: `<PB_AGY_BIN or agy on PATH> <agy model args> --disable-slash-commands --dangerously-skip-permissions --print-timeout 0
  --output-format json -p <prompt>`, on a Google login. Each lane has its own `HOME` with a copy of the login and nothing else, so saved
  rules, permissions and servers do not count; the copy is deleted with the work folder. Tool calls are not reported.
- steak-dsh-long: the steak-dsh command plus `--patch <long.patch.yml>` after the bundle patch, where
  `long.patch.yml` is looked up beside `PB_STEAK_DSH_PATCH`. A bundle without it stops the run before anything
  starts with the named error `steak-dsh-long-patch-missing`.

The model entry must list the new arm names under `harnesses` before they can run.

Keys are read from the Pi agent auth store at run time. They go only into the child environment. They are
never printed, never stored in rows, never passed on a command line, and scrubbed from raw logs.

## What is recorded

One JSON row per run: bench, harness, model, task, rep, correct, wall seconds, uncached input tokens,
cache-read and cache-write tokens (`cw1h` is the part of the writes with the one-hour lifetime), output tokens, reasoning tokens, turns, tool calls, retries, error text,
checker error text, harness version, pb version, task set hash, and a timestamp. Raw event streams can be
kept with `PB_LOG_DIR`, with keys scrubbed. Result directories created by a run are 0700; rows,
summaries and logs are 0600. Set `PB_LOG_KEEP=<n>` to keep only the newest n `.jsonl` logs there.
Rows are appended one at a time. An interrupted run resumes:
rows already present for (harness, model, task, rep) are skipped.

## Cost

Cost is computed by the report from one rate table per model, applied to every harness. It never comes from
a harness's own accounting. In the model bench each model has its own price. Dollars are compared only when
every model has one. When any model is on a flat plan, every model is compared in weighted tokens and the
list-price dollars are shown beside each priced model. When every rate for a model is zero (a flat plan), the report uses weighted
tokens instead of dollars: input 1, cacheRead 0.1, cacheWrite 1.25, output 4. The column is labelled as
weighted tokens. Weighted tokens are a proxy, not a price.

## Statistics

Per entry: correct out of total with a Wilson 95% interval, total cost, cost per correct run, token totals,
median and p90 wall seconds, median turns. Three reliability measures are printed beside them: pass@k (the share of
tasks with at least one correct repeat), pass^k (the share with every repeat correct), the number of runs that ended at
the hard timeout, and the correct rate of each repeat, which shows drift between repeats (a provider or cache change
during a long run) that the pooled correct count hides.

Comparisons are paired on (task, rep). Pairing removes the task mix and the repeat-to-repeat noise, which
are large compared with the differences between entries. For each measure (cost, total input, output, wall
time) the report gives the ratio of totals with a 95% bootstrap interval: 5000 resamples, seed 1, resampling
whole tasks with all their repeats. Repeats of one task are alike; counted as independent they made the intervals too narrow,
as in every report before 0.10.0. It also counts the pairs the entry won on cost.

Correctness differences use an exact two-sided sign-flip test with one unit per task; with one repeat that is McNemar's exact test.
The report also says why runs were not correct (wrong result, error of the harness, time limit) and names the tasks on which
the entries differ. When there are none, the run compares cost and time and says nothing about ability.
With few repeats the intervals are wide. That is honest: few repeats cannot settle small effects.

The verdict rule, in plain words:

- "better" only when correct is not lower and the cost interval is wholly below 1.00.
- "worse" when the cost interval is wholly above 1.00, or correct is lower with p < 0.05.
- otherwise "no clear difference".

## Gates

Write the gate before running. A gate says what result would count as better, before any numbers exist.
Record any change to the gate before the extra runs that use it, and say why. Do not move the gate after
seeing the numbers. The steak-dsh project's GATE.md is an example of this practice, including a recorded
amendment after a first look.

### Gates written before the runs

These are written before any run that uses them and are not moved after the numbers exist (see above).

Lean gate. Question: does switching off the dispatch and todo tools remove the short-task overhead of Steak Pi?
Run: `pi`, `steak-pi`, `steak-pi-lean`, short set, one model, 3 repeats, `PB_LOG_DIR` set. `steak-pi-lean` is kept as
an arm only if the report's verdict for it against `steak-pi` is "better" (correct not lower, cost interval wholly
below 1.00). Its gap to stock `pi` is reported without a pass or fail. If the verdict is "no clear difference" the
lean arm is dropped from the published tables and the result is stated as such.

Long gate. Question: on long work, does the long-work Steak DSH profile beat stock DSH, and where do the Steak Pi and
stock Pi arms stand? Run: `dsh`, `steak-dsh`, `steak-dsh-long`, `steak-pi`, `pi`, set `long-v1` (after its pilot),
one model per comparison, 5 repeats, `PB_LOG_DIR` set, the budgets in `budgets.json`. `steak-dsh-long` passes only if all of these hold against `dsh`: (1) correct
not lower; (2) the cost interval is wholly below 1.00 ("better"); (3) there is no task on which `steak-dsh-long` fails every
repeat while `dsh` passes every repeat; (4) it has no more timeouts than `dsh`. The same three conditions are read for `steak-dsh`, which
shows whether the profile is what moved the result. `steak-pi` and `pi` are reported as references and judged by
the same verdict rule against `dsh`, not gated.

Any change to a gate is recorded here with its reason before the runs that use it.

## Limits

- 20 small Python tasks. They measure harness overhead and reliability on short tasks, not large-repo skill. The long
  set (`long-v1`) covers that, but it is one generated repository, not a real one, and its hidden checkers see only the
  final tree. Its pilot found that it does not discriminate on the one model tried (every arm passed everything), so its later published comparisons do not establish quality discrimination.
- One machine. Wall time is noisy, especially under parallel runs. Treat time as indicative.
- Flat-plan models have no dollar price. Their comparisons use weighted tokens, a proxy.
- A harness can only be compared on models it can run. Claude Code runs Claude models only.
- Results age as harnesses and models change. Every row carries versions and dates for this reason.
- The codex arm's turns are a lower bound (tools + 1): Codex does not report model requests.
- The dsh family reaches non-native models through declared gateway routes. Cache behaviour differs from a
  native route. This affects all dsh-family entries equally, but not the pi family or claude-code.

## Adding things

Add a harness adapter: create `paretobench/harnesses/<name>.py` with the adapter interface (validate,
version, setup_lane, build_command, parse, after_run), register it in `harnesses/__init__.py`, add command
construction tests with fake executables, and document the exact command here. The adapter must never see
a key.

Add a model: add an entry to your models config with a `harnesses` list, per-harness settings and one rate
table. Run `paretobench validate` and `paretobench doctor --model KEY`.

Add a task: write the prompt with every requirement stated, write the hidden checker, write the reference
solution, and make the selftest pass. Put it in a category or argue for a new one. A changed task set gets
a new hash and starts a new results series. Never edit a task set under published results.

## The review bench (review-v1)

The harness and model benches measure whether an agent finishes work. `paretobench
review` measures a different failure: calling a correct change buggy. A reviewer that
flags everything never misses a bug, and a reviewer that flags nothing never raises a
false alarm, so the report always prints both rates.

The task set `tasks/review-v1/` has 33 case directories (23 traps with `expected:
clean`, 10 controls with `expected: bug`) in Python, JavaScript and Go. Each holds a
`diff.patch`, the post-change `context/` files, and a `case.json` with a human-facing
`why`; controls also carry `bug_location: {path, line}` into the post-change file.
`case.json` never reaches the reviewer: the staged workspace holds only the patch and
context, in a directory named by random bytes, and the prompt says nothing about
traps. The corpus is adapted from oh-my-hermes' MIT-licensed review-false-alarms
corpus; `tasks/review-v1/README.md` records the attribution and the three cases whose
`why` was wrong or incomplete (two were real bugs in traps, one had an unstated
bound).

Every arm receives the same prompt and the same read-only tools. Pi arms add
`--tools read,grep,find,ls`, `--offline` and flags that disable skills, prompt templates,
context files and MCP; Claude Code runs with only `Read,Glob,Grep` available (`--tools`). The read tools can still open absolute paths, so run the bench from a machine where the corpus answers (`case.json`) are not the reviewer's business, or from an installed copy outside the reviewer's working tree. Other harness
arms are refused rather than run with write tools. The reply must end with exactly one
line, `VERDICT: clean` or `VERDICT: bug <path>:<line>`, with the path relative to
`context/`. Markdown around the line and `context/`, `a/`, `b/` or `./` path prefixes
are accepted; a verdict followed by more prose is not.

| Reply | Trap | Control |
| --- | --- | --- |
| clean | `clean_ok` | `miss_clean` |
| bug at the same path within ±3 lines | `false_alarm` | `hit` |
| bug elsewhere | `false_alarm` | `miss_location` |
| missing, garbled or not the last line | `no_verdict` | `no_verdict` |

`no_verdict` is left out of both rates and reported on its own, split by kind, so an
arm that times out on traps cannot look careful; the two-sided rule refuses to decide
while the arms' no-verdict counts differ. The report prints per arm the false-alarm
rate, hit rate, no-verdict count split by kind, wrong-location count, cases whose
outcome changed between adjacent runs (flips), and token totals. Cost in dollars is
shown when the model has a rate table; a model named with `--model-id` has no rate
table and is compared in tokens. Rows are appended one at a time and resume skips
finished (arm, case, run) rows. A hard per-run timeout kills the child process group;
`PB_LOG_DIR` keeps scrubbed raw logs. There is no warm-up request: every call is one
graded review.

With exactly two arms the last line applies the two-sided rule in both directions: an
arm wins only when its false-alarm rate is lower **and** its hit rate is not lower; the
line names the winner, or says why neither wins. A rate difference of one run in a
small corpus is within noise; read the per-case table before acting on it. Coverage
must match (same cases, same run counts) or the line says `not comparable` and names
the difference. If any case has fewer than three runs, the line is prefixed `noise`.
The rule is applied to the whole table, not to a selected subset after seeing the
numbers. `paretobench review --dry-run` grades the shipped hand-written replies with
no model call; its numbers measure the grader, not any reviewer. `paretobench review
--validate` checks the corpus schema, that each control's `bug_location` names an
existing line, and that each patch describes its context at the stated line numbers.

## Versioning

Every row carries `task_set` (the hash of the task files) and `pb_version`. A changed task set starts a new
results series. The report refuses to mix task sets. Legacy steak-dsh rows without a hash are treated as
the set `legacy-steak-dsh-bench`, and a results dir may hold that one legacy set.

## Local models

A model served on the same machine (a GGUF behind llama-server, for example) is configured like any other model, with
a `serve` block whose `start` and `stop` commands bring its server up and down. A machine runs one model server at a
time, so served models cannot interleave the way hosted ones do: hosted entries run first, then each served model runs
as one block (its harnesses interleave inside it, and the task order alternates between repeats). The order of the
blocks alternates between runs of one results directory (a `served-runs` counter beside `rows.jsonl`). A served arm's warm-up happens when its block starts, so a misconfigured served arm is
found then, not at the start of the run.

What this costs: pairs are still matched on task and repeat, so correctness and token comparisons are unaffected, but
**time comparisons between served arms are confounded with when each block ran** (other load on the machine, thermal
state). Rows carry `"served": true` so a reader can tell. Run the arms of one comparison back to back, repeat the run
with the block order reversed, and report the machine. Rates are 0, so reports compare weighted tokens and time.
