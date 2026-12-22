"""app.py: a small web page to try the trained model.

  .venv/bin/streamlit run app.py
Train first (python -m price.train ...) so models/model.joblib exists.
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Used car price check", page_icon="🚗")
st.title("What's this used car worth?")

path = Path("models/model.joblib")
if not path.exists():
    st.error("No trained model yet. Run: .venv/bin/python -m price.train data/<file>.csv")
    st.stop()
# joblib can run code hidden in a file, so only ever load a model you trained yourself.
saved = joblib.load(path)
choices, features = saved["choices"], saved["features"]

row = {}
if "brand" in choices:
    row["brand"] = st.selectbox("Brand", choices["brand"])
for col in ("model", "fuel", "transmission", "seller"):
    if col in choices:
        row[col] = st.selectbox(col.capitalize(), choices[col])
labels = {"age": ("Age (years)", 0, 20, 3), "km": ("Kilometres driven", 0, 300_000, 40_000),
          "engine_cc": ("Engine (cc)", 0, 7_000, 1_998), "power_bhp": ("Power (bhp)", 0, 900, 190),
          "seats": ("Seats", 2, 9, 5)}
for col, (label, low, high, default) in labels.items():
    if col in features:
        row[col] = st.number_input(label, low, high, default)

guess = saved["model"].predict(pd.DataFrame([row])[features])[0]
lakh = float(np.exp(guess)) if saved.get("log_target") else float(guess)
st.metric("Estimated price", f"₹{lakh:,.1f} lakh")
st.caption("An estimate from past listings, not an offer. Check condition and service history.")
