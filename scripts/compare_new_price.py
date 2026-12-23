"""compare_new_price.py: does knowing the NEW price help? 5 random splits, premium cars only.

Run: .venv/bin/python scripts/compare_new_price.py data/cardekho_dataset.csv
"""
import sys, tempfile, numpy as np
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))
from price.data import load
from price.train import train, PREMIUM
from price.new_price import add_new_price
df = load(sys.argv[1] if len(sys.argv) > 1 else "data/cardekho_dataset.csv"); df = df[df.brand.isin(PREMIUM)].reset_index(drop=True)
for label, d in (("without", df), ("with new price", add_new_price(df))):
    seen, unseen = [], []
    for seed in range(5):
        r = train(d, out_dir=tempfile.mkdtemp(), seed=seed)
        seen.append(min(r["results"][m]["mape"] for m in ("ridge", "boosting")))
        unseen.append(r["unseen_models"]["boosting"]["mape"])
    print(f"{label:15} normal test {np.mean(seen):.1%} (±{np.std(seen):.1%})   unseen models {np.mean(unseen):.1%} (±{np.std(unseen):.1%})")
