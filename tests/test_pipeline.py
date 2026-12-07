import numpy as np
import pandas as pd
import pytest
from gamepulse.ingest import demo, collect
from gamepulse.warehouse import validate, build, daily
from gamepulse.analysis import forecast, forecast_metrics, wilson, topic_rates, text_classifier
from gamepulse.experiments import sample_size, ab_test, event_study
from gamepulse.report import report
from fastapi.testclient import TestClient
from gamepulse.api import app

def test_warehouse(tmp_path):
    frame=demo(days=45,per_day=10)
    db=tmp_path/"test.duckdb"
    build(pd.concat([frame,frame]),db)
    d=daily(db)
    assert d.reviews.sum()==len(frame)
    assert d.positive_rate.between(0,1).all()
    assert len(d)==135
    assert len(topic_rates(frame))==12
    frame.loc[0,"source"]="steam"
    with pytest.raises(ValueError,match="mix"):
        validate(frame)

def test_forecast():
    frame=pd.DataFrame({"game":"A","day":pd.date_range("2025-01-01",periods=90),
                        "positive_rate":.7+.05*np.sin(np.arange(90)/8)})
    p=forecast(frame)
    assert not p.empty
    assert p.prediction.between(0,1).all()
    assert p.day.min()>frame.day.iloc[60]
    assert forecast_metrics(p)[0]["ridge_mae"]>=0
    modified=frame.copy()
    modified.loc[89,"positive_rate"]=.1
    assert forecast(modified).prediction.tolist()==pytest.approx(p.prediction.tolist())

def test_statistics():
    low,high=wilson(70,100)
    assert low<.7<high
    assert sample_size(lift=.01)>sample_size(lift=.03)
    result=ab_test(700,1000,760,1000)
    assert result["absolute_lift"]==pytest.approx(.06)
    assert result["p_value"]<.01
    assert result["ci95"][0]>0

def test_event():
    result=event_study(demo(), "PUBG","2025-04-01")
    assert result["status"]=="descriptive only"
    assert result["difference"]<0

def test_text_duplicates():
    assert text_classifier(demo())["status"]=="insufficient novel test texts"

def test_report_and_api(tmp_path,monkeypatch):
    frame=demo(days=45,per_day=10)
    db=tmp_path/"test.duckdb"
    build(frame,db)
    result=report(frame,db,tmp_path/"reports")
    assert result["source"]=="synthetic"
    assert (tmp_path/"reports/dashboard.png").stat().st_size>1000
    monkeypatch.setenv("GAMEPULSE_DB",str(db))
    client=TestClient(app)
    assert client.get("/health").json()["database_ready"]
    assert client.get("/metrics",params={"game":"PUBG"}).json()[0]["reviews"]==450
    assert client.get("/metrics",params={"game":"' OR 1=1 --"}).json()==[]

def test_ingestion(monkeypatch):
    import requests
    class Response:
        def raise_for_status(self): pass
        def json(self):
            return {"success":1,"cursor":"*","reviews":[{"recommendationid":"1",
                "timestamp_created":1700000000,"voted_up":True,"review":"fun",
                "author":{"steamid":"private","playtime_at_review":120}}]}
    monkeypatch.setattr(requests.Session,"get",lambda *a,**kw:Response())
    result=collect(578080)
    assert len(result)==1
    assert result.iloc[0].playtime_hours==2
    assert "steamid" not in result.columns
