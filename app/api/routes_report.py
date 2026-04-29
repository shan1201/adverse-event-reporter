from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.models.report import AdverseEventReport, ReportStatus
from app.nlp.extractor import extract_from_note
from app.nlp.medwatch_mapper import map_to_medwatch

router = APIRouter()

class NoteInput(BaseModel):
    note: str
    reporter_name: str = "unknown"
    hospital_unit: str = "unknown"

class ReportUpdate(BaseModel):
    device_name: Optional[str] = None
    event_type: Optional[str] = None
    severity: Optional[str] = None
    body_part: Optional[str] = None
    patient_age: Optional[str] = None
    reporter_name: Optional[str] = None
    hospital_unit: Optional[str] = None
    status: Optional[str] = None

@router.post("/report/create")
def create_report(input: NoteInput, db: Session = Depends(get_db)):
    extracted = extract_from_note(input.note)
    medwatch = map_to_medwatch(extracted, input.reporter_name, input.hospital_unit)

    report = AdverseEventReport(
        raw_note=input.note,
        device_name=extracted.get("device_name"),
        event_type=extracted.get("event_type"),
        severity=extracted.get("severity"),
        body_part=extracted.get("body_part"),
        event_date=extracted.get("event_date"),
        device_name_confidence=extracted.get("device_name_confidence"),
        event_type_confidence=extracted.get("event_type_confidence"),
        severity_confidence=extracted.get("severity_confidence"),
        reporter_name=input.reporter_name,
        hospital_unit=input.hospital_unit,
        status=ReportStatus.draft
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    return {
        "message": "Report created successfully",
        "report_id": report.id,
        "status": report.status,
        "extracted_fields": extracted,
        "medwatch_fields": medwatch
    }

@router.get("/report/all")
def get_all_reports(db: Session = Depends(get_db)):
    reports = db.query(AdverseEventReport).all()
    return {
        "total": len(reports),
        "reports": [
            {
                "id": r.id,
                "device_name": r.device_name,
                "event_type": r.event_type,
                "severity": r.severity,
                "status": r.status,
                "reporter_name": r.reporter_name,
                "hospital_unit": r.hospital_unit,
                "created_at": str(r.created_at)
            }
            for r in reports
        ]
    }

@router.get("/report/{report_id}")
def get_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(AdverseEventReport).filter(
        AdverseEventReport.id == report_id
    ).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report

@router.patch("/report/{report_id}")
def update_report(report_id: int, update: ReportUpdate, db: Session = Depends(get_db)):
    report = db.query(AdverseEventReport).filter(
        AdverseEventReport.id == report_id
    ).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if update.device_name: report.device_name = update.device_name
    if update.event_type: report.event_type = update.event_type
    if update.severity: report.severity = update.severity
    if update.body_part: report.body_part = update.body_part
    if update.patient_age: report.patient_age = update.patient_age
    if update.reporter_name: report.reporter_name = update.reporter_name
    if update.hospital_unit: report.hospital_unit = update.hospital_unit
    if update.status: report.status = update.status

    db.commit()
    db.refresh(report)
    return {"message": "Report updated", "report_id": report.id, "status": report.status}

@router.post("/report/{report_id}/submit")
def submit_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(AdverseEventReport).filter(
        AdverseEventReport.id == report_id
    ).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    report.status = ReportStatus.submitted
    db.commit()
    db.refresh(report)
    return {"message": "Report submitted successfully", "report_id": report.id, "status": report.status}

@router.delete("/report/{report_id}")
def delete_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(AdverseEventReport).filter(
        AdverseEventReport.id == report_id
    ).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    db.delete(report)
    db.commit()
    return {"message": "Report deleted", "report_id": report_id}