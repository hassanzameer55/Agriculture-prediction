"""Matplotlib, Seaborn, and Plotly visualizations for SADSS analytics."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

try:
    import plotly.express as px
except ImportError:  # pragma: no cover - optional dependency fallback
    px = None

try:
    import seaborn as sns
except ImportError:  # pragma: no cover - optional dependency fallback
    sns = None

from sadss.config import PLOTS_DIR
from sadss.data.schema import HEALTH_COLUMN, NUMERIC_FEATURES, YIELD_COLUMN
from sadss.models.manager import ModelBundle


class VisualizationEngine:
    """Create model and dataset visualizations."""

    def __init__(self, output_dir: str | Path = PLOTS_DIR) -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def crop_health_dashboard(self, df: pd.DataFrame) -> Path:
        output = self.output_dir / "crop_health_dashboard.png"
        plt.figure(figsize=(9, 5))
        if sns is not None:
            sns.countplot(data=df, x=HEALTH_COLUMN, hue=HEALTH_COLUMN, palette="Set2", legend=False)
        else:
            df[HEALTH_COLUMN].value_counts().plot(kind="bar", color="#3a7d44")
        plt.title("Crop Health Distribution")
        plt.xlabel("Crop Health")
        plt.ylabel("Number of Records")
        plt.xticks(rotation=20)
        plt.tight_layout()
        plt.savefig(output, dpi=180)
        plt.close()
        return output

    def feature_importance_chart(self, bundle: ModelBundle) -> Path:
        output = self.output_dir / "feature_importance.png"
        importance = bundle.health_model.feature_importance().head(12)
        plt.figure(figsize=(10, 6))
        if sns is not None:
            sns.barplot(data=importance, y="feature", x="importance", hue="feature", palette="viridis", legend=False)
        else:
            plt.barh(importance["feature"], importance["importance"], color="#4f7cac")
            plt.gca().invert_yaxis()
        plt.title("Decision Tree Feature Importance")
        plt.xlabel("Importance")
        plt.ylabel("Feature")
        plt.tight_layout()
        plt.savefig(output, dpi=180)
        plt.close()
        return output

    def correlation_matrix(self, df: pd.DataFrame) -> Path:
        output = self.output_dir / "correlation_matrix.png"
        plt.figure(figsize=(10, 7))
        corr = df[NUMERIC_FEATURES + [YIELD_COLUMN]].corr()
        if sns is not None:
            sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f")
        else:
            plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
            plt.colorbar()
            plt.xticks(range(len(corr.columns)), corr.columns, rotation=45, ha="right")
            plt.yticks(range(len(corr.index)), corr.index)
        plt.title("Agricultural Feature Correlation Matrix")
        plt.tight_layout()
        plt.savefig(output, dpi=180)
        plt.close()
        return output

    def yield_forecast_graph(self, df: pd.DataFrame) -> Path:
        output = self.output_dir / "yield_forecast.png"
        ordered = df.reset_index().rename(columns={"index": "Record"})
        plt.figure(figsize=(10, 5))
        if sns is not None:
            sns.regplot(data=ordered, x="Record", y=YIELD_COLUMN, scatter_kws={"alpha": 0.7}, line_kws={"color": "#b42318"})
        else:
            plt.scatter(ordered["Record"], ordered[YIELD_COLUMN], alpha=0.7, color="#3a7d44")
            trend = ordered[[YIELD_COLUMN, "Record"]].dropna()
            if len(trend) > 1:
                coefficients = pd.Series(trend[YIELD_COLUMN]).astype(float)
                fit = pd.Series(trend["Record"]).astype(float)
                slope, intercept = __import__("numpy").polyfit(fit, coefficients, 1)
                plt.plot(trend["Record"], slope * trend["Record"] + intercept, color="#b42318")
        plt.title("Yield Trend and Forecast Line")
        plt.xlabel("Farm Record")
        plt.ylabel("Yield kg/acre")
        plt.tight_layout()
        plt.savefig(output, dpi=180)
        plt.close()
        return output

    def knn_similarity_plot(self, neighbors: list[dict]) -> Path:
        output = self.output_dir / "knn_similarity.html"
        if not neighbors:
            output.write_text("<html><body><p>No neighbors available.</p></body></html>", encoding="utf-8")
            return output
        if px is None:
            rows = "\n".join(
                f"<tr><td>{n['farm_id']}</td><td>{n['similarity']}</td><td>{n['health']}</td>"
                f"<td>{n['yield_value']}</td></tr>"
                for n in neighbors
            )
            output.write_text(
                "<html><body><h1>KNN Similar Farm Similarity</h1>"
                "<table border='1' cellpadding='6'><tr><th>Farm</th><th>Similarity</th>"
                "<th>Health</th><th>Yield</th></tr>"
                f"{rows}</table></body></html>",
                encoding="utf-8",
            )
            return output
        fig = px.bar(
            pd.DataFrame(neighbors),
            x="farm_id",
            y="similarity",
            color="health",
            text="similarity",
            title="KNN Similar Farm Similarity",
            labels={"farm_id": "Farm", "similarity": "Similarity (%)", "health": "Crop Health"},
        )
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig.write_html(output)
        return output

    def create_all(self, df: pd.DataFrame, bundle: ModelBundle) -> list[Path]:
        return [
            self.crop_health_dashboard(df),
            self.feature_importance_chart(bundle),
            self.correlation_matrix(df),
            self.yield_forecast_graph(df),
        ]
