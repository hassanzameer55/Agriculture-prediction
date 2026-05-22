"""Dataset schema validation and agricultural column metadata."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

import pandas as pd


FEATURE_COLUMNS = [
    "Temperature",
    "Humidity",
    "Rainfall",
    "Soil Moisture",
    "Soil Type",
    "Nitrogen",
    "Phosphorus",
    "Potassium",
    "pH Level",
    "Sunlight Hours",
    "Crop Type",
]

YIELD_COLUMN = "Yield"
DISEASE_COLUMN = "Disease Status"
HEALTH_COLUMN = "Crop Health"
FARM_ID_COLUMN = "Farm ID"

REQUIRED_COLUMNS = FEATURE_COLUMNS + [DISEASE_COLUMN, YIELD_COLUMN]
OPTIONAL_COLUMNS = [HEALTH_COLUMN, FARM_ID_COLUMN]

NUMERIC_FEATURES = [
    "Temperature",
    "Humidity",
    "Rainfall",
    "Soil Moisture",
    "Nitrogen",
    "Phosphorus",
    "Potassium",
    "pH Level",
    "Sunlight Hours",
]

CATEGORICAL_FEATURES = ["Soil Type", "Crop Type"]

COLUMN_ALIASES = {
    "temperature": "Temperature",
    "temp": "Temperature",
    "humidity": "Humidity",
    "rainfall": "Rainfall",
    "rain": "Rainfall",
    "soil_moisture": "Soil Moisture",
    "soil moisture": "Soil Moisture",
    "moisture": "Soil Moisture",
    "soil_type": "Soil Type",
    "soil type": "Soil Type",
    "nitrogen": "Nitrogen",
    "n": "Nitrogen",
    "phosphorus": "Phosphorus",
    "p": "Phosphorus",
    "potassium": "Potassium",
    "k": "Potassium",
    "ph": "pH Level",
    "ph_level": "pH Level",
    "ph level": "pH Level",
    "sunlight": "Sunlight Hours",
    "sunlight_hours": "Sunlight Hours",
    "sunlight hours": "Sunlight Hours",
    "crop": "Crop Type",
    "crop_type": "Crop Type",
    "crop type": "Crop Type",
    "disease": "Disease Status",
    "disease_status": "Disease Status",
    "disease status": "Disease Status",
    "yield": "Yield",
    "crop_health": "Crop Health",
    "crop health": "Crop Health",
    "health": "Crop Health",
    "farm_id": "Farm ID",
    "farm id": "Farm ID",
}


@dataclass(slots=True)
class ValidationReport:
    """Human-readable validation result for uploaded datasets."""

    is_valid: bool
    rows: int
    columns: int
    missing_columns: list[str] = field(default_factory=list)
    duplicate_rows: int = 0
    missing_values: dict[str, int] = field(default_factory=dict)
    messages: list[str] = field(default_factory=list)

    def as_text(self) -> str:
        status = "VALID" if self.is_valid else "INVALID"
        lines = [f"Dataset status: {status}", f"Rows: {self.rows}", f"Columns: {self.columns}"]
        if self.missing_columns:
            lines.append(f"Missing columns: {', '.join(self.missing_columns)}")
        if self.duplicate_rows:
            lines.append(f"Duplicate rows: {self.duplicate_rows}")
        nonzero_missing = {k: v for k, v in self.missing_values.items() if v}
        if nonzero_missing:
            lines.append(f"Missing values: {nonzero_missing}")
        lines.extend(self.messages)
        return "\n".join(lines)


def canonicalize_columns(columns: Iterable[str]) -> dict[str, str]:
    """Return a rename mapping from provided column names to canonical names."""

    mapping: dict[str, str] = {}
    for column in columns:
        normalized = str(column).strip().lower().replace("-", " ").replace("__", "_")
        normalized = " ".join(normalized.split())
        canonical = COLUMN_ALIASES.get(normalized) or COLUMN_ALIASES.get(normalized.replace(" ", "_"))
        if canonical:
            mapping[column] = canonical
        else:
            mapping[column] = str(column).strip()
    return mapping


def validate_dataframe(df: pd.DataFrame) -> ValidationReport:
    """Validate a dataframe against the minimum Smart Agriculture DSS schema."""

    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    missing_values = {column: int(df[column].isna().sum()) for column in df.columns}
    duplicate_rows = int(df.duplicated().sum())
    messages: list[str] = []

    if HEALTH_COLUMN not in df.columns:
        messages.append("Crop Health target was not found; it will be derived from disease and agronomic risk.")

    is_valid = not missing_columns and not df.empty
    if df.empty:
        messages.append("Dataset is empty.")
    if not missing_columns:
        messages.append("Required agricultural columns are present.")

    return ValidationReport(
        is_valid=is_valid,
        rows=len(df),
        columns=len(df.columns),
        missing_columns=missing_columns,
        duplicate_rows=duplicate_rows,
        missing_values=missing_values,
        messages=messages,
    )
