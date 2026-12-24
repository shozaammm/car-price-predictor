"""Offline tests. Run: .venv/bin/python -m pytest -q"""

from pathlib import Path

import pandas as pd

from price.data import load
from price.train import train


def test_load_handles_cardekho_columns(tmp_path):
    f = tmp_path / "cars.csv"
    pd.DataFrame({"car_name": ["BMW X1"], "brand": ["BMW"], "model": ["X1"], "vehicle_age": [3],
                  "km_driven": [30000], "fuel_type": ["Diesel"], "engine": ["1995 CC"],
                  "max_power": ["150 bhp"], "seats": [5], "selling_price": [3_500_000]}).to_csv(f, index=False)
    df = load(f)
    assert df.loc[0, "price_lakh"] == 35.0 and df.loc[0, "engine_cc"] == 1995 and df.loc[0, "power_bhp"] == 150


def test_load_turns_year_into_age_and_splits_name(tmp_path):
    f = tmp_path / "old.csv"
    pd.DataFrame({"name": ["Audi A4 2.0 TDI"], "year": [2020], "km_driven": [50000],
                  "fuel": ["Diesel"], "selling_price": [2_200_000]}).to_csv(f, index=False)
    df = load(f)
    assert df.loc[0, "age"] == 6 and df.loc[0, "brand"] == "Audi" and df.loc[0, "model"] == "A4"


def test_training_beats_the_baseline_on_demo_data(tmp_path):
    from scripts.make_demo_data import main as make
    make(rows=800, path=tmp_path / "demo.csv")
    report = train(load(tmp_path / "demo.csv"), out_dir=tmp_path)
    r = report["results"]
    assert r[report["best"]]["mae_lakh"] < r["baseline"]["mae_lakh"]
    assert (tmp_path / "model.joblib").exists()


def test_web_app_shows_a_price():
    from streamlit.testing.v1 import AppTest
    if not Path("models/model.joblib").exists():        # fresh clone: train on demo data first
        from scripts.make_demo_data import main as make
        make()
        train(load("data/SYNTHETIC_demo_used_cars.csv"))
    app = AppTest.from_file("../app.py", default_timeout=60).run()
    assert not app.exception
    assert app.metric and app.metric[0].value.startswith("₹")


def test_new_price_matches_models_and_leaves_others_blank(tmp_path):
    import json
    from price.new_price import add_new_price
    cars = tmp_path / "cars.json"
    cars.write_text(json.dumps({"cars": [{"brand": "BMW", "name": "X1", "india": {"low": 50.9}},
                                         {"brand": "Mercedes-Benz", "name": "GLS", "india": {"low": 137.5}}]}))
    df = pd.DataFrame({"brand": ["BMW", "Mercedes-Benz", "Maruti"], "model": ["X1", "GL-Class", "Alto"]})
    out = add_new_price(df, path=cars)
    assert out["new_price_lakh"].tolist()[:2] == [50.9, 137.5] and pd.isna(out["new_price_lakh"][2])


def test_catalog_only_offers_real_cars():
    from price import catalog
    df = pd.DataFrame({"brand": ["BMW", "Maruti"], "model": ["X1", "Alto"], "engine_cc": [1995.0, 796.0],
                       "power_bhp": [190.0, 47.0], "fuel": ["Diesel", "Petrol"], "transmission": ["Automatic", "Manual"],
                       "seats": [5.0, 5.0], "age": [3, 5], "price_lakh": [30.0, 2.0]})
    cars = catalog.build(df)
    assert list(cars["BMW"]) == ["X1"] and "Alto" not in cars["BMW"]
    assert catalog.label(cars["BMW"]["X1"]["variants"][0]) == "2.0 L Diesel, 190 bhp, Automatic, 5 seats"
    assert cars["BMW"]["X1"]["by_age"][3] == [30.0, 1]
