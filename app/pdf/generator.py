from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import io

def generate_medwatch_pdf(report_data: dict, medwatch_fields: dict) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                           rightMargin=0.75*inch, leftMargin=0.75*inch,
                           topMargin=0.75*inch, bottomMargin=0.75*inch)

    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle('title', parent=styles['Heading1'],
                                  fontSize=16, textColor=colors.darkblue,
                                  spaceAfter=6)
    elements.append(Paragraph("FDA MedWatch Report — Form 3500A", title_style))
    elements.append(Paragraph("Auto-generated — Review before submission", styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))

    # Section A - Patient
    elements.append(Paragraph("A. Patient Information", styles['Heading2']))
    patient_data = [
        ["Field", "Value", "Confidence"],
        ["Patient Age", medwatch_fields.get("A1_patient_age", "unknown"), "—"],
        ["Body Part Affected", medwatch_fields.get("A2_body_part", "unknown"), "—"],
    ]
    elements.append(_build_table(patient_data))
    elements.append(Spacer(1, 0.15*inch))

    # Section B - Adverse Event
    elements.append(Paragraph("B. Adverse Event", styles['Heading2']))
    conf = medwatch_fields.get("confidence", {})
    event_data = [
        ["Field", "Value", "Confidence"],
        ["Event Type", medwatch_fields.get("B1_event_type", "unknown"), conf.get("event_type", "—")],
        ["Event Date", medwatch_fields.get("B2_event_date", "unknown"), "—"],
        ["Severity", medwatch_fields.get("B4_severity", "unknown"), conf.get("severity", "—")],
    ]
    elements.append(_build_table(event_data))
    elements.append(Spacer(1, 0.15*inch))

    # Section C - Device
    elements.append(Paragraph("C. Device Information", styles['Heading2']))
    device_data = [
        ["Field", "Value", "Confidence"],
        ["Device Name", medwatch_fields.get("C1_device_name", "unknown"), conf.get("device_name", "—")],
        ["Device Problem", medwatch_fields.get("C2_device_problem", "unknown"), "—"],
    ]
    elements.append(_build_table(device_data))
    elements.append(Spacer(1, 0.15*inch))

    # Section D - Reporter
    elements.append(Paragraph("D. Reporter Information", styles['Heading2']))
    reporter_data = [
        ["Field", "Value", "Confidence"],
        ["Reporter Name", medwatch_fields.get("D1_reporter_name", "unknown"), "—"],
        ["Hospital Unit", medwatch_fields.get("D2_hospital_unit", "unknown"), "—"],
        ["Report Type", medwatch_fields.get("D3_report_type", "initial"), "—"],
    ]
    elements.append(_build_table(reporter_data))
    elements.append(Spacer(1, 0.15*inch))

    # Section E - Narrative
    elements.append(Paragraph("E. Narrative", styles['Heading2']))
    elements.append(Paragraph(f"Original Note: {report_data.get('raw_note', '')}", styles['Normal']))
    elements.append(Spacer(1, 0.1*inch))
    elements.append(Paragraph(medwatch_fields.get("E1_narrative", ""), styles['Normal']))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()

def _build_table(data: list) -> Table:
    table = Table(data, colWidths=[2.5*inch, 3*inch, 1.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    return table