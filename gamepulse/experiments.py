"""Randomized experiment planning and explicitly observational event studies."""
import numpy as np
import pandas as pd
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize, proportions_ztest, confint_proportions_2indep

def sample_size(baseline=.7, lift=.03, alpha=.05, power=.8):
    if not 0 < baseline < 1 or not 0 < baseline+lift < 1 or lift == 0:
        raise ValueError("Invalid baseline or lift")
    effect = abs(proportion_effectsize(baseline+lift, baseline))
    return int(np.ceil(NormalIndPower().solve_power(effect_size=effect, alpha=alpha,
                  power=power, ratio=1, alternative="two-sided")))

def ab_test(control_success, control_n, treatment_success, treatment_n):
    if min(control_n,treatment_n)<=0 or not 0<=control_success<=control_n or not 0<=treatment_success<=treatment_n:
        raise ValueError("Invalid experiment counts")
    if control_success+treatment_success in (0,control_n+treatment_n):
        raise ValueError("No outcome variation")
    z,p = proportions_ztest([treatment_success,control_success],[treatment_n,control_n])
    low,high = confint_proportions_2indep(treatment_success,treatment_n,control_success,control_n,
                                         method="newcomb",compare="diff")
    return {"absolute_lift":treatment_success/treatment_n-control_success/control_n,
            "ci95":[float(low),float(high)],"z":float(z),"p_value":float(p)}

def event_study(reviews, game, event_date, window=14):
    """Descriptive difference in review rates, not a causal effect."""
    event = pd.Timestamp(event_date)
    event = event.tz_localize("UTC") if event.tzinfo is None else event.tz_convert("UTC")
    x = reviews[reviews.game==game]
    pre = x[(x.timestamp>=event-pd.Timedelta(days=window))&(x.timestamp<event)]
    post = x[(x.timestamp>=event)&(x.timestamp<event+pd.Timedelta(days=window))]
    if min(len(pre),len(post))==0:
        return {"status":"insufficient observations"}
    return {"status":"descriptive only","before_n":len(pre),"after_n":len(post),
            "before_rate":float(pre.positive.mean()),"after_rate":float(post.positive.mean()),
            "difference":float(post.positive.mean()-pre.positive.mean())}

def demo_experiment(seed=42):
    n = sample_size()
    rng = np.random.default_rng(seed)
    return {"source":"synthetic randomized experiment","required_per_arm":n,
            **ab_test(int(rng.binomial(n,.7)),n,int(rng.binomial(n,.73)),n)}
