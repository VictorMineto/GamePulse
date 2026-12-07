"""Time-aware predictive evaluation and exploratory feedback analysis."""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score, f1_score, mean_absolute_error
from scipy.stats import norm

TOPICS = {"cheating": r"\b(cheat\w*|hack\w*|aimbot)\b",
          "performance": r"\b(crash\w*|lag\w*|fps|stutter\w*|frame rate)\b",
          "matchmaking": r"\b(matchmaking|sbmm|queue\w*)\b",
          "balance": r"\b(balance\w*|overpowered|nerf\w*)\b"}

def topic_rates(reviews):
    negative = reviews[reviews.positive == 0]
    rows = []
    for game, group in negative.groupby("game"):
        for topic, regex in TOPICS.items():
            n = int(group.text.str.contains(regex, case=False, regex=True).sum())
            rows.append(dict(game=game, topic=topic, mentions=n, negative_reviews=len(group),
                             rate=n/len(group)))
    return pd.DataFrame(rows, columns=["game","topic","mentions","negative_reviews","rate"])

def text_classifier(reviews):
    """Predict recommendation from text; hold out the latest 20% of dates."""
    dates = reviews.timestamp.dt.floor("D")
    unique = sorted(dates.unique())
    if len(unique) < 10:
        return {"status": "insufficient dates"}
    cutoff = unique[int(.8*len(unique))]
    train, test = reviews[dates < cutoff], reviews[dates >= cutoff]
    if train.positive.nunique() < 2 or test.positive.nunique() < 2:
        return {"status": "insufficient label diversity"}
    # Remove repeated exact texts across the split.
    test = test[~test.text.isin(train.text)]
    if test.empty or test.positive.nunique() < 2:
        return {"status": "insufficient novel test texts"}
    model = make_pipeline(TfidfVectorizer(ngram_range=(1,2), min_df=2, max_features=40000),
                          LogisticRegression(max_iter=1000, class_weight="balanced"))
    try:
        model.fit(train.text, train.positive)
    except ValueError as exc:
        return {"status": f"cannot fit text model: {exc}"}
    pred = model.predict(test.text)
    return {"status": "ok", "train": len(train), "test": len(test),
            "cutoff": str(cutoff), "macro_f1": float(f1_score(test.positive, pred, average="macro")),
            "balanced_accuracy": float(balanced_accuracy_score(test.positive,pred)),
            "majority_macro_f1": float(f1_score(test.positive, np.repeat(train.positive.mode().iloc[0],len(test)),average="macro"))}

def forecast(daily):
    """One-step rolling forecasts; past observations only, no interpolation across gaps."""
    results = []
    for game, group in daily.groupby("game"):
        s = group.assign(day=pd.to_datetime(group.day)).set_index("day").positive_rate.sort_index().asfreq("D")
        x = pd.DataFrame({"y":s, "lag1":s.shift(1), "lag7":s.shift(7),
                          "mean7":s.shift(1).rolling(7).mean(),
                          "weekday":s.index.dayofweek}, index=s.index).dropna()
        if len(x) < 30:
            continue
        split = int(len(x)*.8)
        train, test = x.iloc[:split], x.iloc[split:]
        features = ["lag1","lag7","mean7","weekday"]
        model = Ridge(alpha=1).fit(train[features],train.y)
        pred = np.clip(model.predict(test[features]),0,1)
        for day, y, p, naive in zip(test.index,test.y,pred,test.lag1):
            results.append(dict(game=game,day=day,actual=float(y),prediction=float(p),baseline=float(naive)))
    return pd.DataFrame(results,columns=["game","day","actual","prediction","baseline"])

def forecast_metrics(predictions):
    return [{"game":g,"n_test":len(x),"ridge_mae":float(mean_absolute_error(x.actual,x.prediction)),
             "naive_mae":float(mean_absolute_error(x.actual,x.baseline))}
            for g,x in predictions.groupby("game")]

def wilson(successes, n, alpha=.05):
    if n <= 0 or not 0 <= successes <= n:
        raise ValueError("Invalid counts")
    p, z = successes/n, norm.ppf(1-alpha/2)
    center = (p+z*z/(2*n))/(1+z*z/n)
    radius = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return max(0.,center-radius), min(1.,center+radius)
