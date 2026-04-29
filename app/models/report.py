from sqlalchemy import Column, Integer, String, Text, DateTime, Enum
from sqlalchemy.sql import func
from app.database import Base
import enum

class ReportStatus(str, enum.Enum):
    draft = "draft"
    submitted = "submitted"
    overdue = "overdue"

class AdverseEventReport(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    raw_note = Column(Text, nullable=False)
    device_name = Column(String(200))
    event_type = Column(String(100))
    severity = Column(String(50))
    patient_age = Column(String(20))
    body_part = Column(String(100))
    event_date = Column(String(50))
    device_name_confidence = Column(String(10))
    event_type_confidence = Column(String(10))
    severity_confidence = Column(String(10))
    status = Column(Enum(ReportStatus), default=ReportStatus.draft)
    reporter_name = Column(String(100))
    hospital_unit = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())