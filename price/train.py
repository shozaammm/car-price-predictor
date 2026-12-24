"""train.py: train three price models, score them on cars they never saw, keep the best.

  1. Baseline: "the median price of the same model at the same age". No ML at all.
     Any real model must beat this, or it's useless.
  2. Ridge: a straight-line model (one weight per feature). Easy to explain.
  3. Gradient boosting: hundreds of small decision trees, each fixing the last one's mistakes.
     Usually the strongest on tables like this.

Two tricks worth knowing:
  - We predict log(price), not price. A 10% error on a ₹2 crore car and on a ₹20 lakh car
    then count the same, instead of the expensive cars dominating.
  - Test set = 20% of rows hidden before training. The score on those is the honest one.

Run:  .venv/bin/python -m price.train data/your_file.csv
"""

import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, r2_score
from sklearn.base import clone
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from . import catalog
from .data import CATEGORIES, NUMBERS, load

PREMIUM = ["BMW", "Mercedes-Benz", "Audi", "Jaguar", "Land Rover", "Porsche", "Volvo", "Mini", "Lexus"]


class MedianBaseline:
    """Median price for the same (model, age); falls back to same model, then everyone."""

    def fit(self, X, y):
        d = X.assign(y=np.asarray(y))
        self.by_model_age = d.groupby(["model", "age"])["y"].median().to_dict() if "model" in d else {}
        self.by_model = d.groupby("model")["y"].median().to_dict() if "model" in d else {}
        self.overall = float(np.median(y))
        return self

    def predict(self, X):
        out = []
        for _, row in X.iterrows():
            key = (row.get("model"), row.get("age"))
            out.append(self.by_model_age.get(key, self.by_model.get(row.get("model"), self.overall)))
        return np.array(out)


def _features(df):
    cats = [c for c in CATEGORIES if c in df]
    nums = [c for c in NUMBERS if c in df]
    return cats, nums


def _prep(cats, nums, scale):
    num_steps = [SimpleImputer(strategy="median")] + ([StandardScaler()] if scale else [])
    return ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=5, sparse_output=False), cats),
        ("num", make_pipeline(*num_steps), nums),
    ])


def score(y_true, y_pred):
    return {"mae_lakh": round(mean_absolute_error(y_true, y_pred), 2),
            "mape": round(mean_absolute_percentage_error(y_true, y_pred), 3),
            "r2": round(r2_score(y_true, y_pred), 3)}


def train(df: pd.DataFrame, out_dir="models", seed=42):
    cats, nums = _features(df)
    X, y = df[cats + nums], df["price_lakh"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=seed)

    models = {
        "baseline": MedianBaseline(),
        "ridge": make_pipeline(_prep(cats, nums, scale=True), Ridge(alpha=1.0)),
        "boosting": make_pipeline(_prep(cats, nums, scale=False),
                                  HistGradientBoostingRegressor(max_iter=400, learning_rate=0.06, random_state=seed)),
    }
    results = {}
    for name, model in models.items():
        if name == "baseline":
            model.fit(X_tr, y_tr)
            pred = model.predict(X_te)
        else:
            model.fit(X_tr, np.log(y_tr))
            pred = np.exp(model.predict(X_te))
        results[name] = score(y_te, pred)

    best = min(("ridge", "boosting"), key=lambda n: results[n]["mae_lakh"])

    # Harder test: hide whole car models (every Creta, every X1...) and predict them.
    # This is "a car type it has never seen", closer to a brand-new listing.
    unseen = {}
    if "model" in df and df["model"].nunique() >= 10:
        tr, te = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed).split(X, y, df["model"]))
        for name in ("ridge", "boosting"):
            m = clone(models[name]).fit(X.iloc[tr], np.log(y.iloc[tr]))
            unseen[name] = score(y.iloc[te], np.exp(m.predict(X.iloc[te])))

    # The 10 biggest misses on the normal test set: where to look next.
    pred = np.exp(models[best].predict(X_te))
    miss = (df.loc[X_te.index].assign(predicted=pred.round(2), off_by=(pred - y_te).abs().round(2))
            .sort_values("off_by", ascending=False).head(10))
    worst = miss[[c for c in ("brand", "model", "age", "km", "price_lakh", "predicted", "off_by") if c in miss]]

    Path(out_dir).mkdir(exist_ok=True)
    joblib.dump({"model": models[best], "features": cats + nums, "log_target": True,
                 "choices": {c: sorted(df[c].unique().tolist()) for c in cats},
                 "catalog": catalog.build(df)}, Path(out_dir) / "model.joblib")
    report = {"rows": len(df), "test_rows": len(X_te), "best": best, "results": results,
              "unseen_models": unseen, "worst": worst.to_dict(orient="records")}
    (Path(out_dir) / "metrics.json").write_text(json.dumps(report, indent=1, default=float))
    return report


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = args[0] if args else "data/SYNTHETIC_demo_used_cars.csv"
    df = load(path)
    if "--premium" in sys.argv:
        df = df[df["brand"].isin(PREMIUM)].reset_index(drop=True)
    if "--new-price" in sys.argv:
        from .new_price import add_new_price
        df = add_new_price(df)
        print(f"new price known for {df['new_price_lakh'].notna().mean():.0%} of cars")
    report = train(df, out_dir="models/" + "-".join(a[2:] for a in sys.argv if a.startswith("--")) if any(a.startswith("--") for a in sys.argv) else "models")
    print(f"{report['rows']} cars, tested on {report['test_rows']} it never saw\n")
    print(f"{'model':10} {'avg error (lakh)':>17} {'avg error %':>12} {'R²':>6}")
    for name, r in report["results"].items():
        print(f"{name:10} {r['mae_lakh']:>17} {r['mape']:>12.1%} {r['r2']:>6}")
    for name, r in report["unseen_models"].items():
        print(f"{name + '*':10} {r['mae_lakh']:>17} {r['mape']:>12.1%} {r['r2']:>6}")
    if report["unseen_models"]:
        print("* = tested on car models it never saw at all")
    print(f"\nsaved the {report['best']} model")
    if "SYNTHETIC" in path:
        print("NOTE: fake demo data. These numbers only prove the code runs.")
