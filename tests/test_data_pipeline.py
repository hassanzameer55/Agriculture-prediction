from pathlib import Path

import pandas as pd
import pytest

from sadss.data.loader import AgricultureDatasetLoader, DatasetValidationError
from sadss.data.schema import FEATURE_COLUMNS, HEALTH_COLUMN


def test_loader_cleans_and_derives_health(tmp_path: Path) -> None:
    dataset = tmp_path / "agri.csv"
    pd.DataFrame(
        [
            {
                "Temperature": 36,
                "Humidity": 72,
                "Rainfall": 22,
                "Soil Moisture": 25,
                "Soil Type": "Loam",
                "Nitrogen": 42,
                "Phosphorus": 33,
                "Potassium": 38,
                "pH Level": 6.5,
                "Sunlight Hours": 8,
                "Crop Type": "Wheat",
                "Disease Status": "Rust",
                "Yield": 2700,
            }
        ]
    ).to_csv(dataset, index=False)

    df, report = AgricultureDatasetLoader().load_csv(dataset)

    assert report.is_valid
    assert FEATURE_COLUMNS[0] in df.columns
    assert HEALTH_COLUMN in df.columns
    assert df.loc[0, HEALTH_COLUMN] == "Need Immediate Attention"


def test_loader_rejects_missing_required_columns(tmp_path: Path) -> None:
    dataset = tmp_path / "bad.csv"
    pd.DataFrame([{"Temperature": 30, "Yield": 1200}]).to_csv(dataset, index=False)

    with pytest.raises(DatasetValidationError):
        AgricultureDatasetLoader().load_csv(dataset)
