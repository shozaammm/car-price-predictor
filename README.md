# Used Car Price Predictor (India)

Predicts what a used car is worth in India, from its brand, model, age, kilometres, fuel, gearbox,
engine and power, and shows how far off it is on cars it has never seen.

Three models, scored on the same hidden 20% of cars:

| Model | Idea |
|---|---|
| Baseline | Median price of the same model at the same age. No machine learning. |
| Ridge | One weight per feature, a straight-line model. Easy to explain. |
| Gradient boosting | Hundreds of small decision trees, each fixing the last one's mistakes. |

## Results

Data: 15,411 used cars listed on CarDekho.com (public CarDekho dataset, see data/README.md).
Error = average % the guess is off by, on cars held back from training.

**All cars (15,411)**

| Model | Avg error | Avg error (₹ lakh) | R² |
|---|---|---|---|
| Baseline (median of same model and age) | 14.9% | 1.16 | 0.82 |
| Ridge | 14.5% | 1.18 | 0.90 |
| Gradient boosting | **13.1%** | **1.02** | **0.93** |
| Gradient boosting, on car models it never saw | 21.3% | 1.45 | 0.86 |

**Premium brands only (1,146 cars: BMW, Mercedes-Benz, Audi, Jaguar, Land Rover, Porsche, Volvo, Mini, Lexus)**

Averaged over 5 random splits (`scripts/compare_new_price.py`):

| | Normal test | Car models it never saw |
|---|---|---|
| Without new price | 16.1% (±1.1) | 23.6% (±2.6) |
| With new price from [Chassis Code](https://github.com/shozaammm/chassis-code) | 16.2% (±1.0) | **20.5% (±1.2)** |

What this says, honestly:
- The models beat the no-ML baseline, but not by a lot: within a known model and age,
  price is fairly predictable already. The model earns its keep on the details (km, power, fuel).
- Telling the model each car's **new** ex-showroom price doesn't help on cars it knows, but cuts the
  error on car models it has never seen from 23.6% to 20.5%. That's the case that matters for a
  new listing of a rare car. (New prices are December 2026 prices, a segment signal, not each car's
  original price.)
- Premium cars are harder (16% vs 13%): fewer examples, and more variety in options and condition.

## Run it

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python scripts/make_demo_data.py         # fake data, only to test the code
.venv/bin/python -m price.train data/cardekho_dataset.csv   # trains, scores, saves models/model.joblib
.venv/bin/uvicorn web:app --port 8601               # web interface: http://localhost:8601
.venv/bin/streamlit run app.py                      # or the plain Streamlit page
.venv/bin/python -m pytest -q                       # offline tests
```

## How the files fit

```
price/data.py    any used-car CSV -> one standard table (handles different column names)
price/train.py   baseline vs ridge vs boosting; saves the best model + models/metrics.json
                 flags: --premium (premium brands only), --new-price (add new ex-showroom price)
price/new_price.py  matches used-car models to Chassis Code's new prices
scripts/compare_new_price.py  the 5-split with/without comparison above
price/catalog.py  the real brand, model and version combinations (no impossible cars)
web.py + web/    the web interface: price, range, value-by-age curve, model scores
app.py           Streamlit page: pick a car, get a price
scripts/make_demo_data.py  fake data in the CarDekho column format
```

Prices are predicted on a log scale, so a 10% miss counts the same on a ₹20 lakh car and on a ₹2 crore car.
