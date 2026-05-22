"""PySide6 desktop application for the Smart Agriculture DSS."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from sadss.config import DEFAULT_DATASET_PATH, DEFAULT_MODEL_BUNDLE, PLOTS_DIR, REPORTS_DIR
from sadss.data.loader import AgricultureDatasetLoader
from sadss.engine.prediction import PredictionEngine
from sadss.models.manager import ModelBundle, ModelTrainer
from sadss.reports.reporting import ReportGenerator
from sadss.visualization.plots import VisualizationEngine

try:
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import (
        QApplication,
        QComboBox,
        QFileDialog,
        QFormLayout,
        QGridLayout,
        QGroupBox,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QMainWindow,
        QMessageBox,
        QPushButton,
        QTableWidget,
        QTableWidgetItem,
        QTabWidget,
        QTextEdit,
        QVBoxLayout,
        QWidget,
    )
except ImportError as exc:  # pragma: no cover - tested through import availability
    raise RuntimeError("PySide6 is required to run the desktop GUI. Install requirements.txt first.") from exc


class MainWindow(QMainWindow):
    """Main desktop window with upload, prediction, analytics, and reporting pages."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Smart Agriculture Decision Support System")
        self.resize(1180, 760)

        self.loader = AgricultureDatasetLoader()
        self.reporter = ReportGenerator()
        self.visualizer = VisualizationEngine()
        self.dataset: pd.DataFrame | None = None
        self.bundle: ModelBundle | None = None
        self.last_prediction: dict[str, Any] | None = None

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.dashboard_text = QTextEdit(readOnly=True)
        self.validation_text = QTextEdit(readOnly=True)
        self.preview_table = QTableWidget()
        self.prediction_output = QTextEdit(readOnly=True)
        self.analytics_output = QTextEdit(readOnly=True)
        self.report_output = QTextEdit(readOnly=True)
        self.inputs: dict[str, QLineEdit | QComboBox] = {}

        self._create_menu()
        self._build_dashboard_tab()
        self._build_data_tab()
        self._build_prediction_tab()
        self._build_analytics_tab()
        self._build_reports_tab()

        if DEFAULT_MODEL_BUNDLE.exists():
            self._load_model_bundle(DEFAULT_MODEL_BUNDLE)
        if DEFAULT_DATASET_PATH.exists():
            self._load_dataset(DEFAULT_DATASET_PATH)
        self._refresh_dashboard()

    def _create_menu(self) -> None:
        file_menu = self.menuBar().addMenu("File")
        load_dataset_action = QAction("Load Dataset", self)
        load_dataset_action.triggered.connect(self.choose_dataset)
        load_model_action = QAction("Load Model Bundle", self)
        load_model_action.triggered.connect(self.choose_model_bundle)
        file_menu.addAction(load_dataset_action)
        file_menu.addAction(load_model_action)

    def _build_dashboard_tab(self) -> None:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        header = QLabel("Operational Dashboard")
        header.setStyleSheet("font-size: 24px; font-weight: 700;")
        layout.addWidget(header)
        layout.addWidget(self.dashboard_text)
        train_button = QPushButton("Train / Retrain Models")
        train_button.clicked.connect(self.train_models)
        layout.addWidget(train_button)
        self.tabs.addTab(tab, "Dashboard")

    def _build_data_tab(self) -> None:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        button_row = QHBoxLayout()
        upload_button = QPushButton("Upload CSV")
        upload_button.clicked.connect(self.choose_dataset)
        sample_button = QPushButton("Load Sample Dataset")
        sample_button.clicked.connect(lambda: self._load_dataset(DEFAULT_DATASET_PATH))
        button_row.addWidget(upload_button)
        button_row.addWidget(sample_button)
        button_row.addStretch()
        layout.addLayout(button_row)
        layout.addWidget(QLabel("Validation Report"))
        layout.addWidget(self.validation_text)
        layout.addWidget(QLabel("Dataset Preview"))
        layout.addWidget(self.preview_table)
        self.tabs.addTab(tab, "Data Upload")

    def _build_prediction_tab(self) -> None:
        tab = QWidget()
        layout = QHBoxLayout(tab)
        form_group = QGroupBox("Farm Conditions")
        form = QFormLayout(form_group)

        defaults = {
            "Temperature": "33",
            "Humidity": "68",
            "Rainfall": "42",
            "Soil Moisture": "38",
            "Nitrogen": "48",
            "Phosphorus": "34",
            "Potassium": "39",
            "pH Level": "6.8",
            "Sunlight Hours": "7.5",
        }
        for label, default in defaults.items():
            field = QLineEdit(default)
            self.inputs[label] = field
            form.addRow(label, field)

        soil_type = QComboBox()
        soil_type.addItems(["Loam", "Clay", "Sandy", "Silt", "Black"])
        crop_type = QComboBox()
        crop_type.addItems(["Wheat", "Rice", "Maize", "Cotton", "Sugarcane", "Potato"])
        self.inputs["Soil Type"] = soil_type
        self.inputs["Crop Type"] = crop_type
        form.addRow("Soil Type", soil_type)
        form.addRow("Crop Type", crop_type)

        predict_button = QPushButton("Run Unified Prediction")
        predict_button.clicked.connect(self.run_prediction)
        form.addRow(predict_button)

        layout.addWidget(form_group, 1)
        layout.addWidget(self.prediction_output, 2)
        self.tabs.addTab(tab, "Prediction")

    def _build_analytics_tab(self) -> None:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        button = QPushButton("Generate Analytics Visualizations")
        button.clicked.connect(self.generate_analytics)
        layout.addWidget(button)
        layout.addWidget(self.analytics_output)
        self.tabs.addTab(tab, "Analytics")

    def _build_reports_tab(self) -> None:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        button_row = QHBoxLayout()
        pdf_button = QPushButton("Generate PDF Report")
        pdf_button.clicked.connect(self.generate_pdf_report)
        csv_button = QPushButton("Generate CSV Report")
        csv_button.clicked.connect(self.generate_csv_report)
        button_row.addWidget(pdf_button)
        button_row.addWidget(csv_button)
        button_row.addStretch()
        layout.addLayout(button_row)
        layout.addWidget(self.report_output)
        self.tabs.addTab(tab, "Reports")

    def choose_dataset(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Agriculture CSV", str(Path.cwd()), "CSV Files (*.csv)")
        if file_path:
            self._load_dataset(Path(file_path))

    def choose_model_bundle(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Model Bundle", str(Path.cwd()), "Joblib Files (*.joblib)")
        if file_path:
            self._load_model_bundle(Path(file_path))

    def _load_dataset(self, path: Path) -> None:
        try:
            self.dataset, report = self.loader.load_csv(path)
            self.validation_text.setPlainText(report.as_text())
            self._populate_preview(self.dataset.head(50))
            self._refresh_dashboard()
            self.statusBar().showMessage(f"Loaded dataset: {path}", 6000)
        except Exception as exc:
            QMessageBox.critical(self, "Dataset Error", str(exc))

    def _load_model_bundle(self, path: Path) -> None:
        try:
            self.bundle = ModelBundle.load(path)
            self._refresh_dashboard()
            self.statusBar().showMessage(f"Loaded model bundle: {path}", 6000)
        except Exception as exc:
            QMessageBox.critical(self, "Model Error", str(exc))

    def train_models(self) -> None:
        if self.dataset is None:
            QMessageBox.warning(self, "No Dataset", "Load a valid dataset before training.")
            return
        try:
            self.bundle = ModelTrainer().train_all(self.dataset)
            output = self.bundle.save(DEFAULT_MODEL_BUNDLE)
            self._refresh_dashboard()
            QMessageBox.information(self, "Training Complete", f"Models saved to {output}")
        except Exception as exc:
            QMessageBox.critical(self, "Training Error", str(exc))

    def run_prediction(self) -> None:
        if self.bundle is None:
            QMessageBox.warning(self, "No Model", "Train or load a model bundle first.")
            return
        try:
            input_data = self._collect_input_data()
            prediction = PredictionEngine(self.bundle).predict(input_data)
            self.last_prediction = prediction.to_dict()
            self.prediction_output.setPlainText(self._format_prediction(self.last_prediction))
            self._refresh_dashboard()
        except Exception as exc:
            QMessageBox.critical(self, "Prediction Error", str(exc))

    def _collect_input_data(self) -> dict[str, Any]:
        data: dict[str, Any] = {}
        for name, widget in self.inputs.items():
            if isinstance(widget, QComboBox):
                data[name] = widget.currentText()
            else:
                data[name] = float(widget.text())
        return data

    def generate_analytics(self) -> None:
        if self.dataset is None or self.bundle is None:
            QMessageBox.warning(self, "Missing Data", "Load a dataset and train/load models first.")
            return
        paths = self.visualizer.create_all(self.dataset, self.bundle)
        if self.last_prediction:
            paths.append(self.visualizer.knn_similarity_plot(self.last_prediction.get("nearest_farms", [])))
        self.analytics_output.setPlainText("Generated analytics files:\n" + "\n".join(str(path) for path in paths))

    def generate_pdf_report(self) -> None:
        if not self.last_prediction:
            QMessageBox.warning(self, "No Prediction", "Run a prediction before generating reports.")
            return
        output = self.reporter.prediction_pdf(self.last_prediction)
        self.report_output.append(f"PDF report generated: {output}")

    def generate_csv_report(self) -> None:
        if not self.last_prediction:
            QMessageBox.warning(self, "No Prediction", "Run a prediction before generating reports.")
            return
        output = self.reporter.prediction_csv(self.last_prediction)
        self.report_output.append(f"CSV report generated: {output}")

    def _populate_preview(self, df: pd.DataFrame) -> None:
        self.preview_table.setRowCount(len(df))
        self.preview_table.setColumnCount(len(df.columns))
        self.preview_table.setHorizontalHeaderLabels([str(column) for column in df.columns])
        for row_idx, (_, row) in enumerate(df.iterrows()):
            for col_idx, value in enumerate(row):
                self.preview_table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))
        self.preview_table.resizeColumnsToContents()

    def _refresh_dashboard(self) -> None:
        rows = ["Smart Agriculture Decision Support System"]
        rows.append(f"Dataset loaded: {'Yes' if self.dataset is not None else 'No'}")
        if self.dataset is not None:
            rows.append(f"Total records: {len(self.dataset)}")
            rows.append(f"Average yield: {self.dataset['Yield'].mean():,.2f} kg/acre")
            rows.append("Crop health counts:")
            for label, count in self.dataset["Crop Health"].value_counts().items():
                rows.append(f"  - {label}: {count}")
        rows.append(f"Model bundle loaded: {'Yes' if self.bundle is not None else 'No'}")
        if self.bundle is not None:
            rows.append(f"Training rows: {self.bundle.training_rows}")
            rows.append(f"Decision Tree accuracy: {self.bundle.metrics['decision_tree'].get('accuracy', 0):.3f}")
            rows.append(f"Regression R2: {self.bundle.metrics['linear_regression'].get('r2', 0):.3f}")
        if self.last_prediction:
            rows.append("")
            rows.append("Latest prediction:")
            rows.append(f"  Crop Health: {self.last_prediction['crop_health']}")
            rows.append(f"  Predicted Yield: {self.last_prediction['predicted_yield']} kg/acre")
        self.dashboard_text.setPlainText("\n".join(rows))

    @staticmethod
    def _format_prediction(prediction: dict[str, Any]) -> str:
        lines = [
            f"Crop Health: {prediction['crop_health']}",
            f"Predicted Yield: {prediction['predicted_yield']:,.2f} kg/acre",
            f"Confidence: {prediction['yield_confidence']}%",
            f"Productivity Cluster: {prediction['productivity_cluster']}",
            "",
            "Reasons:",
        ]
        lines.extend(f"- {reason}" for reason in prediction["health_explanation"])
        lines.append("")
        lines.append("Nearest Similar Farms:")
        for neighbor in prediction["nearest_farms"]:
            lines.append(
                f"- {neighbor['farm_id']} | {neighbor['similarity']}% similar | "
                f"{neighbor['crop_type']} | {neighbor['yield_value']} kg/acre"
            )
        lines.append("")
        lines.append("Recommendations:")
        lines.extend(f"- {recommendation}" for recommendation in prediction["recommendations"])
        return "\n".join(lines)


def run() -> None:
    import sys

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
