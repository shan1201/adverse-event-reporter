import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.nlp.extractor import extract_from_note

def test_device_extraction():
    note = "Baxter Sigma IV pump alarming. Occlusion detected."
    result = extract_from_note(note)
    assert result["device_name"] is not None
    assert "pump" in result["device_name"].lower()

def test_severity_extraction():
    note = "Patient desaturating to 82%. Code blue called. Resuscitation in progress."
    result = extract_from_note(note)
    assert result["severity"] == "life-threatening"

def test_event_type_extraction():
    note = "Patient found on floor. Fall risk bracelet missing."
    result = extract_from_note(note)
    assert result["event_type"] == "patient fall"

def test_empty_note():
    note = "No relevant clinical information here."
    result = extract_from_note(note)
    assert result is not None