"""catalog.py: which cars really exist in the data, so the app never prices an impossible one.

Built during training and saved inside model.joblib:
  brand -> model -> {"variants": [...], "count": n, "by_age": {age: [median price, listings]}}
A "variant" is an engine, power, fuel, gearbox and seat combination that was actually listed.
"""

import pandas as pd

VARIANT = ["engine_cc", "power_bhp", "fuel", "transmission", "seats"]


def build(df: pd.DataFrame) -> dict:
    if not {"brand", "model"} <= set(df.columns):
        return {}
    keys = [c for c in VARIANT if c in df]
    out = {}
    for (brand, model), cars in df.groupby(["brand", "model"]):
        common = cars.groupby(keys, dropna=False).size().sort_values(ascending=False).head(14)
        variants = []
        for values in common.index:
            values = values if isinstance(values, tuple) else (values,)
            variants.append({k: (None if pd.isna(v) else v if isinstance(v, str) else float(v))
                             for k, v in zip(keys, values)})
        by_age = {int(age): [round(float(g["price_lakh"].median()), 2), len(g)]
                  for age, g in cars.groupby("age")} if "age" in cars else {}
        out.setdefault(brand, {})[model] = {"variants": variants, "count": len(cars), "by_age": by_age}
    return out


def label(v: dict) -> str:
    """{'engine_cc': 1995, ...} -> '2.0 L Diesel, 184 bhp, Automatic'."""
    parts = []
    if v.get("engine_cc"):
        parts.append(f"{v['engine_cc'] / 1000:.1f} L {v.get('fuel', '')}".strip())
    elif v.get("fuel"):
        parts.append(v["fuel"])
    if v.get("power_bhp"):
        parts.append(f"{v['power_bhp']:.0f} bhp")
    if v.get("transmission"):
        parts.append(v["transmission"])
    if v.get("seats"):
        parts.append(f"{v['seats']:.0f} seats")
    return ", ".join(parts)
