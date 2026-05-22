"""Decision Tree crop health classification module."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

from sadss.config import RANDOM_STATE
from sadss.data.preprocessing import build_preprocessor, select_features
from sadss.data.schema import HEALTH_COLUMN


@dataclass(slots=True)
class ClassificationResult:
    prediction: str
    probabilities: dict[str, float]
    explanation: list[str]


class DecisionTreeHealthModel:
    """Train, evaluate, explain, save, and load a Decision Tree health model."""

    def __init__(self, max_depth: int = 6) -> None:
        self.pipeline = Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                (
                    "model",
                    DecisionTreeClassifier(
                        max_depth=max_depth,
                        class_weight="balanced",
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        )
        self.metrics: dict[str, object] = {}

    def train(self, train_df: pd.DataFrame) -> None:
        self.pipeline.fit(select_features(train_df), train_df[HEALTH_COLUMN])

    def evaluate(self, test_df: pd.DataFrame) -> dict[str, object]:
        y_true = test_df[HEALTH_COLUMN]
        y_pred = self.pipeline.predict(select_features(test_df))
        labels = sorted(y_true.astype(str).unique().tolist())
        self.metrics = {
            "accuracy": float(accuracy_score(y_true, y_pred)),
            "classification_report": classification_report(y_true, y_pred, output_dict=True, zero_division=0),
            "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
            "labels": labels,
        }
        return self.metrics

    def predict(self, input_df: pd.DataFrame) -> ClassificationResult:
        features = select_features(input_df)
        prediction = str(self.pipeline.predict(features)[0])
        model: DecisionTreeClassifier = self.pipeline.named_steps["model"]
        probabilities: dict[str, float] = {}
        if hasattr(model, "predict_proba"):
            proba = self.pipeline.predict_proba(features)[0]
            probabilities = {
                str(label): round(float(value), 4)
                for label, value in zip(model.classes_, proba, strict=False)
            }
        return ClassificationResult(
            prediction=prediction,
            probabilities=probabilities,
            explanation=self.explain_prediction(input_df),
        )

    def explain_prediction(self, input_df: pd.DataFrame) -> list[str]:
        row = input_df.iloc[0]
        reasons: list[str] = []
        if float(row["Soil Moisture"]) < 35:
            reasons.append("Low soil moisture indicates irrigation stress.")
        if float(row["Temperature"]) > 34:
            reasons.append("High temperature can increase crop heat stress.")
        if float(row["Rainfall"]) < 40:
            reasons.append("Insufficient rainfall may reduce water availability.")
        if float(row["Nitrogen"]) < 45:
            reasons.append("Low nitrogen can limit vegetative growth.")
        if float(row["pH Level"]) < 5.5 or float(row["pH Level"]) > 8.0:
            reasons.append("Soil pH is outside the preferred range for many crops.")
        return reasons or ["Input conditions are within typical healthy agronomic ranges."]

    def feature_importance(self) -> pd.DataFrame:
        preprocessor = self.pipeline.named_steps["preprocessor"]
        model: DecisionTreeClassifier = self.pipeline.named_steps["model"]
        names = preprocessor.get_feature_names_out()
        return (
            pd.DataFrame({"feature": names, "importance": model.feature_importances_})
            .sort_values("importance", ascending=False)
            .reset_index(drop=True)
        )

    def tree_rules(self) -> str:
        preprocessor = self.pipeline.named_steps["preprocessor"]
        model: DecisionTreeClassifier = self.pipeline.named_steps["model"]
        return export_text(model, feature_names=list(preprocessor.get_feature_names_out()))

    def save_tree_plot(self, output_path: str | Path) -> Path:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        model: DecisionTreeClassifier = self.pipeline.named_steps["model"]
        feature_names = self.pipeline.named_steps["preprocessor"].get_feature_names_out()
        plt.figure(figsize=(18, 10))
        plot_tree(
            model,
            feature_names=feature_names,
            class_names=[str(c) for c in model.classes_],
            filled=True,
            rounded=True,
            fontsize=8,
        )
        plt.tight_layout()
        plt.savefig(output, dpi=180)
        plt.close()
        return output

    def save(self, path: str | Path) -> None:
        joblib.dump(self, path)

    @staticmethod
    def load(path: str | Path) -> "DecisionTreeHealthModel":
        return joblib.load(path)
