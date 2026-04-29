import spacy
import json
import re
from typing import Optional

nlp = spacy.load("en_core_web_sm")

DEVICE_KEYWORDS = [
    "pump", "ventilator", "monitor", "catheter", "tube", "line",
    "defibrillator", "alarm", "probe", "sensor", "infusion", "pacemaker",
    "stent", "implant", "drain", "cannula", "electrode", "lead"
]

EVENT_TYPES = {
    "device malfunction": ["malfunction", "failed", "failure", "not working", "broken", "fault"],
    "device alarm": ["alarm", "alarming", "alert", "triggered"],
    "patient fall": ["fall", "found on floor", "fell"],
    "medication error": ["wrong medication", "wrong dose", "medication error", "administered instead"],
    "device displacement": ["displaced", "dislodged", "coiled", "misplaced"],
    "patient injury": ["burned", "burn", "laceration", "injury", "injured"],
    "self-extubation": ["self-extubated", "self extubation", "removed tube"],
    "device failure": ["failed to", "would not", "unable to charge", "did not fire"]
}

SEVERITY_KEYWORDS = {
    "life-threatening": ["code blue", "stat", "resuscitat", "O2 sat dropped", "unresponsive", "life-threatening", "cardiac arrest", "naloxone"],
    "serious": ["physician notified", "x-ray ordered", "desaturating", "dropped", "pain", "bleeding", "consulted", "reintubat"],
    "moderate": ["notified", "removed from service", "repositioned", "corrected", "oozing"],
    "minor": ["no symptoms", "no patient symptoms", "normalized", "reattached", "purged"]
}

def extract_event_type(text: str) -> tuple[Optional[str], float]:
    text_lower = text.lower()
    for event_type, keywords in EVENT_TYPES.items():
        for kw in keywords:
            if kw in text_lower:
                return event_type, 0.85
    return "unknown", 0.3

def extract_severity(text: str) -> tuple[Optional[str], float]:
    text_lower = text.lower()
    for severity, keywords in SEVERITY_KEYWORDS.items():
        for kw in keywords:
            if kw in text_lower:
                return severity, 0.80
    return "moderate", 0.4

def extract_device(text: str) -> tuple[Optional[str], float]:
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ in ["PRODUCT", "ORG"]:
            for kw in DEVICE_KEYWORDS:
                if kw in ent.text.lower():
                    return ent.text, 0.90
    for kw in DEVICE_KEYWORDS:
        if kw in text.lower():
            words = text.lower().split()
            for i, word in enumerate(words):
                if kw in word:
                    start = max(0, i - 2)
                    end = min(len(words), i + 2)
                    phrase = " ".join(words[start:end])
                    return phrase, 0.65
    return None, 0.2

def extract_body_part(text: str) -> Optional[str]:
    body_parts = [
        "arm", "leg", "abdomen", "chest", "back", "neck", "head",
        "hand", "foot", "hip", "shoulder", "airway", "pharynx",
        "IV site", "insertion site", "finger", "lower back", "lower abdomen"
    ]
    text_lower = text.lower()
    for part in body_parts:
        if part in text_lower:
            return part
    return None

def extract_from_note(note: str) -> dict:
    device, device_conf = extract_device(note)
    event_type, event_conf = extract_event_type(note)
    severity, severity_conf = extract_severity(note)
    body_part = extract_body_part(note)

    return {
        "device_name": device,
        "event_type": event_type,
        "severity": severity,
        "body_part": body_part,
        "event_date": None,
        "device_name_confidence": str(round(device_conf, 2)),
        "event_type_confidence": str(round(event_conf, 2)),
        "severity_confidence": str(round(severity_conf, 2))
    }