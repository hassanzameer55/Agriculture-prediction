"""Train, evaluate, persist, and load the complete SADSS model bundle."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split

from sadss.config import DEFAULT_MODEL_BUNDLE, RANDOM_STATE, TEST_SIZE
from sadss.data.schema import HEALTH_COLUMN
from sadss.models.decision_tree import DecisionTreeHealthModel
from sadss.models.knn import KNNSimilarityModel
from sadss.models.regression import LinearYieldModel


@dataclass(slots=True)
class ModelBundle:
    health_model: DecisionTreeHealthModel
    similarity_model: KNNSimilarityModel
    yield_model: LinearYieldModel
    metrics: dict[str, object]
    training_rows: int

    def save(self, path: str | Path = DEFAULT_MODEL_BUNDLE) -> Path:
        output = Path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, output)
        return output

    @staticmethod
    def load(path: str | Path = DEFAULT_MODEL_BUNDLE) -> "ModelBundle":
        return joblib.load(path)


class ModelTrainer:
    """Coordinates model training for all ML modules."""

    def train_all(self, df: pd.DataFrame) -> ModelBundle:
        class_counts = df[HEALTH_COLUMN].value_counts()
        stratify = df[HEALTH_COLUMN] if len(class_counts) > 1 and class_counts.min() >= 2 else None
        train_df, test_df = train_test_split(
            df,
            test_size=TEST_SIZE,
            random_state=RANDOM_STATE,
            stratify=stratify,
        )

        health_model = DecisionTreeHealthModel()
        health_model.train(train_df)
        health_metrics = health_model.evaluate(test_df)

        similarity_model = KNNSimilarityModel()
        similarity_model.train(train_df)

        yield_model = LinearYieldModel()
        yield_model.train(train_df)
        yield_metrics = yield_model.evaluate(test_df)

        metrics = {
            "decision_tree": health_metrics,
            "knn": {"neighbors": similarity_model.n_neighbors, "reference_rows": len(train_df)},
            "linear_regression": yield_metrics,
        }
        return ModelBundle(
            health_model=health_model,
            similarity_model=similarity_model,
            yield_model=yield_model,
            metrics=metrics,
            training_rows=len(train_df),
        )
