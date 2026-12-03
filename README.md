# Renewable-Powered Hydrogen Electrolyser Optimisation

[![CI](https://github.com/prabhurajendran-14/renewable-hydrogen-optimisation/actions/workflows/ci.yml/badge.svg)](https://github.com/prabhurajendran-14/renewable-hydrogen-optimisation/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%E2%80%933.13-3776AB?logo=python&logoColor=white)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
![Solver](https://img.shields.io/badge/solver-HiGHS-orange)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Open in GitHub Codespaces](https://img.shields.io/badge/Open%20in-Codespaces-181717?logo=github)](https://codespaces.new/prabhurajendran-14/renewable-hydrogen-optimisation)

A reproducible Python case study that schedules an electrolyser against variable renewable availability and time-varying electricity prices. It compares simple control baselines with two linear-programming strategies: one balances hydrogen yield against power ramping, and the other balances electricity cost, hydrogen value, and ramping.

> This is a synthetic portfolio model, not a plant-design or investment model. The numerical results demonstrate the optimisation workflow under the assumptions below; they are not claims about a real facility.

## What the project demonstrates

- translating physical and commercial assumptions into an optimisation model;
- building fair baseline comparisons;
- formulating absolute ramp penalties with auxiliary variables;
- using SciPy's HiGHS linear-programming solver;
- running sensitivity analysis and exporting reproducible evidence; and
- testing unit conversion, determinism, and operational constraints.

## Pipeline

```mermaid
flowchart LR
    A[Seeded renewable profile] --> B[Noisy forecast]
    A --> C[Time-varying prices]
    B --> D[Baselines<br/>naive · ramp-limited]
    B --> E[LP: smoothness-aware<br/>λ sensitivity sweep]
    B --> F[LP: cost-aware]
    C --> F
    D & E & F --> G[Evaluation<br/>H₂ · energy · ramp · £/kg]
    G --> H[(CSV · JSON · PNG<br/>in results/)]
```

## Model formulation

The study uses a 24-hour horizon divided into 96 15-minute intervals. At each interval, electrolyser power is bounded by both its 80 kW capacity and the renewable forecast:

```text
0 <= power[t] <= min(80 kW, renewable_forecast[t])
power[t] - power[t-1] <= 15 kW
```

The 15 kW constraint applies to upward changes. Faster downward curtailment is allowed when renewable availability falls. Hydrogen output is calculated from interval energy, 65% conversion efficiency, and a lower heating value of 33.33 kWh/kg.

The two optimisation objectives are:

1. **Smoothness-aware:** maximise hydrogen output minus a weighted absolute-ramp penalty.
2. **Cost-aware:** minimise electricity cost plus ramping cost minus the assumed value of hydrogen.

The cost-aware case uses a synthetic hydrogen value of £12/kg and a ramping penalty of £0.05 per kW of absolute change. All assumptions are centralised in `src/config.py` and exported to `results/assumptions.json` on each run.

## Reproducible example results

The committed outputs use random seed 42. Results are rounded for display.

| Strategy | Hydrogen (kg) | Energy (kWh) | Total absolute ramp (kW) | Electricity cost (£) | Cost (£/kg H₂) |
|---|---:|---:|---:|---:|---:|
| Naive baseline | 26.91 | 1,379.68 | 453.72 | 343.93 | 12.78 |
| Ramp-limited baseline | 26.89 | 1,378.91 | 447.54 | 343.79 | 12.78 |
| Smoothness optimised (lambda = 0.005) | 25.98 | 1,332.17 | 196.05 | 333.91 | 12.85 |
| Cost-aware optimised | 15.23 | 780.84 | 309.02 | 132.31 | 8.69 |

Under this synthetic scenario, the selected smoothness solution reduces total absolute ramping by **56.2%** relative to the ramp-limited baseline while producing **3.4% less hydrogen**. The cost-aware solution reduces electricity cost per kg by **32.0%** relative to the naive baseline, while also producing less hydrogen. These are model outputs, not observed operational savings.

![Schedule comparison](results/figures/schedule_comparison.png)

![Hydrogen and ramping trade-off](results/figures/tradeoff_curve.png)

![Electricity cost comparison](results/figures/cost_comparison.png)

## Run the analysis

Requires Python 3.10 or later. The quickest route is [uv](https://docs.astral.sh/uv/), which installs the locked dependencies and runs in one step:

```bash
uv run main.py                                # results go to results/
uv run main.py --output-dir path/to/results   # or somewhere else
```

Prefer plain pip? That still works:

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

Or click **Open in Codespaces** above for a ready-made cloud environment.

### Development

```bash
uv sync --group dev        # pytest, ruff, pre-commit
uv run pytest              # unit tests + end-to-end run
uv run ruff check .        # lint
uv run ruff format .       # format
uv run pre-commit install  # run the checks on every commit
```

GitHub Actions runs linting, the test suite on Python 3.10–3.13, and a full end-to-end analysis on every push and pull request.

## Repository structure

```text
.
|-- main.py                       # end-to-end analysis entry point
|-- pyproject.toml                # metadata, dependencies, ruff + pytest config
|-- uv.lock                       # locked dependency versions
|-- requirements.txt              # pip-compatible dependency list
|-- .github/workflows/ci.yml      # lint + test matrix + end-to-end run
|-- .devcontainer/                # GitHub Codespaces / VS Code dev container
|-- src/
|   |-- baseline.py               # naive and ramp-limited controls
|   |-- config.py                 # model assumptions
|   |-- data_simulation.py        # seeded renewable profile
|   |-- electrolyser_model.py     # energy-to-hydrogen conversion
|   |-- evaluation.py             # production, ramp, and cost metrics
|   |-- forecasting.py            # seeded forecast uncertainty
|   |-- optimisation_engine.py    # HiGHS linear programmes
|   |-- plotting.py
|   `-- pricing.py                # synthetic time-varying prices
|-- tests/
|   |-- test_model.py             # units, determinism, constraints
|   `-- test_pipeline.py          # full end-to-end run
`-- results/                      # generated CSV, JSON, and PNG outputs
```

## Limitations and next steps

- Renewable availability, forecast error, and prices are simulated rather than sourced from an operational dataset.
- The model assumes constant electrolyser efficiency and continuous operation between 0 and 80 kW; it does not model minimum stable load, start-up, minimum on/off time, degradation, storage, or grid exchange.
- Only upward ramping is constrained; downward curtailment is unrestricted.
- The forecast is a noisy synthetic series, not a trained forecasting model.
- The cost-aware objective depends on an assumed hydrogen value and ramp penalty, so it is a scenario comparison rather than a profit forecast.

Useful extensions would include real weather and price data, a piecewise efficiency curve, storage state-of-charge, start-up costs, rolling-horizon re-optimisation, and out-of-sample scenario testing.
