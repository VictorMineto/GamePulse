# GamePulse

**Gaming analytics / Player feedback / Product experimentation**

A Python data science project for understanding how players respond to competitive games. GamePulse turns public Steam reviews into reproducible product metrics, temporal forecasts and feedback themes.

## Results

**20,553 real Steam reviews / 3 competitive games / 2017–2024 historical sample**

![GamePulse dashboard showing observed Steam review trends, feedback themes and one-step forecasts](docs/results/dashboard.png)

| Game | Reviews | Positive recommendations | 95% Wilson interval |
|---|---:|---:|---:|
| Apex Legends | 7,509 | 40.7% | 39.6–41.8% |
| Counter-Strike 2 | 10,000 | 46.9% | 45.9–47.9% |
| PUBG: BATTLEGROUNDS | 3,044 | 52.7% | 50.9–54.4% |

### Model evaluation

| Model | Held-out metric | Baseline |
|---|---:|---:|
| TF-IDF + logistic regression | Macro F1 **0.819** | Majority: 0.356 |
| PUBG one-day Ridge forecast | MAE **18.54 pp** | Persistence: 24.76 pp |
| Apex Legends one-day Ridge forecast | MAE 11.34 pp | Persistence: **11.00 pp** |
| Counter-Strike 2 one-day Ridge forecast | MAE 8.07 pp | Persistence: **7.56 pp** |

The text model achieved 82.1% balanced accuracy on 5,600 held-out reviews after removing exact duplicates shared with training. The Ridge model improves on persistence for PUBG (about 25% lower MAE), but not for the other two games: a simple baseline remains the better choice there.

### Product insights

- Cheating is the most frequently matched negative-feedback theme among the four English keyword categories in all three games. For CS2, 32.4% of negative reviews contain a matching expression; for PUBG, 31.3%. These matches are signals for investigation, not verified complaint labels.
- Around the CS2 launch on September 27, 2023, positive recommendations in the observed 14-day windows dropped from 79.1% (172 reviews) to 26.5% (2,208 reviews). The sample composition changed substantially; this is descriptive, not a causal estimate.
- An experiment targeting a 3 percentage-point absolute improvement in the observed recommendation rate would require approximately 4,253–4,355 independent observations per arm under the specified power assumptions. No actual randomized experiment is claimed.

[Full findings](docs/results/FINDINGS.md) · [Metrics](docs/results/metrics.json) · [Data provenance](docs/results/provenance.json) · [Successful execution](https://github.com/VictorMineto/GamePulse/actions/runs/47815502016)

The study uses the [Steam Reviews 980k archive](https://huggingface.co/datasets/rexarski/Steam_Reviews_980k), pinned to revision `6b8f106dd6ebcf5b01d5870da612a5e1d3028136`. These are historical, self-selected review samples with different coverage across games, not current sentiment estimates or representative population comparisons. The archive does not record review language or playtime.

## Pipeline

```mermaid
flowchart LR
    A[Steam API or pinned archive] --> B[Validation and deduplication]
    B --> C[(DuckDB)]
    C --> D[SQL product metrics]
    C --> E[Temporal forecasting]
    C --> F[NLP feedback analysis]
    D --> G[Dashboard and API]
    E --> G
    F --> G
    H[A/B experiment planning] --> G
```

## Product questions

| Question | Approach |
|---|---|
| Which games receive more negative feedback? | Review-weighted SQL metrics, Wilson intervals |
| What are players complaining about? | Multi-label keyword themes, TF-IDF and logistic regression |
| Can tomorrow's recommendation rate be predicted? | Lagged features, Ridge regression, chronological holdout and persistence baseline |
| Did feedback change around a release? | Before/after event study, descriptive only |
| How large should a product experiment be? | Power analysis, two-proportion tests and confidence intervals |

## Quick start

Python 3.10+.

```bash
pip install -e ".[dev]"
gamepulse archive
gamepulse analyze --input data/archive.csv
pytest -q
```

The default example uses the historical real-data archive. The generated dashboard and metrics are saved in `reports/`. The optional `gamepulse demo` command generates 18,900 synthetic reviews solely for offline testing.

### Real data

Reproduce the historical study (downloads the source CSV; no raw reviews are committed):

```bash
gamepulse archive
gamepulse analyze --input data/archive.csv
```

Optional live collection:

```bash
gamepulse collect --pages 50
gamepulse analyze --input data/collect.csv
```

Default games: PUBG: BATTLEGROUNDS, Apex Legends and Counter-Strike 2. Collection uses recent English reviews, up to 100 per page, with retries, timeouts and throttling. No Steam account identifiers are retained. The API may return fewer reviews than requested.

To examine a release, supply a verified release date:

```bash
gamepulse event --input data/collect.csv --game PUBG --date YYYY-MM-DD
```

To serve aggregate metrics locally:

```bash
uvicorn gamepulse.api:app
```

Open http://127.0.0.1:8000/docs for the API documentation.

## Evaluation

Forecasts use a chronological 80/20 split with lagged observations only. Evaluation is rolling one-step ahead, not a recursive long-horizon prediction. MAE is compared with a persistence baseline. The text classifier removes exact training-text duplicates from the temporal holdout and reports macro F1 and balanced accuracy alongside a majority baseline. Repeated synthetic templates deliberately do not yield a meaningful NLP score.

The experiment module uses observed recommendation rates to plan a hypothetical randomized test with a 3 percentage-point lift. Actual A/B outcomes are not available. Synthetic experiment outcomes are confined to the test fixture.

## Limitations

- Public reviews are self-selected and do not measure retention, revenue or active-player satisfaction.
- Recent-review sampling varies across games; review activity is not a player count.
- Keyword topics overlap and are not validated human annotations.
- Observational release comparisons cannot establish causality.
- Steam data are not Tencent internal data or PUBG Mobile telemetry.
- Historical archive coverage and collection method may differ by game. The archive has no language or playtime field; English keyword rates are exploratory. The live API may return a non-JSON response. Live collection is optional; the reported results come from the historical archive.

## Repository

```text
gamepulse/     Ingestion, warehouse, models, experiments, reporting, API
sql/           Product analytics queries
tests/         Offline unit and integration tests
.github/       CI and on-demand live report workflow
```

Data source: [Steam review API documentation](https://partner.steamgames.com/doc/store/getreviews).

This independent portfolio project was developed with AI assistance. It is not affiliated with any game publisher.
