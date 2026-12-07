# GamePulse

**Gaming analytics / Player feedback / Product experimentation**

A Python data science project for understanding how players respond to competitive games. GamePulse turns public Steam reviews into reproducible product metrics, temporal forecasts and feedback themes.

## Pipeline

```mermaid
flowchart LR
    A[Steam Reviews API] --> B[Validation and deduplication]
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

The experiment module computes sample size for a prespecified absolute lift and analyzes a simulated randomized two-arm experiment. This is separate from observational Steam review analysis.

## Limitations

- Public reviews are self-selected and do not measure retention, revenue or active-player satisfaction.
- Recent-review sampling varies across games; review activity is not a player count.
- Keyword topics overlap and are not validated human annotations.
- Observational release comparisons cannot establish causality.
- Steam data are not Tencent internal data or PUBG Mobile telemetry.
- Live collection and evaluation must be run before making empirical claims. No live results are asserted here.

## Repository

```text
gamepulse/     Ingestion, warehouse, models, experiments, reporting, API
sql/           Product analytics queries
tests/         Offline unit and integration tests
.github/       CI and on-demand live report workflow
```

Data source: [Steam review API documentation](https://partner.steamgames.com/doc/store/getreviews).

This independent portfolio project was developed with AI assistance. It is not affiliated with any game publisher.
