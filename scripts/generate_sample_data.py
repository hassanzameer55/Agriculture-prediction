"""Generate a realistic sample agriculture dataset for demos and tests."""

from __future__ import annotations

from pathlib import Path
import random

import numpy as np
import pandas as pd


RANDOM_SEED = 42


def health_from_conditions(row: dict) -> str:
    diseased = row["Disease Status"] != "None"
    hot_dry = row["Temperature"] > 34 and row["Soil Moisture"] < 35
    nutrient_stress = row["Nitrogen"] < 45 or row["Potassium"] < 35
    if diseased and hot_dry:
        return "Need Immediate Attention"
    if diseased:
        return "Diseased"
    if hot_dry or nutrient_stress or row["Rainfall"] < 35:
        return "At Risk"
    return "Healthy"


def main() -> None:
    random.seed(RANDOM_SEED)
    np.random.seed(RANDOM_SEED)
    crops = ["Wheat", "Rice", "Maize", "Cotton", "Sugarcane", "Potato"]
    soils = ["Loam", "Clay", "Sandy", "Silt", "Black"]
    diseases = ["None", "Rust", "Blight", "Fungal Spot", "Wilt"]
    rows = []

    for idx in range(120):
        crop = random.choice(crops)
        soil = random.choice(soils)
        disease = random.choices(diseases, weights=[0.62, 0.11, 0.1, 0.1, 0.07], k=1)[0]
        temperature = round(np.random.normal(30, 4), 1)
        humidity = round(np.random.normal(65, 12), 1)
        rainfall = round(max(12, np.random.normal(62, 24)), 1)
        moisture = round(max(15, min(90, np.random.normal(52, 16))), 1)
        nitrogen = round(max(20, np.random.normal(58, 15)), 1)
        phosphorus = round(max(15, np.random.normal(42, 10)), 1)
        potassium = round(max(18, np.random.normal(48, 12)), 1)
        ph_level = round(max(4.8, min(8.7, np.random.normal(6.8, 0.65))), 2)
        sunlight = round(max(3.5, min(10.5, np.random.normal(7.4, 1.2))), 1)

        yield_base = {
            "Wheat": 3600,
            "Rice": 4200,
            "Maize": 3900,
            "Cotton": 2800,
            "Sugarcane": 6100,
            "Potato": 5200,
        }[crop]
        soil_bonus = {"Loam": 350, "Black": 260, "Silt": 140, "Clay": -60, "Sandy": -180}[soil]
        disease_penalty = 0 if disease == "None" else random.randint(450, 1100)
        yield_value = (
            yield_base
            + soil_bonus
            + (moisture - 45) * 18
            + (nitrogen - 50) * 13
            + (potassium - 42) * 8
            + rainfall * 4
            - abs(temperature - 29) * 42
            - disease_penalty
            + np.random.normal(0, 180)
        )
        row = {
            "Farm ID": f"Farm #{idx + 1}",
            "Temperature": temperature,
            "Humidity": humidity,
            "Rainfall": rainfall,
            "Soil Moisture": moisture,
            "Soil Type": soil,
            "Nitrogen": nitrogen,
            "Phosphorus": phosphorus,
            "Potassium": potassium,
            "pH Level": ph_level,
            "Sunlight Hours": sunlight,
            "Crop Type": crop,
            "Disease Status": disease,
            "Yield": round(max(900, yield_value), 1),
        }
        row["Crop Health"] = health_from_conditions(row)
        rows.append(row)

    output = Path(__file__).resolve().parents[1] / "data" / "sample_agriculture.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output, index=False)
    print(output)


if __name__ == "__main__":
    main()
