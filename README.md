# GamePulse

**Gaming Analytics & Player Intelligence**

GamePulse is an end-to-end data science project that explores how competitive gaming communities respond to product changes, technical issues and the overall player experience. It transforms unstructured Steam reviews into structured product indicators, predictive models and statistical analyses that could support decisions in game development, live operations and product management.

The study focuses on three competitive multiplayer titles: **PUBG: BATTLEGROUNDS, Counter-Strike 2 and Apex Legends**. It combines data engineering, SQL analytics, natural language processing, time series forecasting and experimental design in a reproducible Python pipeline. Rather than relying on model accuracy alone, the project emphasizes actionable insights, chronological validation, comparison with simple baselines and transparent statistical limitations.

| Dataset | Coverage | NLP performance | Forecast improvement |
|:---:|:---:|:---:|:---:|
| **20,553** real reviews | **3** competitive games | **0.819** macro F1 | **25.1%** lower MAE for PUBG |
| Historical Steam sample | 2017–2024 | Temporal test set | vs. persistence baseline |

[Full results](docs/results/FINDINGS.md) · [Data provenance](docs/results/provenance.json) · [Reproduce the study](#5-reproducibility)

---

## 1. Research objectives

The project investigates four questions relevant to gaming product teams:

| Product question | Analytical approach |
|---|---|
| How does player feedback evolve across competing titles? | SQL aggregation, weighted recommendation rates, weekly trends |
| Which issues appear most frequently in negative reviews? | Keyword-based theme extraction and NLP classification |
| Can future recommendation rates be forecast from historical observations? | Lagged features, Ridge regression, chronological evaluation |
| How can teams assess releases and design future experiments? | Event-window analysis, confidence intervals and statistical power |

## 2. Data and methodology

### Data source

The analysis uses the public [Steam Reviews 980k archive](https://huggingface.co/datasets/rexarski/Steam_Reviews_980k), pinned to revision `6b8f106dd6ebcf5b01d5870da612a5e1d3028136`. Reviews are filtered by game ID, normalized and deduplicated before being stored in DuckDB.

| Game | Reviews | Positive recommendations | 95% Wilson interval |
|---|---:|---:|---:|
| Apex Legends | 7,509 | 40.7% | 39.6–41.8% |
| Counter-Strike 2 | 10,000 | 46.9% | 45.9–47.9% |
| PUBG: BATTLEGROUNDS | 3,044 | 52.7% | 50.9–54.4% |

The full dataset spans March 2017 to June 2024, with unequal coverage across games. The archive does not record language or playtime. An optional [Steam API](https://partner.steamgames.com/doc/store/getreviews) collector supports live ingestion; the results in this report come exclusively from the historical archive.

### System architecture

![GamePulse system architecture from data sources through ingestion, SQL storage, analytical models and decision support](docs/figures/pipeline.svg)

The workflow separates ingestion, storage, modelling and reporting. DuckDB provides a queryable analytics layer, while Python handles statistical modelling, NLP and forecasting. Outputs include static figures, machine-readable metrics and an optional read-only FastAPI service.

## 3. Results

### 3.1 Player feedback and market signals

![Weekly recommendation rates and review volumes for the three games](docs/figures/weekly-trends.svg)

*Figure 1. Weekly positive recommendation rates and observed review volumes across the common analysis window.*

Weekly rates are calculated as total positive recommendations divided by total observed reviews, rather than averaging daily percentages. Weeks with fewer than ten reviews are omitted from the rate curves. The review-volume panel helps distinguish changes in sentiment from changes in sample size.

### 3.2 Feedback intelligence

![Negative review theme prevalence by game](docs/figures/feedback-topics.svg)

*Figure 2. Share of negative reviews containing English expressions associated with four product issues.*

Cheating is the most frequently matched theme across the three titles. It appears in **32.4%** of negative CS2 reviews and **31.3%** of negative PUBG reviews. Matchmaking is a comparatively prominent tracked theme in Apex Legends (8.8%).

These results provide hypotheses for further investigation by product teams. Keyword matches are not verified complaint labels, and themes can overlap.

### 3.3 Predictive modelling

![NLP and time series model benchmarks](docs/figures/model-benchmarks.svg)

*Figure 3. Out-of-sample predictive performance against simple baselines.*

**Text classification.** A TF-IDF and logistic regression pipeline predicts the binary Steam recommendation label from review text. Evaluation uses a chronological split and removes test texts that appear verbatim in training. On 5,600 held-out reviews, the model achieves 0.819 macro F1 and 82.1% balanced accuracy.

**Time series forecasting.** Ridge regression predicts the next day's recommendation rate using lagged observations. The chronological test set is evaluated in a rolling one-step-ahead setting and compared with persistence (the previous day's rate).

| Game | Test days | Ridge MAE (pp) | Persistence MAE (pp) | Preferred model |
|---|---:|---:|---:|---|
| Apex Legends | 72 | 11.34 | **11.00** | Persistence |
| Counter-Strike 2 | 72 | 8.07 | **7.56** | Persistence |
| PUBG | 71 | **18.54** | 24.76 | Ridge |

Ridge reduces PUBG forecasting error by approximately 25.1%, but does not outperform persistence for the other two games. Model complexity is therefore not universally beneficial.

### 3.4 Release analysis

![Before and after recommendation rates around the Counter-Strike 2 launch](docs/figures/release-analysis.svg)

*Figure 4. Descriptive comparison of the 14-day windows before and after the CS2 launch on September 27, 2023.*

The observed recommendation rate falls by 52.53 percentage points, alongside a sharp increase in review volume. This is a useful signal for post-release investigation, not an estimate of the launch's causal effect.

### 3.5 Experiment planning

Using observed recommendation rates as illustrative baselines, a two-sided test with a 5% significance level, 80% power, equal groups and a target absolute lift of three percentage points requires:

| Game | Baseline rate | Target lift | Required observations per arm |
|---|---:|---:|---:|
| Apex Legends | 40.7% | +3 pp | 4,253 |
| Counter-Strike 2 | 46.9% | +3 pp | 4,355 |
| PUBG | 52.7% | +3 pp | 4,329 |

This is a hypothetical power calculation under independent binary observations, not a completed A/B experiment. A real product experiment would require randomized assignment, appropriate player-level outcomes and an assessment of repeated observations.

## 4. Product implications

| Finding | Suggested next step |
|---|---|
| Cheating-related expressions dominate tracked negative themes | Validate the signal with player research and anti-cheat telemetry |
| Apex Legends has a relatively high matchmaking keyword rate | Examine matchmaking quality metrics and player cohorts |
| CS2 shows a large post-launch feedback discontinuity | Investigate release issues while accounting for changes in review composition |
| Ridge improves PUBG forecasts only | Select forecasting methods per game using out-of-sample performance |

**Study limitations.** Steam reviewers are self-selected, and archive coverage differs by game and period. Recommendation rates do not measure retention, revenue or active-player satisfaction. Wilson intervals describe binomial sampling uncertainty only, not selection bias. Observational comparisons cannot establish causality, and the archive lacks randomized assignments, verified topic labels and language metadata. The study is independent of the publishers and does not use Tencent internal data or PUBG Mobile telemetry.

## 5. Reproducibility

Python 3.10+.

```bash
git clone https://github.com/VictorMineto/GamePulse.git
cd GamePulse
pip install -e ".[dev]"
gamepulse archive
gamepulse analyze --input data/archive.csv
pytest -q
```

The historical dataset is downloaded from the pinned revision and its SHA-256 hash is recorded. Raw review text is not committed to this repository. The optional `gamepulse demo` command generates synthetic fixtures for offline tests only.

For live collection (subject to Steam availability):

```bash
gamepulse collect --pages 50
gamepulse analyze --input data/collect.csv
```

Start the read-only analytics API:

```bash
uvicorn gamepulse.api:app
```

Interactive API documentation: http://127.0.0.1:8000/docs.

The report figures are generated from the committed aggregate files, without re-training models or downloading data. To regenerate this visual snapshot with Node.js:

```bash
node scripts/render_report.mjs
```

| Artifact | Description |
|---|---|
| [Findings](docs/results/FINDINGS.md) | Detailed analytical report |
| [Metrics](docs/results/metrics.json) | Model scores and summary statistics |
| [Daily aggregates](docs/results/daily.csv) | SQL-derived daily indicators |
| [Forecasts](docs/results/forecast.csv) | Held-out predictions and baseline |
| [Topics](docs/results/topics.csv) | Negative review keyword counts |
| [Provenance](docs/results/provenance.json) | Dataset revision, hash and coverage |
| [Execution log](https://github.com/VictorMineto/GamePulse/actions/runs/47815502016) | Successful real-data pipeline run |

## 6. Repository structure

```text
gamepulse/        Data ingestion, DuckDB, models, experiments, reporting, API
sql/              Product analytics queries
tests/            Unit and integration tests
scripts/          Reproducible report figure generation
docs/figures/      Publication-style SVG graphics
docs/results/      Measured results and provenance
.github/workflows/ CI and real-data execution
```

**Stack:** Python, SQL, DuckDB, pandas, NumPy, scikit-learn, SciPy, statsmodels, Matplotlib, FastAPI, pytest.

This independent portfolio project was developed with AI assistance.
