"""Command-line interface for training and predicting with SADSS."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from sadss.config import DEFAULT_DATASET_PATH, DEFAULT_MODEL_BUNDLE
from sadss.data.loader import AgricultureDatasetLoader
from sadss.engine.prediction import PredictionEngine
from sadss.models.manager import ModelBundle, ModelTrainer
from sadss.reports.reporting import ReportGenerator
from sadss.visualization.plots import VisualizationEngine


def train_command(args: argparse.Namespace) -> None:
    loader = AgricultureDatasetLoader()
    df, report = loader.load_csv(args.dataset)
    bundle = ModelTrainer().train_all(df)
    output = bundle.save(args.output)
    plots = VisualizationEngine().create_all(df, bundle)
    print(report.as_text())
    print(json.dumps(bundle.metrics, indent=2))
    print(f"Saved model bundle: {output}")
    print("Generated plots:")
    for plot in plots:
        print(f" - {plot}")


def predict_command(args: argparse.Namespace) -> None:
    bundle = ModelBundle.load(args.model)
    input_data = {
        "Temperature": args.temperature,
        "Humidity": args.humidity,
        "Rainfall": args.rainfall,
        "Soil Moisture": args.soil_moisture,
        "Soil Type": args.soil_type,
        "Nitrogen": args.nitrogen,
        "Phosphorus": args.phosphorus,
        "Potassium": args.potassium,
        "pH Level": args.ph_level,
        "Sunlight Hours": args.sunlight_hours,
        "Crop Type": args.crop_type,
    }
    prediction = PredictionEngine(bundle).predict(input_data)
    result = prediction.to_dict()
    print(json.dumps(result, indent=2))
    reporter = ReportGenerator()
    print(f"CSV report: {reporter.prediction_csv(result)}")
    print(f"PDF report: {reporter.prediction_pdf(result)}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Smart Agriculture DSS")
    subparsers = parser.add_subparsers(required=True)

    train = subparsers.add_parser("train", help="Train all SADSS models")
    train.add_argument("--dataset", type=Path, default=DEFAULT_DATASET_PATH)
    train.add_argument("--output", type=Path, default=DEFAULT_MODEL_BUNDLE)
    train.set_defaults(func=train_command)

    predict = subparsers.add_parser("predict", help="Run a unified prediction")
    predict.add_argument("--model", type=Path, default=DEFAULT_MODEL_BUNDLE)
    predict.add_argument("--temperature", type=float, required=True)
    predict.add_argument("--humidity", type=float, required=True)
    predict.add_argument("--rainfall", type=float, required=True)
    predict.add_argument("--soil-moisture", type=float, required=True)
    predict.add_argument("--soil-type", required=True)
    predict.add_argument("--nitrogen", type=float, required=True)
    predict.add_argument("--phosphorus", type=float, required=True)
    predict.add_argument("--potassium", type=float, required=True)
    predict.add_argument("--ph-level", type=float, required=True)
    predict.add_argument("--sunlight-hours", type=float, required=True)
    predict.add_argument("--crop-type", required=True)
    predict.set_defaults(func=predict_command)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
