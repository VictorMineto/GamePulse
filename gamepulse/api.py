"""Read-only aggregate analytics API; never serves raw review text."""
import os
from pathlib import Path
import duckdb
from fastapi import FastAPI, HTTPException

app = FastAPI(title="GamePulse",version="0.1.0")

@app.get("/health")
def health():
    return {"database_ready":Path(os.environ.get("GAMEPULSE_DB","data/gamepulse.duckdb")).is_file()}

@app.get("/metrics")
def metrics(game: str | None = None):
    path = Path(os.environ.get("GAMEPULSE_DB","data/gamepulse.duckdb"))
    if not path.is_file():
        raise HTTPException(503,"Run gamepulse analyze first")
    with duckdb.connect(str(path),read_only=True) as conn:
        sql = "SELECT game, count(*) AS reviews, avg(positive) AS positive_rate, any_value(source) AS source FROM reviews"
        params = []
        if game is not None:
            sql += " WHERE game=?"
            params.append(game)
        rows = conn.execute(sql+" GROUP BY game ORDER BY game",params).fetchall()
    return [{"game":g,"reviews":n,"positive_rate":p,"source":s} for g,n,p,s in rows]
