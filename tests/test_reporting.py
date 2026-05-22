from sadss.reports.reporting import ReportGenerator


def test_report_generator_creates_csv_and_pdf(tmp_path) -> None:
    prediction = {
        "crop_health": "At Risk",
        "productivity_cluster": "Moderate Productivity Cluster",
        "predicted_yield": 4200,
        "yield_confidence": 88,
        "recommendations": ["Increase irrigation by 15%"],
        "health_explanation": ["Low soil moisture"],
    }
    reporter = ReportGenerator(tmp_path)

    csv_path = reporter.prediction_csv(prediction)
    pdf_path = reporter.prediction_pdf(prediction)

    assert csv_path.exists()
    assert pdf_path.exists()
    assert pdf_path.stat().st_size > 0
