# Smart Agriculture Decision Support System

Smart Agriculture DSS is a production-style Python application that combines three machine learning modules into one decision-support workflow for agriculture:

- Decision Tree Classification for crop health prediction and explainability.
- K-Nearest Neighbors for similar farm detection and productivity segmentation.
- Linear Regression for crop yield and harvest forecasting.

The project includes a reusable ML pipeline, CSV validation, model persistence, visual analytics, PDF/CSV reporting, a PySide6 desktop GUI, tests, UML diagrams, and academic documentation.

## Folder Structure

```text
sadss/
  data/              Dataset schema, validation, cleaning, preprocessing
  models/            Decision Tree, KNN, Linear Regression, model bundle
  engine/            Unified prediction and recommendation engines
  visualization/     Matplotlib, Seaborn, Plotly analytics
  reports/           PDF and CSV reporting
  gui/               PySide6 desktop application
scripts/             Sample data generation
tests/               Unit and integration tests
docs/                Technical report, UML diagrams, test report
data/                CSV datasets
models/              Persisted trained models
outputs/             Generated plots and reports
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/generate_sample_data.py
```

## Train Models

```bash
python -m sadss.cli train --dataset data/sample_agriculture.csv
```

This trains all three models and saves a bundled model at `models/sadss_model_bundle.joblib`.

## Run a Prediction

```bash
python -m sadss.cli predict ^
  --temperature 35 --humidity 74 --rainfall 30 --soil-moisture 29 ^
  --soil-type Sandy --nitrogen 38 --phosphorus 35 --potassium 32 ^
  --ph-level 6.6 --sunlight-hours 8 --crop-type Wheat
```

## Launch the GUI

```bash
python run_app.py
```

The GUI supports dataset upload, validation preview, model training, unified prediction, analytics generation, and report export.

## Testing

```bash
pytest
```

## Dataset Columns

Required columns:

```text
Temperature, Humidity, Rainfall, Soil Moisture, Soil Type, Nitrogen,
Phosphorus, Potassium, pH Level, Sunlight Hours, Crop Type,
Disease Status, Yield
```

Optional columns:

```text
Crop Health, Farm ID
```

If `Crop Health` is missing, the system derives it from disease, weather, soil moisture, and nutrient risk.
