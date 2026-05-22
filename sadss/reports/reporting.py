"""CSV and PDF reporting for predictions and training summaries."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
except ImportError:  # pragma: no cover - depends on local optional dependency availability
    colors = None
    A4 = None
    getSampleStyleSheet = None
    Paragraph = None
    SimpleDocTemplate = None
    Spacer = None
    Table = None
    TableStyle = None

from sadss.config import REPORTS_DIR


class ReportGenerator:
    """Generate printable reports for farmer-facing and evaluation workflows."""

    def __init__(self, output_dir: str | Path = REPORTS_DIR) -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def prediction_csv(self, prediction: dict[str, Any], filename: str = "prediction_report.csv") -> Path:
        output = self.output_dir / filename
        rows = []
        for key, value in prediction.items():
            if isinstance(value, list):
                value = "; ".join(str(item) for item in value)
            rows.append({"Field": key, "Value": value})
        pd.DataFrame(rows).to_csv(output, index=False)
        return output

    def prediction_pdf(self, prediction: dict[str, Any], filename: str = "prediction_report.pdf") -> Path:
        output = self.output_dir / filename
        if SimpleDocTemplate is None:
            self._write_minimal_pdf(output, prediction)
            return output

        styles = getSampleStyleSheet()
        doc = SimpleDocTemplate(str(output), pagesize=A4, title="Smart Agriculture DSS Report")
        elements = [
            Paragraph("Smart Agriculture Decision Support Report", styles["Title"]),
            Paragraph(datetime.now().strftime("Generated on %Y-%m-%d %H:%M"), styles["Normal"]),
            Spacer(1, 16),
        ]

        summary_rows = [
            ["Crop Health", prediction.get("crop_health", "N/A")],
            ["Productivity Cluster", prediction.get("productivity_cluster", "N/A")],
            ["Predicted Yield", f"{prediction.get('predicted_yield', 'N/A')} kg/acre"],
            ["Yield Confidence", f"{prediction.get('yield_confidence', 'N/A')}%"],
        ]
        table = Table(summary_rows, colWidths=[140, 330])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e6f4ea")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                    ("PADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        elements.extend([table, Spacer(1, 16), Paragraph("Recommendations", styles["Heading2"])])
        for recommendation in prediction.get("recommendations", []):
            elements.append(Paragraph(f"- {recommendation}", styles["Normal"]))
            elements.append(Spacer(1, 6))

        elements.append(Spacer(1, 10))
        elements.append(Paragraph("Explainability Notes", styles["Heading2"]))
        for reason in prediction.get("health_explanation", []):
            elements.append(Paragraph(f"- {reason}", styles["Normal"]))
            elements.append(Spacer(1, 6))

        doc.build(elements)
        return output

    @staticmethod
    def _write_minimal_pdf(output: Path, prediction: dict[str, Any]) -> None:
        """Write a small valid PDF when reportlab is unavailable."""

        lines = [
            "Smart Agriculture Decision Support Report",
            datetime.now().strftime("Generated on %Y-%m-%d %H:%M"),
            f"Crop Health: {prediction.get('crop_health', 'N/A')}",
            f"Productivity Cluster: {prediction.get('productivity_cluster', 'N/A')}",
            f"Predicted Yield: {prediction.get('predicted_yield', 'N/A')} kg/acre",
            f"Yield Confidence: {prediction.get('yield_confidence', 'N/A')}%",
            "Recommendations:",
            *[f"- {item}" for item in prediction.get("recommendations", [])],
            "Explainability Notes:",
            *[f"- {item}" for item in prediction.get("health_explanation", [])],
        ]

        def escape(text: str) -> str:
            return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

        text_commands = ["BT", "/F1 11 Tf", "50 790 Td", "14 TL"]
        for line in lines[:45]:
            text_commands.append(f"({escape(str(line))}) Tj")
            text_commands.append("T*")
        text_commands.append("ET")
        stream = "\n".join(text_commands).encode("latin-1", errors="replace")

        objects = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream",
        ]

        content = bytearray(b"%PDF-1.4\n")
        offsets = [0]
        for index, obj in enumerate(objects, start=1):
            offsets.append(len(content))
            content.extend(f"{index} 0 obj\n".encode("ascii"))
            content.extend(obj)
            content.extend(b"\nendobj\n")
        xref_position = len(content)
        content.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
        content.extend(b"0000000000 65535 f \n")
        for offset in offsets[1:]:
            content.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
        content.extend(
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_position}\n%%EOF\n".encode("ascii")
        )
        output.write_bytes(bytes(content))
