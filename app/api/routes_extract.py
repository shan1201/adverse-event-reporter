from fastapi import APIRouter
from pydantic import BaseModel
from app.nlp.extractor import extract_from_note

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
    
    return {
        "raw_note": input.note,
        "reporter_name": input.reporter_name,
        "hospital_unit": input.hospital_unit,
        "extracted_fields": extracted
    }