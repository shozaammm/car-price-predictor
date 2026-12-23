"""new_price.py: add each car's NEW ex-showroom price as a feature (premium cars only).

Dealers value a used car as "what's left of its new price". The new prices come from the sister
project Chassis Code (Autocar India, read December 2026). They are TODAY's prices, while the used
cars were sold new in earlier years, so this is a segment signal ("a 7 Series costs about 3x an X1"),
not that car's real original price. Models we can't match get a blank, which the model fills in.
"""

import json
from pathlib import Path

CARS = Path.home() / "chassis-code" / "docs" / "data" / "cars.json"

# (dataset brand, dataset model) -> (Chassis Code brand, Chassis Code model name)
MATCH = {
    ("Audi", "A4"): ("Audi", "A4"), ("Audi", "A6"): ("Audi", "A6"), ("Audi", "Q7"): ("Audi", "Q7"),
    ("BMW", "3"): ("BMW", "3 Series"), ("BMW", "5"): ("BMW", "5 Series"), ("BMW", "7"): ("BMW", "7 Series"),
    ("BMW", "X1"): ("BMW", "X1"), ("BMW", "X3"): ("BMW", "X3"), ("BMW", "X5"): ("BMW", "X5"),
    ("Mercedes-Benz", "C-Class"): ("Mercedes-Benz", "C-Class"), ("Mercedes-Benz", "E-Class"): ("Mercedes-Benz", "E-Class"),
    ("Mercedes-Benz", "S-Class"): ("Mercedes-Benz", "S-Class"), ("Mercedes-Benz", "GLS"): ("Mercedes-Benz", "GLS"),
    ("Mercedes-Benz", "GL-Class"): ("Mercedes-Benz", "GLS"),        # the GL was renamed GLS
    ("Porsche", "Cayenne"): ("Porsche", "Cayenne"), ("Porsche", "Macan"): ("Porsche", "Macan"),
    ("Porsche", "Panamera"): ("Porsche", "Panamera"), ("Volvo", "XC60"): ("Volvo", "XC60"),
    ("Volvo", "XC90"): ("Volvo", "XC90"), ("Lexus", "ES"): ("Lexus", "ES"), ("Lexus", "NX"): ("Lexus", "NX"),
}


def new_prices(path=CARS) -> dict:
    """(brand, model) -> lowest current ex-showroom price in lakh."""
    cars = json.loads(Path(path).read_text())["cars"]
    found = {(c["brand"], c["name"]): c["india"]["low"] for c in cars if (c.get("india") or {}).get("low")}
    return {ours: found[theirs] for ours, theirs in MATCH.items() if theirs in found}


def add_new_price(df, path=CARS):
    prices = new_prices(path)
    df = df.copy()
    df["new_price_lakh"] = [prices.get((b, m)) for b, m in zip(df["brand"], df["model"])]
    df["new_price_lakh"] = df["new_price_lakh"].astype(float)
    return df
