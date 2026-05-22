"""Dataset loading, validation, and cleaning."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from sadss.data.schema import (
    DISEASE_COLUMN,
    FEATURE_COLUMNS,
    HEALTH_COLUMN,
    NUMERIC_FEATURES,
    REQUIRED_COLUMNS,
    YIELD_COLUMN,
    ValidationReport,
    canonicalize_columns,
    validate_dataframe,
)


class DatasetValidationError(ValueError):
    """Raised when an uploaded dataset cannot be used by the DSS."""


class AgricultureDatasetLoader:
    """Load and clean agricultural CSV files."""

    def load_csv(self, path: str | Path) -> tuple[pd.DataFrame, ValidationReport]:
        csv_path = Path(path)
        if not csv_path.exists():
            raise FileNotFoundError(f"Dataset not found: {csv_path}")
        if csv_path.stat().st_size == 0:
            raise DatasetValidationError("Dataset file is empty.")

        df = pd.read_csv(csv_path)
        df = self._canonicalize(df)
        report = validate_dataframe(df)
        if not report.is_valid:
            raise DatasetValidationError(report.as_text())

        cleaned = self.clean(df)
        cleaned_report = validate_dataframe(cleaned)
        return cleaned, cleaned_report

    def _canonicalize(self, df: pd.DataFrame) -> pd.DataFrame:
        renamed = df.rename(columns=canonicalize_columns(df.columns))
        return renamed.loc[:, ~renamed.columns.duplicated()].copy()

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        cleaned = df.copy()
        cleaned = cleaned.drop_duplicates().reset_index(drop=True)

        for column in NUMERIC_FEATURES + [YIELD_COLUMN]:
            cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

        for column in FEATURE_COLUMNS:
            if column not in cleaned.columns:
                raise DatasetValidationError(f"Missing required feature column: {column}")

        for column in cleaned.select_dtypes(include=["object"]).columns:
            cleaned[column] = cleaned[column].astype(str).str.strip()
            cleaned.loc[cleaned[column].isin(["", "nan", "None"]), column] = pd.NA

        if HEALTH_COLUMN not in cleaned.columns:
            cleaned[HEALTH_COLUMN] = self.derive_crop_health(cleaned)

        cleaned[DISEASE_COLUMN] = cleaned[DISEASE_COLUMN].fillna("Unknown")
        cleaned[HEALTH_COLUMN] = cleaned[HEALTH_COLUMN].fillna("At Risk")
        return cleaned

    @staticmethod
    def derive_crop_health(df: pd.DataFrame) -> pd.Series:
        """Derive a useful crop health label when explicit labels are unavailable."""

        disease = df[DISEASE_COLUMN].astype(str).str.lower()
        temperature = pd.to_numeric(df["Temperature"], errors="coerce")
        soil_moisture = pd.to_numeric(df["Soil Moisture"], errors="coerce")
        rainfall = pd.to_numeric(df["Rainfall"], errors="coerce")
        nitrogen = pd.to_numeric(df["Nitrogen"], errors="coerce")

        labels = []
        for idx in df.index:
            disease_text = disease.loc[idx]
            severe_disease = disease_text not in {"none", "no", "healthy", "nan", "unknown"}
            hot_and_dry = temperature.loc[idx] > 34 and soil_moisture.loc[idx] < 35
            drought = rainfall.loc[idx] < 40 and soil_moisture.loc[idx] < 30
            nutrient_stress = nitrogen.loc[idx] < 45

            if severe_disease and (hot_and_dry or drought):
                labels.append("Need Immediate Attention")
            elif severe_disease:
                labels.append("Diseased")
            elif hot_and_dry or drought or nutrient_stress:
                labels.append("At Risk")
            else:
                labels.append("Healthy")
        return pd.Series(labels, index=df.index)


def ensure_required_columns(df: pd.DataFrame) -> None:
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise DatasetValidationError(f"Missing required columns: {', '.join(missing)}")
