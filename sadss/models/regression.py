"""Linear Regression crop yield prediction module."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline

from sadss.data.preprocessing import build_preprocessor, select_features
from sadss.data.schema import YIELD_COLUMN


@dataclass(slots=True)
class YieldPrediction:
    predicted_yield: float
    confidence: float


class LinearYieldModel:
    """Predict crop yield using Linear Regression."""

    def __init__(self) -> None:
        self.pipeline = Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                ("model", LinearRegression()),
            ]
        )
        self.metrics: dict[str, float] = {}
        self.training_yield_std: float = 1.0

    def train(self, train_df: pd.DataFrame) -> None:
        self.training_yield_std = float(train_df[YIELD_COLUMN].std() or 1.0)
        self.pipeline.fit(select_features(train_df), train_df[YIELD_COLUMN])

    def evaluate(self, test_df: pd.DataFrame) -> dict[str, float]:
        y_true = test_df[YIELD_COLUMN]
        y_pred = self.pipeline.predict(select_features(test_df))
        rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
        self.metrics = {
            "mae": float(mean_absolute_error(y_true, y_pred)),
            "rmse": rmse,
            "r2": float(r2_score(y_true, y_pred)),
        }
        return self.metrics

    def predict(self, input_df: pd.DataFrame) -> YieldPrediction:
        prediction = float(self.pipeline.predict(select_features(input_df))[0])
        rmse = float(self.metrics.get("rmse", self.training_yield_std))
        confidence = max(0.45, min(0.98, 1.0 - (rmse / (abs(prediction) + rmse + 1e-9))))
        return YieldPrediction(predicted_yield=round(prediction, 2), confidence=round(confidence * 100, 2))

    def save(self, path: str | Path) -> None:
        joblib.dump(self, path)

    @staticmethod
    def load(path: str | Path) -> "LinearYieldModel":
        return joblib.load(path)
