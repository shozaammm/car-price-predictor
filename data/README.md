# Data

| File | What | In git? |
|---|---|---|
| `SYNTHETIC_demo_used_cars.csv` | Fake rows from `scripts/make_demo_data.py`, only for testing the code | yes |
| `cardekho_dataset.csv` | 15,411 used cars listed on CarDekho.com. Downloaded 23-Dec-2026 from github.com/manishkr1754/CarDekho_Used_Car_Price_Prediction (file `notebooks/data/cardekho_dataset.csv`; also on Kaggle as "CarDekho used car data"). No licence stated, so it is not redistributed here. | no |

To get it: `gh api -H "Accept: application/vnd.github.raw" "repos/manishkr1754/CarDekho_Used_Car_Price_Prediction/contents/notebooks/data/cardekho_dataset.csv" > data/cardekho_dataset.csv`
