import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image as ReportImage
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.schemas.analysis import ReportRequest
from app.utils.file_utils import make_output_path, public_output_url, resolve_public_url


def generate_pdf_report(request: ReportRequest) -> dict:
    report_id = str(uuid4())
    generated_at = datetime.utcnow()
    output_path = make_output_path("geovision_report", suffix=".pdf")

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=42,
        bottomMargin=42,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "GeoVisionTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#0f172a"),
        fontSize=20,
        leading=24,
        spaceAfter=14,
    )
    heading_style = ParagraphStyle(
        "GeoVisionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#155e75"),
        fontSize=13,
        leading=16,
        spaceBefore=10,
    )
    body_style = styles["BodyText"]

    story = [
        Paragraph(request.title, title_style),
        Paragraph(f"Generated at UTC: {generated_at.isoformat(timespec='seconds')}", body_style),
        Spacer(1, 0.18 * inch),
        Paragraph("1. Analysis Type", heading_style),
        Paragraph(request.analysis_type.replace("-", " ").title(), body_style),
        Paragraph("2. Prediction Summary", heading_style),
    ]

    story.append(_summary_table(request.result))

    risk_level = _first_present(request.result, ["risk_level", "severity", "change_category", "predicted_class"])
    affected_area = _first_present(
        request.result,
        ["flooded_area_percentage", "burned_area_percentage", "change_percentage", "confidence_score"],
    )
    story.extend(
        [
            Paragraph("3. Risk Level", heading_style),
            Paragraph(str(risk_level or "Not applicable"), body_style),
            Paragraph("4. Affected Area / Confidence", heading_style),
            Paragraph(str(affected_area if affected_area is not None else "Not applicable"), body_style),
            Paragraph("5. Input Image", heading_style),
        ]
    )

    _append_image(story, resolve_public_url(request.input_image_url))
    if request.second_input_image_url:
        story.extend([Paragraph("Second Input Image", heading_style)])
        _append_image(story, resolve_public_url(request.second_input_image_url))

    story.extend([Paragraph("6. Visual Output", heading_style)])
    _append_image(story, resolve_public_url(request.visual_output_url))

    explanation = request.result.get("explanation", "No explanation supplied.")
    story.extend(
        [
            Paragraph("7. Technical Explanation", heading_style),
            Paragraph(str(explanation), body_style),
            Paragraph("8. Timestamp", heading_style),
            Paragraph(generated_at.isoformat(timespec="seconds") + " UTC", body_style),
        ]
    )

    doc.build(story)
    return {"report_id": report_id, "report_url": public_output_url(output_path), "generated_at": generated_at}


def _summary_table(result: dict) -> Table:
    rows = [["Metric", "Value"]]
    for key, value in result.items():
        if key.endswith("_url") or key in {"explanation", "top_3"}:
            continue
        rows.append([key.replace("_", " ").title(), _format_value(value)])

    if "top_3" in result:
        rows.append(["Top 3 Probabilities", _format_value(result["top_3"])])

    table = Table(rows, colWidths=[2.1 * inch, 3.9 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e0f2fe")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ]
        )
    )
    return table


def _append_image(story: list, path: Path | None) -> None:
    if not path or not path.exists() or path.suffix.lower() == ".pdf":
        story.append(Paragraph("Image unavailable.", getSampleStyleSheet()["BodyText"]))
        return
    try:
        image = ReportImage(str(path))
        max_width = 5.7 * inch
        max_height = 3.2 * inch
        width_ratio = max_width / image.imageWidth
        height_ratio = max_height / image.imageHeight
        scale = min(width_ratio, height_ratio, 1.0)
        image.drawWidth = image.imageWidth * scale
        image.drawHeight = image.imageHeight * scale
        story.extend([image, Spacer(1, 0.12 * inch)])
    except Exception:
        story.append(Paragraph("Image could not be rendered in the PDF.", getSampleStyleSheet()["BodyText"]))


def _format_value(value: object) -> str:
    if isinstance(value, (dict, list)):
        return json.dumps(value, indent=2)
    return str(value)


def _first_present(result: dict, keys: list[str]) -> object | None:
    for key in keys:
        if key in result:
            return result[key]
    return None

