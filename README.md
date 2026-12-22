# Used Car Price Predictor (India)

Predicts what a used car is worth in India from its brand, model, age, kilometres, fuel, gearbox,
engine and power, and shows how far off it is on cars it has never seen.

Three models, scored on the same hidden 20% of cars:

| Model | Idea |
|---|---|
| Baseline | Median price of the same model at the same age. No machine learning. |
| Ridge | One weight per feature, a straight-line model. Easy to explain. |
| Gradient boosting | Hundreds of small decision trees, each fixing the last one's mistakes. |

## Results

*Not yet: waiting for the real dataset (NEXT_STEPS.md step 1).*
The repo currently runs on `data/SYNTHETIC_demo_used_cars.csv`, made up by a formula so the
code can be tested. Numbers from it mean nothing about the real market and are not reported here.

## Run it

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python scripts/make_demo_data.py         # fake data, only to test the code
.venv/bin/python -m price.train data/<file>.csv     # trains, scores, saves models/model.joblib
.venv/bin/streamlit run app.py                      # web page to try it
.venv/bin/python -m pytest -q                       # offline tests
```

## How the files fit

```
price/data.py    any used-car CSV -> one standard table (handles different column names)
price/train.py   baseline vs ridge vs boosting; saves the best model + models/metrics.json
app.py           Streamlit page: pick a car, get a price
scripts/make_demo_data.py  fake data in the CarDekho column format
```

Prices are predicted on a log scale, so a 10% miss counts the same on a ₹20 lakh car and on a ₹2 crore car.
