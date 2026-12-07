import duckdb
import pandas as pd
from .ingest import COLUMNS

def validate(frame):
    if not set(COLUMNS).issubset(frame.columns):
        raise ValueError("Missing review columns")
    frame = frame[COLUMNS].copy()
    frame.timestamp = pd.to_datetime(frame.timestamp, utc=True, errors="raise")
    frame.text = frame.text.fillna("").astype(str)
    if frame.empty or frame[["app_id","game","review_id","timestamp","source"]].isna().any().any():
        raise ValueError("Empty dataset or missing keys")
    if not frame.positive.isin([0,1]).all() or not frame.source.isin(["steam","steam_archive","synthetic"]).all():
        raise ValueError("Invalid labels or source")
    if frame.source.nunique() != 1:
        raise ValueError("Never mix synthetic and live observations")
    return frame.drop_duplicates(["app_id","review_id"]).reset_index(drop=True)

def build(frame, database):
    frame = validate(frame)
    with duckdb.connect(str(database)) as conn:
        conn.execute("SET TimeZone='UTC'")
        conn.register("incoming", frame)
        conn.execute("CREATE OR REPLACE TABLE reviews AS SELECT * FROM incoming")
        conn.execute("""CREATE OR REPLACE VIEW daily_metrics AS
          SELECT game, CAST(timestamp AS DATE) AS day, count(*) AS reviews,
                 sum(positive) AS positive_reviews, avg(positive) AS positive_rate,
                 avg(playtime_hours) AS mean_playtime_hours
          FROM reviews GROUP BY game, day""")

def daily(database):
    with duckdb.connect(str(database), read_only=True) as conn:
        return conn.execute("SELECT * FROM daily_metrics ORDER BY game, day").df()
