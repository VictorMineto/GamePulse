"""Import a pinned public historical Steam review dataset without fabricating fields."""
from pathlib import Path
import hashlib
import json
import pandas as pd
import requests
from .ingest import GAMES, COLUMNS

REVISION = "6b8f106dd6ebcf5b01d5870da612a5e1d3028136"
URL = f"https://huggingface.co/datasets/rexarski/Steam_Reviews_980k/resolve/{REVISION}/reviews.csv"
FIELDS = ["recommendation_id", "appid", "review", "timestamp_created", "voted_up"]

def download(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".part")
    with requests.get(URL, stream=True, timeout=(30,120)) as response:
        response.raise_for_status()
        with temporary.open("wb") as stream:
            for chunk in response.iter_content(chunk_size=1024*1024):
                if chunk:
                    stream.write(chunk)
    temporary.replace(path)
    return path

def import_archive(path):
    rows = []
    for chunk in pd.read_csv(path, usecols=FIELDS, dtype={"recommendation_id":"string"},
                             chunksize=50000):
        x = chunk[chunk.appid.isin(GAMES)].copy()
        if x.empty:
            continue
        label = x.voted_up.astype(str).str.lower().map({"true":1,"false":0,"1":1,"0":0})
        if label.isna().any():
            raise ValueError("Unexpected archive recommendation label")
        rows.append(pd.DataFrame({"app_id":x.appid.astype(int),"game":x.appid.map(GAMES),
            "review_id":x.recommendation_id, "timestamp":pd.to_datetime(x.timestamp_created,unit="s",utc=True),
            "positive":label.astype(int), "text":x.review.fillna(""), "playtime_hours":float("nan"),
            "source":"steam_archive"}))
    if not rows:
        raise ValueError("No matching Steam reviews in archive")
    frame = pd.concat(rows,ignore_index=True)[COLUMNS].drop_duplicates(["app_id","review_id"])
    if set(frame.app_id)!=set(GAMES):
        raise ValueError("Archive does not cover all target games")
    return frame

def provenance(path, frame):
    digest=hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            digest.update(chunk)
    return {"source":"rexarski/Steam_Reviews_980k","revision":REVISION,"url":URL,
            "sha256":digest.hexdigest(),"sampling":"All available archive rows for the three app IDs; language not recorded",
            "playtime_available":False,"start_utc":str(frame.timestamp.min()),
            "end_utc":str(frame.timestamp.max()),"reviews":len(frame)}
