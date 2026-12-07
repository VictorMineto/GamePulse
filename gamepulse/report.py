"""Generate reproducible figures and machine-readable metrics."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .analysis import forecast, forecast_metrics, topic_rates, text_classifier, wilson
from .experiments import demo_experiment, sample_size, event_study
from .warehouse import daily

def report(reviews, database, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    source = reviews.source.iloc[0]
    label = {"synthetic":"SYNTHETIC DEMO","steam":"Live Steam reviews","steam_archive":"Historical Steam review archive"}[source]
    metrics = daily(database)
    predictions = forecast(metrics)
    topics = topic_rates(reviews)
    summary = {"source":source,"reviews":len(reviews),"games":[],
               "forecast":forecast_metrics(predictions),
               "text_classifier":text_classifier(reviews),
               "observation_start":str(reviews.timestamp.min()),"observation_end":str(reviews.timestamp.max())}
    if source == "synthetic":
        summary["experiment"] = demo_experiment()
    else:
        summary["experiment_design"] = [{"game":game,"observed_review_rate":float(g.positive.mean()),
            "hypothetical_lift":.03,"required_per_arm":sample_size(float(g.positive.mean()),.03),
            "note":"Planning only; no randomized intervention observed"}
            for game,g in reviews.groupby("game") if 0 < g.positive.mean() < .97]
        summary["event_study"] = {"game":"Counter-Strike 2","event_date":"2023-09-27",
            **event_study(reviews,"Counter-Strike 2","2023-09-27")}
    for game, g in reviews.groupby("game"):
        n, k = len(g), int(g.positive.sum())
        summary["games"].append({"game":game,"reviews":n,"positive_rate":k/n,
                                 "wilson_ci95":wilson(k,n),"start":str(g.timestamp.min()),"end":str(g.timestamp.max())})
    (output/"metrics.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    metrics.to_csv(output/"daily.csv",index=False)
    if source != "synthetic":
        from .publish import write_summary
        write_summary(summary,topics,output/"FINDINGS.md")
    predictions.to_csv(output/"forecast.csv",index=False)
    topics.to_csv(output/"topics.csv",index=False)
    plt.style.use("dark_background")
    fig, axes = plt.subplots(2,2,figsize=(14,9),layout="constrained")
    fig.patch.set_facecolor("#101827")
    for ax in axes.flat:
        ax.set_facecolor("#172236")
        ax.grid(alpha=.15)
        ax.spines[["top","right"]].set_visible(False)
    colors = ["#55c2ff","#67e8b0","#f5b96c"]
    for i,(game,g) in enumerate(metrics.groupby("game")):
        g = g.sort_values("day")
        rate = g.positive_reviews.rolling(7,min_periods=1).sum()/g.reviews.rolling(7,min_periods=1).sum()
        axes[0,0].plot(g.day,100*rate,label=game,color=colors[i%3])
        axes[0,1].plot(g.day,g.reviews,label=game,color=colors[i%3],alpha=.85)
    axes[0,0].set(title="Recommendation rate | 7 observed days",ylabel="% positive")
    axes[0,1].set(title="Review activity",ylabel="Reviews per day")
    axes[0,0].legend(frameon=False)
    if not topics.empty:
        topics.pivot(index="topic",columns="game",values="rate").mul(100).plot.barh(ax=axes[1,0],color=colors)
        axes[1,0].set(xlabel="% of negative reviews",ylabel="",title="Feedback themes (keyword mentions)")
        axes[1,0].legend(frameon=False,fontsize=8)
    if not predictions.empty:
        game = "PUBG" if "PUBG" in predictions.game.values else predictions.game.iloc[0]
        g = predictions[predictions.game==game]
        axes[1,1].plot(g.day,100*g.actual,label="Observed",color="#aab8ca",alpha=.7)
        axes[1,1].plot(g.day,100*g.prediction,label="Ridge",color="#55c2ff")
        axes[1,1].plot(g.day,100*g.baseline,label="Persistence",color="#f5b96c",alpha=.7)
        axes[1,1].legend(frameon=False)
        axes[1,1].set(title=f"One-day forecast | {game}",ylabel="% positive")
    else:
        axes[1,1].text(.5,.5,"Insufficient daily history",ha="center",transform=axes[1,1].transAxes)
    for ax in [axes[0,0],axes[0,1],axes[1,1]]:
        ax.tick_params(axis="x",labelrotation=25)
    fig.suptitle(f"GAMEPULSE  /  Player feedback intelligence\n{label} | {len(reviews):,} reviews",fontsize=19)
    fig.savefig(output/"dashboard.png",dpi=150,facecolor=fig.get_facecolor())
    plt.close(fig)
    return summary
