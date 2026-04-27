"""Generate small dummy models so the template runs end-to-end out of the box.

Run from the repo root:

    uv run python scripts/train_dummy_models.py

This writes three files into `src/models/`:
  - price_standard.joblib       (sklearn LinearRegression)
  - price_premium.joblib        (sklearn RandomForestRegressor)
  - category_classifier.joblib  (xgboost XGBClassifier)

Replace these with your actual trained models in any real deployment.
"""

from pathlib import Path

import joblib
import numpy as np
import xgboost as xgb
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

MODELS_DIR = Path(__file__).resolve().parent.parent / "src" / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(seed=42)


def train_price_models() -> None:
    n_samples = 500
    n_features = 5
    X = rng.normal(size=(n_samples, n_features)).astype(np.float32)
    weights = np.array([2.0, -1.5, 0.8, 0.4, 3.0], dtype=np.float32)
    y = X @ weights + rng.normal(scale=0.5, size=n_samples)

    standard = LinearRegression().fit(X, y)
    joblib.dump(standard, MODELS_DIR / "price_standard.joblib")

    premium = RandomForestRegressor(n_estimators=20, random_state=42).fit(X, y)
    joblib.dump(premium, MODELS_DIR / "price_premium.joblib")


def train_category_classifier() -> None:
    n_samples = 500
    n_features = 4
    n_classes = 3
    X = rng.normal(size=(n_samples, n_features)).astype(np.float32)
    y = rng.integers(low=0, high=n_classes, size=n_samples)

    clf = xgb.XGBClassifier(
        n_estimators=20,
        max_depth=3,
        objective="multi:softprob",
        num_class=n_classes,
        eval_metric="mlogloss",
    ).fit(X, y)
    joblib.dump(clf, MODELS_DIR / "category_classifier.joblib")


if __name__ == "__main__":
    train_price_models()
    train_category_classifier()
    print(f"Dummy models written to: {MODELS_DIR}")
