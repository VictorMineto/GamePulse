"""Build a concise product memo directly from measured metrics."""
def write_summary(summary, topics, path):
    lines = ["# Measured results", "",
        f"**{summary['reviews']:,} observed Steam reviews** | {summary['source']}",
        "", f"Observation period: {summary['observation_start'][:10]} to {summary['observation_end'][:10]}.",
        "", "## Recommendation rates", "",
        "| Game | Reviews | Positive | 95% Wilson interval | Observation dates |",
        "|---|---:|---:|---:|---|"]
    for row in summary["games"]:
        lo,hi=row["wilson_ci95"]
        lines.append(f"| {row['game']} | {row['reviews']:,} | {row['positive_rate']:.1%} | {lo:.1%}–{hi:.1%} | {row['start'][:10]} to {row['end'][:10]} |")
    lines += ["","Intervals describe binomial sampling uncertainty only, not selection bias.","",
              "## Forecast evaluation","","| Game | Test days | Ridge MAE (pp) | Persistence MAE (pp) |","|---|---:|---:|---:|"]
    for row in summary["forecast"]:
        lines.append(f"| {row['game']} | {row['n_test']} | {100*row['ridge_mae']:.2f} | {100*row['naive_mae']:.2f} |")
    if not summary["forecast"]:
        lines.append("| Insufficient contiguous history | | | |")
    model=summary["text_classifier"]
    lines += ["","## NLP evaluation","",f"Status: {model['status']}."]
    if model["status"]=="ok":
        lines += [f"Temporal holdout: {model['test']:,} novel reviews; training: {model['train']:,}.",
          f"Macro F1: {model['macro_f1']:.3f} (majority baseline {model['majority_macro_f1']:.3f}); balanced accuracy: {model['balanced_accuracy']:.3f}."]
    lines += ["","## Product signals",""]
    for game,g in topics.groupby("game"):
        row=g.sort_values("rate",ascending=False).iloc[0]
        lines.append(f"- **{game}:** most frequent tracked theme: {row.topic} ({row.mentions:,} mentions; {row.rate:.1%} of negative reviews). Investigate with representative player research before prioritizing changes.")
    lines += ["","Keyword matches are exploratory, overlap, and miss non-English expressions. They do not measure verified complaint prevalence.","",
              "## Experiment planning","","| Game | Observed baseline | Target lift | Required reviews per arm |","|---|---:|---:|---:|"]
    for row in summary.get("experiment_design",[]):
        lines.append(f"| {row['game']} | {row['observed_review_rate']:.1%} | +3 pp | {row['required_per_arm']:,} |")
    lines += ["","Planning assumptions: independent binary observations, equal arms, two-sided alpha 0.05, 80% power. Review data contain no randomized assignments; this is not an actual A/B test.","",
              "## Release analysis",""]
    event=summary.get("event_study",{})
    if event.get("status")=="descriptive only":
        lines.append(f"CS2 launch (2023-09-27): {event['before_n']:,} before and {event['after_n']:,} after; observed difference {100*event['difference']:+.2f} pp. Not causal.")
    else:
        lines.append("The CS2 launch window is not sufficiently covered by this sample. No release effect is reported.")
    lines += ["","See provenance.json for the source and dataset version. Historical reviews are not current market measurements."]
    path.write_text("\n".join(lines)+"\n",encoding="utf-8")
