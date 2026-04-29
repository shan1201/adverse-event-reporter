from fastapi import APIRouter
from fastapi.responses import Response
from pydantic import BaseModel
from app.nlp.extractor import extract_from_note
from app.nlp.medwatch_mapper import map_to_medwatch
from app.pdf.generator import generate_medwatch_pdf

router = APIRouter()

class NoteInput(BaseModel):
    note: str
    reporter_name: str = "unknown"
    hospital_unit: str = "unknown"

@router.post("/extract")
def extract_note(input: NoteInput):
    if not input.note.strip():
        return {"error": "Note cannot be empty"}
    extracted = extract_from_note(input.note)
    medwatch = map_to_medwatch(extracted, input.reporter_name, input.hospital_unit)
    return {
        "raw_note": input.note,
        "reporter_name": input.reporter_name,
        "hospital_unit": input.hospital_unit,
        "extracted_fields": extracted,
        "medwatch_fields": medwatch
    }

@router.post("/extract/pdf")
def extract_and_generate_pdf(input: NoteInput):
    if not input.note.strip():
        return {"error": "Note cannot be empty"}
    extracted = extract_from_note(input.note)
    medwatch = map_to_medwatch(extracted, input.reporter_name, input.hospital_unit)
    report_data = {"raw_note": input.note}
    pdf_bytes = generate_medwatch_pdf(report_data, medwatch)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=medwatch_report.pdf"}
    )