# Measured results

**20,553 observed Steam reviews** | steam_archive

Observation period: 2017-03-26 to 2024-06-26.

## Recommendation rates

| Game | Reviews | Positive | 95% Wilson interval | Observation dates |
|---|---:|---:|---:|---|
| Apex Legends | 7,509 | 40.7% | 39.6%–41.8% | 2020-11-05 to 2024-06-26 |
| Counter-Strike 2 | 10,000 | 46.9% | 45.9%–47.9% | 2023-06-27 to 2024-06-26 |
| PUBG | 3,044 | 52.7% | 50.9%–54.4% | 2017-03-26 to 2024-06-26 |

Intervals describe binomial sampling uncertainty only, not selection bias.

## Forecast evaluation

| Game | Test days | Ridge MAE (pp) | Persistence MAE (pp) |
|---|---:|---:|---:|
| Apex Legends | 72 | 11.34 | 11.00 |
| Counter-Strike 2 | 72 | 8.07 | 7.56 |
| PUBG | 71 | 18.54 | 24.76 |

## NLP evaluation

Status: ok.
Temporal holdout: 5,600 novel reviews; training: 14,050.
Macro F1: 0.819 (majority baseline 0.356); balanced accuracy: 0.821.

## Product signals

- **Apex Legends:** most frequent tracked theme: cheating (572 mentions; 12.8% of negative reviews). Investigate with representative player research before prioritizing changes.
- **Counter-Strike 2:** most frequent tracked theme: cheating (1,723 mentions; 32.4% of negative reviews). Investigate with representative player research before prioritizing changes.
- **PUBG:** most frequent tracked theme: cheating (451 mentions; 31.3% of negative reviews). Investigate with representative player research before prioritizing changes.

Keyword matches are exploratory, overlap, and miss non-English expressions. They do not measure verified complaint prevalence.

## Experiment planning

| Game | Observed baseline | Target lift | Required reviews per arm |
|---|---:|---:|---:|
| Apex Legends | 40.7% | +3 pp | 4,253 |
| Counter-Strike 2 | 46.9% | +3 pp | 4,355 |
| PUBG | 52.7% | +3 pp | 4,329 |

Planning assumptions: independent binary observations, equal arms, two-sided alpha 0.05, 80% power. Review data contain no randomized assignments; this is not an actual A/B test.

## Release analysis

CS2 launch (2023-09-27): 172 before and 2,208 after; observed difference -52.53 pp. Not causal.

See provenance.json for the source and dataset version. Historical reviews are not current market measurements.
