"""Unified prediction engine for the Smart Agriculture DSS."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import pandas as pd

from sadss.data.schema import CATEGORICAL_FEATURES, FEATURE_COLUMNS, NUMERIC_FEATURES
from sadss.models.manager import ModelBundle


@dataclass(slots=True)
class UnifiedPrediction:
    crop_health: str
    health_probabilities: dict[str, float]
    health_explanation: list[str]
    nearest_farms: list[dict[str, Any]]
    productivity_cluster: str
    predicted_yield: float
    yield_confidence: float
    recommendations: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class PredictionEngine:
    """Runs all machine learning modules and returns one decision-support result."""

    def __init__(self, model_bundle: ModelBundle) -> None:
        self.model_bundle = model_bundle

    def predict(self, input_data: dict[str, Any] | pd.DataFrame) -> UnifiedPrediction:
        input_df = self._to_dataframe(input_data)
        health_result = self.model_bundle.health_model.predict(input_df)
        neighbors = self.model_bundle.similarity_model.find_similar(input_df)
        yield_result = self.model_bundle.yield_model.predict(input_df)
        cluster = self.model_bundle.similarity_model.productivity_segment(input_df)

        from sadss.engine.recommendation import RecommendationEngine

        recommendations = RecommendationEngine().generate(
            input_df=input_df,
            health=health_result.prediction,
            predicted_yield=yield_result.predicted_yield,
            neighbors=neighbors,
            cluster=cluster,
        )

        return UnifiedPrediction(
            crop_health=health_result.prediction,
            health_probabilities=health_result.probabilities,
            health_explanation=health_result.explanation,
            nearest_farms=[asdict(neighbor) for neighbor in neighbors],
            productivity_cluster=cluster,
            predicted_yield=yield_result.predicted_yield,
            yield_confidence=yield_result.confidence,
            recommendations=recommendations,
        )

    def _to_dataframe(self, input_data: dict[str, Any] | pd.DataFrame) -> pd.DataFrame:
        if isinstance(input_data, pd.DataFrame):
            df = input_data.copy()
        else:
            df = pd.DataFrame([input_data])

        missing = [column for column in FEATURE_COLUMNS if column not in df.columns]
        if missing:
            raise ValueError(f"Missing prediction fields: {', '.join(missing)}")

        for column in NUMERIC_FEATURES:
            df[column] = pd.to_numeric(df[column], errors="raise")
        for column in CATEGORICAL_FEATURES:
            df[column] = df[column].astype(str).str.strip()
            if df[column].eq("").any():
                raise ValueError(f"{column} cannot be empty.")
        return df[FEATURE_COLUMNS]
