"""make_demo_data.py: make a FAKE used-car file so the whole pipeline runs before real data arrives.

The rows are invented by a formula (a car loses ~12% a year, more with high km, plus noise),
so a model trained on them only proves the code works. It says nothing about the real market.
Never quote numbers from this file in a CV or README. Step 1 of NEXT_STEPS.md swaps in real data.

The starting (new) prices are real Indian ex-showroom prices from the sister project
Chassis Code (Autocar India, December 2026). The columns copy the public CarDekho dataset,
so the same code reads both.

Run:  .venv/bin/python scripts/make_demo_data.py
"""

import random
from pathlib import Path

import pandas as pd

# brand, model, new price (lakh), fuel, engine cc, power bhp, seats
MODELS = [
    ("BMW", "3 Series", 62.7, "Petrol", 1998, 190, 5), ("BMW", "5 Series", 77.0, "Petrol", 1998, 258, 5),
    ("BMW", "X1", 50.9, "Diesel", 1995, 150, 5), ("BMW", "X5", 96.9, "Diesel", 2993, 286, 5),
    ("Mercedes-Benz", "C-Class", 61.2, "Petrol", 1496, 204, 5), ("Mercedes-Benz", "E-Class", 82.0, "Diesel", 1993, 197, 5),
    ("Mercedes-Benz", "GLA", 51.8, "Petrol", 1332, 163, 5), ("Mercedes-Benz", "GLE", 100.0, "Diesel", 2999, 367, 5),
    ("Audi", "A4", 46.88, "Petrol", 1984, 204, 5), ("Audi", "Q5", 65.55, "Petrol", 1984, 249, 5),
    ("Audi", "Q7", 87.17, "Petrol", 2995, 335, 7), ("Volvo", "XC60", 68.9, "Petrol", 1969, 250, 5),
    ("Land Rover", "Range Rover Velar", 81.0, "Diesel", 1997, 204, 5), ("Porsche", "Macan", 91.09, "Petrol", 1984, 265, 5),
]


def main(rows=3000, seed=7, path=None):
    rng = random.Random(seed)
    out = []
    for _ in range(rows):
        brand, model, new, fuel, cc, bhp, seats = rng.choice(MODELS)
        age = rng.randint(0, 10)
        km = max(500, int(rng.gauss(11_000, 4_000) * max(age, 0.3)))
        value = new * 0.88 * 0.88 ** age * (1 - min(km, 200_000) / 1_000_000) * rng.lognormvariate(0, 0.08)
        out.append({"car_name": f"{brand} {model}", "brand": brand, "model": model, "vehicle_age": age,
                    "km_driven": km, "seller_type": rng.choice(["Dealer", "Individual"]),
                    "fuel_type": fuel, "transmission_type": "Automatic", "mileage": round(rng.uniform(9, 17), 1),
                    "engine": cc, "max_power": bhp, "seats": seats, "selling_price": int(value * 100_000)})
    path = Path(path or Path(__file__).resolve().parent.parent / "data" / "SYNTHETIC_demo_used_cars.csv")
    pd.DataFrame(out).to_csv(path, index=False)
    print("wrote", len(out), "fake rows to", path.name)


if __name__ == "__main__":
    main()
