"""web.py: the backend for the web interface in web/.

Run:  .venv/bin/uvicorn web:app --port 8601     then open http://localhost:8601
It only needs the trained model (models/model.joblib).
"""

import json
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles

from price import catalog, photos
from price.data import CURRENT_YEAR

ROOT = Path(__file__).resolve().parent
app = FastAPI(title="Used car price")


@lru_cache(maxsize=1)
def saved():
    path = ROOT / "models" / "model.joblib"
    if not path.exists():
        raise HTTPException(503, "No trained model yet. Run: .venv/bin/python -m price.train data/cardekho_dataset.csv")
    bundle = joblib.load(path)          # only ever load a model you trained yourself
    if not bundle.get("catalog"):
        raise HTTPException(503, "The model is from an older version. Train it again.")
    return bundle


def predict(rows: list[dict]) -> list[float]:
    bundle = saved()
    guess = bundle["model"].predict(pd.DataFrame(rows)[bundle["features"]])
    return [round(float(x), 2) for x in np.exp(guess)]


@app.get("/api/options")
def options():
    cars = saved()["catalog"]
    metrics = json.loads((ROOT / "models" / "metrics.json").read_text())
    return {
        "cars": {b: {m: {"count": info["count"], "variants": [catalog.label(v) for v in info["variants"]]}
                     for m, info in models.items()} for b, models in cars.items()},
        "sellers": saved()["choices"].get("seller", []),
        "metrics": {k: metrics[k] for k in ("rows", "test_rows", "best", "results", "unseen_models")},
    }


@app.get("/api/price")
def price(brand: str, model: str, variant: int = Query(0, ge=0), age: int = Query(4, ge=1, le=15),
          km: int = Query(40_000, ge=0, le=300_000), seller: str = "Dealer"):
    info = saved()["catalog"].get(brand, {}).get(model)
    if not info or variant >= len(info["variants"]):
        raise HTTPException(404, "That car isn't in the data.")
    car = {"brand": brand, "model": model, **info["variants"][variant], "seller": seller}
    per_year = km / age
    ages = list(range(1, 16))
    changes = [("20,000 km more", {"km": km + 20_000, "age": age}),
               ("One year older", {"km": km, "age": age + 1}),
               ("Half the kilometres", {"km": km // 2, "age": age})]
    rows = ([{**car, "age": age, "km": km}]
            + [{**car, "age": a, "km": int(per_year * a)} for a in ages]
            + [{**car, **change} for _, change in changes])
    values = predict(rows)
    now, curve, others = values[0], values[1:1 + len(ages)], values[1 + len(ages):]
    metrics = json.loads((ROOT / "models" / "metrics.json").read_text())
    miss = metrics["results"][metrics["best"]]["mape"]
    similar = info["by_age"].get(age)
    return {
        "price": now,
        "low": round(now * (1 - miss), 2), "high": round(now * (1 + miss), 2), "miss": miss,
        "curve": [{"age": a, "price": p} for a, p in zip(ages, curve)],
        "what_if": [{"label": label, "change": round(v - now, 2)} for (label, _), v in zip(changes, others)],
        "similar": {"median": similar[0], "listings": similar[1]} if similar else None,
        "listings": info["count"],
        "photo": photos.for_used_car(brand, model, CURRENT_YEAR - age),
    }


if (photos.CHASSIS / "img").exists():
    app.mount("/photos", StaticFiles(directory=photos.CHASSIS / "img"), name="photos")
app.mount("/", StaticFiles(directory=ROOT / "web", html=True), name="page")
