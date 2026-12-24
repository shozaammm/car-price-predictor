"""app.py: a small web page to try the trained model.

  .venv/bin/streamlit run app.py
Train first (python -m price.train ...) so models/model.joblib exists.
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from price import catalog

st.set_page_config(page_title="Used car price check", page_icon="🚗")
st.title("What's this used car worth?")

path = Path("models/model.joblib")
if not path.exists():
    st.error("No trained model yet. Run: .venv/bin/python -m price.train data/<file>.csv")
    st.stop()
# joblib can run code hidden in a file, so only ever load a model you trained yourself.
saved = joblib.load(path)
choices, features = saved["choices"], saved["features"]

cars = saved.get("catalog")
if not cars:
    st.error("The model is from an older version. Train it again.")
    st.stop()
brand = st.selectbox("Brand", sorted(cars))
model = st.selectbox("Model", sorted(cars[brand]))             # only this brand's models
variants = cars[brand][model]["variants"]                       # only versions really listed
i = st.selectbox("Version", range(len(variants)), format_func=lambda i: catalog.label(variants[i]))
row = {"brand": brand, "model": model, **variants[i]}
if "seller" in choices:
    row["seller"] = st.selectbox("Seller", choices["seller"])
row["age"] = st.number_input("Age (years)", 0, 20, 4)
row["km"] = st.number_input("Kilometres driven", 0, 300_000, 40_000)

guess = saved["model"].predict(pd.DataFrame([row])[features])[0]
lakh = float(np.exp(guess)) if saved.get("log_target") else float(guess)
st.metric("Estimated price", f"₹{lakh:,.1f} lakh")
st.caption("An estimate from past listings, not an offer. Check condition and service history.")
