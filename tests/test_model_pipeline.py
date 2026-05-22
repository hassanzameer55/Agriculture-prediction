import pandas as pd

from sadss.engine.prediction import PredictionEngine
from sadss.models.manager import ModelTrainer


def make_dataset() -> pd.DataFrame:
    rows = []
    for idx in range(40):
        healthy = idx % 4 == 0
        crop = "Wheat" if idx % 2 == 0 else "Rice"
        rows.append(
            {
                "Farm ID": f"Farm #{idx + 1}",
                "Temperature": 29 if healthy else 36,
                "Humidity": 62 if healthy else 76,
                "Rainfall": 70 if healthy else 25,
                "Soil Moisture": 55 if healthy else 28,
                "Soil Type": "Loam" if healthy else "Sandy",
                "Nitrogen": 62 if healthy else 35,
                "Phosphorus": 40,
                "Potassium": 48 if healthy else 30,
                "pH Level": 6.7,
                "Sunlight Hours": 7.5,
                "Crop Type": crop,
                "Disease Status": "None" if healthy else "Blight",
                "Yield": 4500 if healthy else 2300,
                "Crop Health": "Healthy" if healthy else "Diseased",
            }
        )
    return pd.DataFrame(rows)


def test_full_model_pipeline_returns_unified_prediction() -> None:
    bundle = ModelTrainer().train_all(make_dataset())
    prediction = PredictionEngine(bundle).predict(
        {
            "Temperature": 35,
            "Humidity": 74,
            "Rainfall": 30,
            "Soil Moisture": 30,
            "Soil Type": "Sandy",
            "Nitrogen": 38,
            "Phosphorus": 35,
            "Potassium": 32,
            "pH Level": 6.6,
            "Sunlight Hours": 8,
            "Crop Type": "Wheat",
        }
    )

    assert prediction.crop_health in {"Healthy", "Diseased"}
    assert prediction.nearest_farms
    assert prediction.predicted_yield > 0
    assert prediction.recommendations
