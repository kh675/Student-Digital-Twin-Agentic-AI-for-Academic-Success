import os
import json
import csv
from datetime import datetime, timezone
from typing import Dict

DATA_DIR = os.environ.get("DATA_DIR", "./data")
PDF_DIR = os.environ.get("PDF_OUTPUT_DIR", "./reports/pdf_reports")
STUDENT_JSON_DIR = os.path.join(DATA_DIR, "student_inputs")
os.makedirs(STUDENT_JSON_DIR, exist_ok=True)
os.makedirs(PDF_DIR, exist_ok=True)
CSV_FILE = os.path.join(DATA_DIR, "student_inputs.csv")

def next_student_id() -> str:
    """Create a new sequential student id S1501 etc based on existing csv/json data."""
    highest = 1500

    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                sid = str(row.get("student_id") or "")
                if sid.startswith("S") and sid[1:].isdigit():
                    highest = max(highest, int(sid[1:]))

    if os.path.exists(STUDENT_JSON_DIR):
        for name in os.listdir(STUDENT_JSON_DIR):
            stem, ext = os.path.splitext(name)
            if ext.lower() == ".json" and stem.startswith("S") and stem[1:].isdigit():
                highest = max(highest, int(stem[1:]))

    return f"S{highest + 1:04d}"

def save_student_json(student_id: str, payload: Dict):
    path = os.path.join(STUDENT_JSON_DIR, f"{student_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return path

def append_student_csv(student_id: str, payload: Dict):
    header = ["student_id","name","email","department","level","gpa","created_at"]
    row = [
        student_id,
        payload.get("name") or payload.get("full_name", ""),
        payload.get("email",""),
        payload.get("department",""),
        str(payload.get("academic_level","")),
        str(payload.get("gpa","")),
        datetime.now(timezone.utc).isoformat()
    ]
    exists = os.path.exists(CSV_FILE)
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not exists:
            writer.writerow(header)
        writer.writerow(row)
    return CSV_FILE

def upsert_student_csv(student_id: str, payload: Dict):
    header = ["student_id", "name", "email", "department", "level", "gpa", "created_at"]
    row = {
        "student_id": student_id,
        "name": payload.get("name") or payload.get("full_name", ""),
        "email": payload.get("email", ""),
        "department": payload.get("department", ""),
        "level": str(payload.get("academic_level", "")),
        "gpa": str(payload.get("gpa", "")),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    rows = []
    replaced = False
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
            for existing in csv.DictReader(f):
                if existing.get("student_id") == student_id:
                    existing.update(row)
                    replaced = True
                rows.append(existing)

    if not replaced:
        rows.append(row)

    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        writer.writerows(rows)

    return CSV_FILE

def get_student_json(student_id: str) -> Dict:
    """Retrieve student data from JSON file."""
    path = os.path.join(STUDENT_JSON_DIR, f"{student_id}.json")
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def delete_student_storage(student_ids, emails=None):
    """Remove saved JSON/CSV rows for deleted Digital Twin accounts."""
    student_ids = {str(sid) for sid in (student_ids or []) if sid}
    emails = {str(email).strip().lower() for email in (emails or []) if email}

    for student_id in student_ids:
        path = os.path.join(STUDENT_JSON_DIR, f"{student_id}.json")
        if os.path.exists(path):
            os.remove(path)

    if not os.path.exists(CSV_FILE):
        return

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        fieldnames = f.readline()

    kept = [
        row for row in rows
        if row.get("student_id") not in student_ids
        and str(row.get("email") or "").strip().lower() not in emails
    ]
    header = ["student_id", "name", "email", "department", "level", "gpa", "created_at"]
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        writer.writerows(kept)
