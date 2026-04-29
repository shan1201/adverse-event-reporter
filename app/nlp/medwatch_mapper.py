def map_to_medwatch(extracted: dict, reporter_name: str, hospital_unit: str) -> dict:
    severity_map = {
        "life-threatening": "life-threatening",
        "serious": "serious injury",
        "moderate": "injury",
        "minor": "no injury",
        "unknown": "unknown"
    }

    return {
        # Block A - Patient Information
        "A1_patient_age": extracted.get("patient_age", "unknown"),
        "A2_body_part": extracted.get("body_part", "unknown"),

        # Block B - Adverse Event
        "B1_event_type": extracted.get("event_type", "unknown"),
        "B2_event_date": extracted.get("event_date", "unknown"),
        "B3_report_date": "auto-generated",
        "B4_severity": severity_map.get(extracted.get("severity", "unknown"), "unknown"),

        # Block C - Device Information
        "C1_device_name": extracted.get("device_name", "unknown"),
        "C2_device_problem": extracted.get("event_type", "unknown"),

        # Block D - Reporter
        "D1_reporter_name": reporter_name,
        "D2_hospital_unit": hospital_unit,
        "D3_report_type": "initial",

        # Block E - Narrative
        "E1_narrative": "Auto-extracted from nurse note. Please review all fields before submission.",

        # Confidence scores for UI
        "confidence": {
            "device_name": extracted.get("device_name_confidence", "0.0"),
            "event_type": extracted.get("event_type_confidence", "0.0"),
            "severity": extracted.get("severity_confidence", "0.0")
        }
    }