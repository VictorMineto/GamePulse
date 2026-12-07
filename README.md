# GamePulse

**Gaming analytics / Player feedback / Product experimentation**

A Python data science project for understanding how players respond to competitive games. GamePulse turns public Steam reviews into reproducible product metrics, temporal forecasts and feedback themes.

## Results

The reproducible historical study uses the [Steam Reviews 980k archive](https://huggingface.co/datasets/rexarski/Steam_Reviews_980k), pinned to revision `6b8f106dd6ebcf5b01d5870da612a5e1d3028136`. The real-data workflow publishes the measured dashboard, metrics, and product findings in [docs/results](docs/results) on successful completion. This archive is not live data; its language and playtime are unavailable.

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
gamepulse demo
gamepulse analyze --input data/demo.csv
pytest -q
```

The demo contains 18,900 **synthetic** reviews across three games. It is a deterministic integration fixture, not evidence about real players. The generated dashboard and metrics are saved in `reports/`. GitHub Actions also generates a downloadable demo report.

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
- Historical archive coverage and collection method may differ by game. The archive has no language or playtime field; English keyword rates are exploratory. The live API may return a non-JSON response. No metrics are asserted until a successful real-data run.

## Repository

```text
gamepulse/     Ingestion, warehouse, models, experiments, reporting, API
sql/           Product analytics queries
tests/         Offline unit and integration tests
.github/       CI and on-demand live report workflow
```

Data source: [Steam review API documentation](https://partner.steamgames.com/doc/store/getreviews).

This independent portfolio project was developed with AI assistance. It is not affiliated with any game publisher.
