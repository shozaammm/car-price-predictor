# Notes for any AI assistant working on this repo

Owner: a beginner learning AI/ML engineering. Explain changes in plain words with car analogies;
the owner makes the decisions, the assistant writes the code.

## Rules
- `data/SYNTHETIC_demo_used_cars.csv` is fake. Never report its scores as results anywhere.
- README results must come from a real run on a real dataset, copied as printed, with dataset name and row count.
- Always compare against the baseline; a model is only good if it clearly beats it.
- Score only on rows the model never trained on. No peeking at the test set while tuning.
- Real datasets stay out of git (see .gitignore); note their source and licence in data/README.md.
- `models/model.joblib` is a pickle: only load files this project trained itself.
- No employer names or work data anywhere in this repo. No secrets in git.
- After every change: `.venv/bin/python -m pytest -q`.

## Where things are
See README.md "How the files fit". The plan is NEXT_STEPS.md: work the first unticked box.
Sister project: `~/chassis-code` (new-car prices in `docs/data/cars.json`).
