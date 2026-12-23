# Next steps (do them in order)

## 1. Get real data (done 23-Dec-2026)
- [x] Sign in to kaggle.com (free) and download a public Indian used-car dataset. A good one is
      "CarDekho used car dataset" (file `cardekho_dataset.csv`, about 15,000 cars, columns like
      `brand, model, vehicle_age, km_driven, fuel_type, transmission_type, engine, max_power, seats, selling_price`).
      Got it from github.com/manishkr1754/CarDekho_Used_Car_Price_Prediction (15,411 rows), see data/README.md.
- [x] Put the CSV in `data/` (git ignores real CSVs; don't publish someone else's dataset).
- [x] `.venv/bin/python -m price.train data/cardekho_dataset.csv`
      If it fails on column names, add the new names to `ALIASES` in `price/data.py`.
- [x] Copy the printed table into the README "Results" section, with the dataset name and row count.

## 2. Understand the result (1 h, the learning part)
- [x] Which model won, and by how much over the baseline? A model that barely beats "median of the
      same model" isn't worth much: say so honestly in the README.
- [ ] Look at the worst predictions (already saved: `worst` in models/metrics.json). Usually it's
      rare models, typos in the data, or modified cars. Decide: fix, drop, or accept.
- [x] Test on unseen models too: split by `model` (sklearn `GroupShuffleSplit`) and compare.
      That number is lower and more honest for "a car type we've never seen".

## 3. Make it premium-car specific (what makes it yours)
- [x] Filter to premium brands (BMW, Mercedes-Benz, Audi, Volvo, Land Rover, Porsche, Lexus, Jaguar, Mini)
      and train again. Fewer rows, so compare against the all-brands model.
- [x] Add a "new price" feature from Chassis Code (`~/chassis-code/docs/data/cars.json`, `india.low`).
      "How much of its new price has it kept?" is how dealers think, and should help a lot.
- [ ] Show depreciation curves per brand in the app ("a 3-year-old BMW keeps X%").

## 4. Ship it
- [ ] Deploy the Streamlit app free on Streamlit Community Cloud (connect the GitHub repo).
- [ ] README: results table, one screenshot, a link to the live app.

## Ideas for later
- Explain each prediction ("age took off ₹8 lakh, low km added ₹1 lakh") with SHAP values.
- Link to Chassis Code: its car pages could show "expected used price after 3 years".
