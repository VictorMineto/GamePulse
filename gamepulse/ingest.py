import time
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

GAMES = {578080: "PUBG", 1172470: "Apex Legends", 730: "Counter-Strike 2"}
COLUMNS = ["app_id", "game", "review_id", "timestamp", "positive", "text", "playtime_hours", "source"]

def collect(app_id, pages=20, pause=1.0):
    if pages < 1 or pause < 1:
        raise ValueError("Invalid collection budget")
    rows, cursor = [], "*"
    with requests.Session() as session:
        session.mount("https://", HTTPAdapter(max_retries=Retry(total=4, backoff_factor=2,
            status_forcelist=[429, 500, 502, 503, 504], allowed_methods=["GET"])))
        for _ in range(pages):
            response = session.get(f"https://store.steampowered.com/appreviews/{app_id}",
                params={"json": 1, "filter": "recent", "language": "english",
                        "purchase_type": "all", "num_per_page": 100, "cursor": cursor},
                timeout=30)
            response.raise_for_status()
            try:
                payload = response.json()
            except ValueError as exc:
                raise RuntimeError(f"Steam returned non-JSON for app {app_id}; use the documented historical archive if necessary") from exc
            if payload.get("success") != 1:
                raise RuntimeError("Steam returned an unsuccessful response")
            reviews = payload.get("reviews", [])
            for r in reviews:
                rows.append(dict(app_id=app_id, game=GAMES.get(app_id, str(app_id)),
                    review_id=str(r["recommendationid"]),
                    timestamp=pd.to_datetime(r["timestamp_created"], unit="s", utc=True),
                    positive=int(r["voted_up"]), text=r.get("review", ""),
                    playtime_hours=r.get("author", {}).get("playtime_at_review", 0)/60,
                    source="steam"))
            next_cursor = payload.get("cursor")
            if not reviews or not next_cursor or next_cursor == cursor:
                break
            cursor = next_cursor
            time.sleep(pause)
    return pd.DataFrame(rows, columns=COLUMNS).drop_duplicates(["app_id", "review_id"])

def demo(seed=42, days=180, per_day=35):
    """Synthetic fixture, not a measurement of actual players."""
    import numpy as np
    rng = np.random.default_rng(seed)
    rows = []
    pos = ["great gameplay and smooth performance", "fun matches with friends",
           "excellent gunplay and satisfying teamwork"]
    neg = ["cheating ruins matches", "crashes and low frame rate",
           "matchmaking is unfair", "weapon balance feels wrong"]
    for i, (app, game) in enumerate(GAMES.items()):
        for day in range(days):
            p = np.clip(.78-.05*i+.035*np.sin(day/10)-.18*(app == 578080 and 90 <= day < 110), .05, .95)
            for j in range(per_day):
                y = int(rng.random() < p)
                rows.append((app, game, f"demo-{app}-{day}-{j}",
                    pd.Timestamp("2025-01-01", tz="UTC")+pd.Timedelta(days=day, minutes=j),
                    y, rng.choice(pos if y else neg), float(rng.gamma(2,20)), "synthetic"))
    return pd.DataFrame(rows, columns=COLUMNS)
