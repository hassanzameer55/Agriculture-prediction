"""Application configuration for the Smart Agriculture DSS."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
MODEL_DIR = PROJECT_ROOT / "models"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
PLOTS_DIR = OUTPUT_DIR / "plots"
REPORTS_DIR = OUTPUT_DIR / "reports"

DEFAULT_DATASET_PATH = DATA_DIR / "sample_agriculture.csv"
DEFAULT_MODEL_BUNDLE = MODEL_DIR / "sadss_model_bundle.joblib"

RANDOM_STATE = 42
TEST_SIZE = 0.2

for directory in (DATA_DIR, MODEL_DIR, PLOTS_DIR, REPORTS_DIR):
    directory.mkdir(parents=True, exist_ok=True)
