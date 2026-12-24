# ParetoBench

ParetoBench shows which coding agent, or which AI model, gets the same work done for less money and time.

[Live results](https://paretocybernetics.com/benchmarks/) · [Method](docs/METHODOLOGY.md) · [All results](docs/RESULTS.md) · [Guide](docs/guide.md) · [Changelog](CHANGELOG.md)

The price of a model does not tell you what a job will cost. In the test below, one agent cost more than twice as much as another for the same correct work.

Every agent gets the same tasks and a fresh copy of the files. Hidden tests decide whether the work is correct. You can compare several agents on one model, or several models in one agent.

## Latest results

20 small coding tasks, three times each, on Claude Sonnet 5.6. Measured on December 23, 2026.

| | Correct | Cost per task | Typical time |
|---|---:|---:|---:|
| Claude Code 2.1.357 | 60 of 60 | $0.0256 | 6.5 s |
| Gauss 2.1.32 | 60 of 60 | $0.0120 | 5.3 s |
| Steak Pi 0.54.9 | 60 of 60 | $0.0168 | 10.3 s |

- We make Gauss and Steak Pi, so check the [raw data](benchmarks) and run it yourself.
- Every agent solved every task. This compares cost and speed, not skill on hard problems.
- On 15 hard tasks, twice each, Claude Code solved 30 of 30, Gauss 29 of 30 and Steak Pi 30 of 30. On the smaller Claude Haiku 5.5 it was 29, 26 and 26. [Every miss](docs/RESULTS.md#hard-tasks)
- Costs are list prices for the tokens used, not a bill. Times on one Mac are rough.

[Results for other models, and how sure we are](docs/RESULTS.md)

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

Check the setup and the sample tasks. This does not call a model or cost anything:

```sh
paretobench validate
paretobench selftest
```

To compare Pi and Steak Pi, install both and sign in through Pi. In `~/.pi/agent`, Pi needs both its sign-in file and a `models.json`. Put your models and prices in `~/.config/paretobench/models.json` and run `paretobench doctor` to see if they are ready. Then use the name of your model in place of MODEL. This calls the model, so it can cost money:

```sh
paretobench harness --model MODEL --harnesses pi,steak-pi --out runs/run1
paretobench report runs/run1 --md
```

[Compare models, use longer tasks or test a local model](docs/guide.md#first-use)

## What you can test

- **Agents:** Claude Code, Codex, DeepSeek Harness, Gauss, Pi, Steak Pi and Steak DSH.
- **Short tasks:** 20 small Python jobs, best for comparing cost and speed.
- **Long tasks:** eleven jobs with several steps each.
- **Code review:** does a reviewer find the real bug, and does it invent bugs that are not there? [Review tests](docs/guide.md#review-bench)

## Privacy

- No telemetry, accounts or identifiers. Tests talk only to the models you set up.
- Your keys are never printed or put on a command line. Tests with Pi copy its sign-in file to a private folder and delete it afterwards.
- In a terminal, there is one anonymous version check a day. Set `PARETOBENCH_NO_UPDATE_CHECK=1` to turn it off.
- [PRIVACY.md](PRIVACY.md) has the details.

## License

[MIT](LICENSE). See [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md). ParetoBench is part of [Pareto Cybernetics](https://paretocybernetics.com/projects/paretobench/).
