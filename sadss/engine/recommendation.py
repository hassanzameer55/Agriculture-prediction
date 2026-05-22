"""Rule-based recommendation layer that fuses model outputs."""

from __future__ import annotations

import pandas as pd

from sadss.models.knn import NeighborProfile


class RecommendationEngine:
    """Generate explainable farming recommendations from model outputs and inputs."""

    def generate(
        self,
        input_df: pd.DataFrame,
        health: str,
        predicted_yield: float,
        neighbors: list[NeighborProfile],
        cluster: str,
    ) -> list[str]:
        row = input_df.iloc[0]
        recommendations: list[str] = []

        temperature = float(row["Temperature"])
        humidity = float(row["Humidity"])
        rainfall = float(row["Rainfall"])
        soil_moisture = float(row["Soil Moisture"])
        nitrogen = float(row["Nitrogen"])
        phosphorus = float(row["Phosphorus"])
        potassium = float(row["Potassium"])
        ph_level = float(row["pH Level"])

        if health in {"Need Immediate Attention", "Diseased"}:
            recommendations.append("Schedule an immediate crop inspection and isolate visibly affected plants.")
        elif health == "At Risk":
            recommendations.append("Increase monitoring frequency for the next 5 days.")
        else:
            recommendations.append("Maintain the current crop management plan and continue routine monitoring.")

        if soil_moisture < 30:
            recommendations.append("Increase irrigation by 15-25% and recheck soil moisture within 24 hours.")
        elif soil_moisture < 45:
            recommendations.append("Apply light irrigation to prevent moisture stress.")
        elif soil_moisture > 80:
            recommendations.append("Reduce irrigation and inspect drainage to avoid root disease pressure.")

        if temperature > 35 and humidity > 70:
            recommendations.append("Monitor fungal disease indicators because hot and humid conditions are present.")
        elif temperature > 35:
            recommendations.append("Use mulching or adjusted irrigation timing to reduce heat stress.")

        if rainfall < 35:
            recommendations.append("Plan supplemental irrigation because rainfall is below the seasonal support range.")

        if nitrogen < 45:
            recommendations.append("Apply nitrogen fertilizer according to crop stage and soil test guidance.")
        if phosphorus < 30:
            recommendations.append("Add phosphorus support to improve root growth and early vigor.")
        if potassium < 35:
            recommendations.append("Improve potassium availability to support water regulation and disease tolerance.")

        if ph_level < 5.5:
            recommendations.append("Consider lime application after soil testing to correct acidic pH.")
        elif ph_level > 8.0:
            recommendations.append("Use pH-aware nutrient planning because alkaline soil can reduce nutrient availability.")

        if "Low" in cluster:
            recommendations.append("Compare practices against higher-yield neighbor farms before the next input cycle.")
        elif "High" in cluster:
            recommendations.append("Use the nearest high-productivity farms as benchmark profiles for yield planning.")

        if neighbors:
            best_neighbor = neighbors[0]
            if best_neighbor.yield_value > predicted_yield:
                recommendations.append(
                    f"Review practices from {best_neighbor.farm_id}; it shows a stronger similar-profile yield."
                )

        return self._deduplicate(recommendations)

    @staticmethod
    def _deduplicate(recommendations: list[str]) -> list[str]:
        seen: set[str] = set()
        unique: list[str] = []
        for recommendation in recommendations:
            if recommendation not in seen:
                unique.append(recommendation)
                seen.add(recommendation)
        return unique
