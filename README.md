# ParetoBench

Same model. Same 60 correct runs. More than twice the cost. See what each coding agent actually costs to get the job done.

**On Claude Sonnet 5.6, cost per task ran from $0.0120 to $0.0256. Hidden tests judge every run.**

[Live results](https://paretocybernetics.com/benchmarks/) · [All results](docs/RESULTS.md) · [Method](docs/METHODOLOGY.md) · [Guide](docs/guide.md) · [Releases](https://github.com/michael-berardi/paretobench/releases) · [Changelog](CHANGELOG.md)

## Latest results

Claude Sonnet 5.6, December 23, 2026. Short set: 20 coding tasks, three times each.

| Agent | Short set correct | Cost per task | Median time | Hard set correct |
|---|---:|---:|---:|---:|
| Claude Code 2.1.357 | 60 of 60 | $0.0256 | 6.5 s | 30 of 30 |
| Gauss 2.1.32 | 60 of 60 | $0.0120 (0.47×) | 5.3 s | 29 of 30 |
| Steak Pi 0.54.9 | 60 of 60 | $0.0168 (0.66×) | 10.3 s | 30 of 30 |

The hard set is 15 tasks, twice each, run with Gauss 2.1.31 and Steak Pi 0.54.7. Costs are list prices for the tokens used, and times on one Mac are rough. We make Gauss and Steak Pi, so check the [raw data](benchmarks) and run it yourself. [Other models and confidence intervals](docs/RESULTS.md)

## Why ParetoBench

- **Price per token is not price per job.** Measure what finished, correct work costs.
- **Tests decide.** Every agent gets the same tasks and a fresh copy of the files.
- **Failures count.** A timed-out run keeps its known usage, and missing usage is reported, never scored as free.
- **Spend stays capped.** A model charged per token starts only with a dollar limit.

## Install

You need Python 3.11 or newer. On macOS and Linux:

```sh
curl -fsSL https://github.com/michael-berardi/paretobench/releases/latest/download/install.sh | sh
```

On Windows, in PowerShell:

```powershell
irm https://github.com/michael-berardi/paretobench/releases/latest/download/install.ps1 | iex
```

## First use

Check the setup and the sample tasks. This calls no model and costs nothing:

```sh
paretobench validate
paretobench selftest
```

To compare Pi and Steak Pi, install both and sign in through Pi. In `~/.pi/agent`, Pi needs both its sign-in file and a `models.json`. Put your models and prices in `~/.config/paretobench/models.json` and run `paretobench doctor` to see if they are ready. Then use the name of your model in place of MODEL, and set the most the run may cost. This calls the model, so it can cost money:

```sh
paretobench harness --model MODEL --harnesses pi,steak-pi --max-dollars 2 --out runs/run1
paretobench report runs/run1 --md
```

The report shows correct runs, cost and time for each agent. [First-run guide](docs/guide.md#first-use)

## What you can do

- **Compare agents:** Claude Code, Codex, Google's Antigravity, DeepSeek Harness, Gauss, Pi, Steak Pi and Steak DSH.
- **Compare models** inside one agent, including a local model.
- **Measure everyday work** with 20 short Python jobs, or longer work with eleven multi-step jobs.
- **Probe weak spots** with 15 hard tasks covering hanging programs, huge output, git merges and more.
- **Test code review:** does a reviewer find the real bug, and does it invent bugs? [Review tests](docs/guide.md#review-bench)

## Compatibility and limitations

- Runs on macOS, Linux and Windows.
- Every agent solves the whole short set, so that set compares cost and speed only.
- Two repeats of the hard set show where agents fail; they are too few to rank ability.
- You bring your own agents, sign-ins and model access.

## Privacy

- No telemetry, accounts or identifiers. Tests talk only to the models you set up.
- Your keys are never printed or put on a command line. Tests with Pi copy its sign-in file to a private folder and delete it afterwards.
- In a terminal, there is one anonymous version check a day. Set `PARETOBENCH_NO_UPDATE_CHECK=1` to turn it off.
- [PRIVACY.md](PRIVACY.md) has the details.

## License

[MIT](LICENSE). See [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md). ParetoBench is part of [Pareto Cybernetics](https://paretocybernetics.com/projects/paretobench/).
