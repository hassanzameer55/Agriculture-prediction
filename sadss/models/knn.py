"""K-Nearest Neighbors agricultural similarity module."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors

from sadss.data.preprocessing import build_preprocessor, select_features
from sadss.data.schema import FARM_ID_COLUMN, FEATURE_COLUMNS, HEALTH_COLUMN, YIELD_COLUMN


@dataclass(slots=True)
class NeighborProfile:
    farm_id: str
    similarity: float
    health: str
    yield_value: float
    crop_type: str


class KNNSimilarityModel:
    """Find farms with the most similar agronomic profiles."""

    def __init__(self, n_neighbors: int = 5) -> None:
        self.n_neighbors = n_neighbors
        self.preprocessor = build_preprocessor()
        self.model = NearestNeighbors(n_neighbors=n_neighbors, metric="euclidean")
        self.reference_df: pd.DataFrame | None = None
        self.feature_matrix = None

    def train(self, train_df: pd.DataFrame) -> None:
        self.reference_df = train_df.reset_index(drop=True).copy()
        if FARM_ID_COLUMN not in self.reference_df.columns:
            self.reference_df[FARM_ID_COLUMN] = [f"Farm #{idx + 1}" for idx in range(len(self.reference_df))]
        self.feature_matrix = self.preprocessor.fit_transform(select_features(self.reference_df))
        self.model.set_params(n_neighbors=min(self.n_neighbors, len(self.reference_df)))
        self.model.fit(self.feature_matrix)

    def find_similar(self, input_df: pd.DataFrame, n_neighbors: int | None = None) -> list[NeighborProfile]:
        if self.reference_df is None:
            raise RuntimeError("KNN model has not been trained.")
        k = min(n_neighbors or self.n_neighbors, len(self.reference_df))
        transformed = self.preprocessor.transform(select_features(input_df))
        distances, indices = self.model.kneighbors(transformed, n_neighbors=k)
        max_distance = float(np.max(distances)) or 1.0
        neighbors: list[NeighborProfile] = []

        for distance, index in zip(distances[0], indices[0], strict=False):
            row = self.reference_df.iloc[int(index)]
            similarity = max(0.0, 1.0 - (float(distance) / (max_distance + 1e-9)))
            neighbors.append(
                NeighborProfile(
                    farm_id=str(row.get(FARM_ID_COLUMN, f"Farm #{index + 1}")),
                    similarity=round(similarity * 100, 2),
                    health=str(row.get(HEALTH_COLUMN, "Unknown")),
                    yield_value=round(float(row.get(YIELD_COLUMN, 0.0)), 2),
                    crop_type=str(row.get("Crop Type", "Unknown")),
                )
            )
        return neighbors

    def productivity_segment(self, input_df: pd.DataFrame) -> str:
        neighbors = self.find_similar(input_df)
        if not neighbors:
            return "Unknown"
        average_yield = float(np.mean([neighbor.yield_value for neighbor in neighbors]))
        if self.reference_df is None:
            return "Unknown"
        q1, q2 = self.reference_df[YIELD_COLUMN].quantile([0.33, 0.66])
        if average_yield >= q2:
            return "High Productivity Cluster"
        if average_yield >= q1:
            return "Moderate Productivity Cluster"
        return "Low Productivity Cluster"

    def training_points(self) -> pd.DataFrame:
        if self.reference_df is None:
            raise RuntimeError("KNN model has not been trained.")
        return self.reference_df[FEATURE_COLUMNS + [YIELD_COLUMN, HEALTH_COLUMN]].copy()

    def save(self, path: str | Path) -> None:
        joblib.dump(self, path)

    @staticmethod
    def load(path: str | Path) -> "KNNSimilarityModel":
        return joblib.load(path)
