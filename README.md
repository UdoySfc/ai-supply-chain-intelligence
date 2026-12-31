# AI Supply Chain Intelligence & Resilience Platform

An open research prototype exploring how demand forecasts translate into inventory decisions under demand shifts and supplier disruption. It combines a reproducible synthetic retail benchmark, comparative ML policies, risk scoring, validation-set explainability, and an offline business-intelligence dashboard.

**Status:** research prototype v0.1.0 · synthetic data only · not a production planning system.

## What it does

- Generates a deterministic panel of 6 stores × 8 products × 156 weeks (7,488 observations).
- Compares five one-week-ahead order policies: seasonal naive, trailing moving average, mean gradient boosting, validation-buffered mean boosting, and quantile gradient boosting.
- Evaluates asymmetric shortage/surplus cost, error, order coverage, and scenario-specific performance.
- Simulates a demand surge and increased disruption frequency at two held-out stores.
- Estimates disruption probability with a logistic model and compares its Brier score against a constant historical-rate baseline.
- Explains the mean forecast model with validation-set permutation importance.
- Runs a five-seed robustness experiment and exports CSV evidence.
- Provides a portable responsive HTML dashboard with store, product, scenario, model, and cost filters; no server or API keys required.

## Quick start

Tested with Python 3.12. Create a virtual environment and install the pinned dependencies.

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell (use instead of the source command)
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
python -m supplychain
python -m unittest discover -s tests -v
python -m supplychain.robustness
```

Open **outputs/dashboard.html** in a web browser. It contains the held-out results and works offline. For a quick alternative, the generated CSV files and default-seed dashboard are already included. To test dashboard calculations without a browser (optional Node.js):

```bash
node tests/dashboard_smoke.cjs
```

Change the actual model cost ratio by retraining:

```bash
python -m supplychain --seed 42 --shortage 8 --surplus 1 --output-dir outputs/cost_8_1 --data-dir data/cost_8_1
```

Changing cost inputs in the dashboard rescales the loss of **fixed orders**; it does not retrain the model.

## Architecture

```mermaid
flowchart TD
  A[Synthetic retail panel] --> B[Past-only lag and rolling features]
  B --> C[Chronological training]
  B --> D[Validation and buffer calibration]
  C --> E[Demand models and risk baseline]
  D --> E
  E --> F[Held-out weekly forecasts]
  F --> G[Cost and resilience benchmark]
  G --> H[CSV results and offline dashboard]
```

## Default benchmark results

Seed 42; 1,248 held-out store-product-weeks; shortage cost 4 and surplus cost 1 synthetic units.

| Policy | MAE ↓ | RMSE ↓ | Mean inventory loss ↓ | Coverage |
|---|---:|---:|---:|---:|
| Seasonal naive | 20.16 | 26.67 | 74.05 | 23.6% |
| Moving average | 10.90 | 14.88 | 32.40 | 44.8% |
| Mean ML | 9.84 | 13.94 | 33.02 | 35.6% |
| Buffered ML | 9.95 | 12.92 | **21.82** | **64.5%** |
| Quantile ML | **9.30** | **12.45** | 22.34 | 57.1% |

The buffered model reduces simulated loss by approximately 32.7% relative to the trailing moving average in this run. Quantile boosting delivers the lowest forecast error, but not the lowest cost. In normal observations, buffered coverage is 80.6%; in the shifted subset it falls to 32.2%. The disruption classifier's AUC (0.516) is close to chance and its Brier score (0.1360) is slightly worse than the constant-rate baseline (0.1354); it is not reliable for real risk decisions.

Across five independent synthetic seeds (42–46), the buffered policy has mean loss 20.03 (sample SD 3.14), compared with quantile ML 21.36 (SD 3.10) and moving average 30.43 (SD 1.56). These are descriptive simulation results, not confidence intervals or evidence of real-world savings.

## Repository layout

```text
data/synthetic_supply_chain.csv     Synthetic dataset
src/supplychain/core.py             Generator, features, model training, metrics
src/supplychain/__main__.py         Reproducible CLI
src/supplychain/dashboard.py        Offline dashboard exporter
src/supplychain/dashboard.html      Dashboard template
src/supplychain/robustness.py       Multiple-seed experiment
tests/                              Unit tests + dashboard JS smoke test
outputs/                            Generated dashboard, predictions, metrics
docs/METHODOLOGY.md                 Research design and limitations
docs/DATA_DICTIONARY.md             Dataset schema
docs/GITHUB_PUBLISHING.md            Publishing and validation checklist
CITATION.cff                       Software citation metadata
.github/workflows/ci.yml            GitHub Actions
```

## Research connections

This project builds upon our published research in artificial intelligence, machine learning, supply chain optimization, and project risk management. **It translates related research concepts into practical applications through an independently developed software prototype**.

- Saha et al., *Artificial Intelligence and Machine Learning in U.S. Business: Applications, Adoption Challenges and Implications for Strategic Decision-Making*. [DOI: 10.58812/esiscs.v2i01.1337](https://doi.org/10.58812/esiscs.v2i01.1337).
- Sayeed et al., *Artificial Intelligence Models for End-to-End Supply Chain Optimization*. [DOI: 10.1109/I3CTCON68242.2026.11507407](https://doi.org/10.1109/I3CTCON68242.2026.11507407).
- Faruk et al., *AI-Driven Project Risk Management*. [DOI: 10.32996/jcsts.2025.7.6.16](https://doi.org/10.32996/jcsts.2025.7.6.16).

See [methodology](docs/METHODOLOGY.md) for information availability, cost definitions, risks, assumptions and research extensions. The proposed license is MIT; the repository owner should confirm licensing and attribution before public release.
