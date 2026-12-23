"""data.py: load a used-car CSV and clean it into one standard table.

Different datasets name columns differently ("year" vs "vehicle_age", "fuel" vs "fuel_type").
ALIASES maps them all onto our names, so the rest of the code never cares where data came from.

Output columns (the "standard table"):
  brand, model, age, km, fuel, transmission, seller, engine_cc, power_bhp, seats, price_lakh
"""

import re

import pandas as pd

CURRENT_YEAR = 2026
ALIASES = {
    "brand": ["brand", "make", "company"],
    "model": ["model"],
    "age": ["vehicle_age", "age"],
    "year": ["year", "manufacture_year", "registration_year"],
    "km": ["km_driven", "kms_driven", "kilometers_driven", "km"],
    "fuel": ["fuel_type", "fuel"],
    "transmission": ["transmission_type", "transmission"],
    "seller": ["seller_type", "seller"],
    "engine_cc": ["engine", "engine_cc"],
    "power_bhp": ["max_power", "power", "power_bhp"],
    "seats": ["seats"],
    "price": ["selling_price", "price"],
    "name": ["car_name", "name"],
}
CATEGORIES = ["brand", "model", "fuel", "transmission", "seller"]
NUMBERS = ["age", "km", "engine_cc", "power_bhp", "seats", "new_price_lakh"]


def _first_number(value):
    """'1197 CC' -> 1197.0, '81.86 bhp' -> 81.86, '' -> NaN"""
    m = re.search(r"\d+\.?\d*", str(value).replace(",", ""))
    return float(m[0]) if m else float("nan")


def load(path) -> pd.DataFrame:
    raw = pd.read_csv(path)
    lower = {c.lower().strip(): c for c in raw.columns}
    df = pd.DataFrame()
    for ours, theirs in ALIASES.items():
        for name in theirs:
            if name in lower:
                df[ours] = raw[lower[name]]
                break

    if "price" not in df:
        raise ValueError(f"No price column found. Columns were: {list(raw.columns)}")
    if "age" not in df and "year" in df:
        df["age"] = CURRENT_YEAR - pd.to_numeric(df["year"], errors="coerce")
    if "brand" not in df and "name" in df:              # "Maruti Swift Dzire VDI" -> Maruti / Swift
        parts = df["name"].astype(str).str.split()
        df["brand"], df["model"] = parts.str[0], parts.str[1]

    for col in ("engine_cc", "power_bhp", "seats", "km", "age"):
        if col in df:
            df[col] = df[col].map(_first_number)
    price = pd.to_numeric(df["price"], errors="coerce")
    df["price_lakh"] = price / 100_000 if price.median() > 10_000 else price   # rupees or already lakh?

    keep = [c for c in CATEGORIES + NUMBERS if c in df] + ["price_lakh"]
    df = df[keep].dropna(subset=["price_lakh"])
    df = df[(df["price_lakh"] > 0.3) & (df["price_lakh"] < 2_000)]           # drop typos and zeros
    for c in CATEGORIES:
        if c in df:
            df[c] = df[c].astype(str).str.strip()
    return df.reset_index(drop=True)
