import os
from datetime import datetime
from html import escape
from typing import Any, Dict

PDF_DIR = os.environ.get("PDF_OUTPUT_DIR", "./reports/pdf_reports")
os.makedirs(PDF_DIR, exist_ok=True)

def _write_minimal_pdf(path: str, title: str, lines: list[str]) -> str:
    def pdf_text(value: Any) -> str:
        return str(value).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    content_lines = ["BT", "/F1 18 Tf", "72 742 Td", f"({pdf_text(title)}) Tj", "/F1 10 Tf"]
    for line in lines[:42]:
        content_lines.append("0 -16 Td")
        content_lines.append(f"({pdf_text(line)}) Tj")
    content_lines.append("ET")
    stream = "\n".join(content_lines).encode("latin-1", errors="replace")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream",
    ]

    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{index} 0 obj\n".encode("ascii"))
        output.extend(obj)
        output.extend(b"\nendobj\n")
    xref = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii"))

    with open(path, "wb") as file:
        file.write(output)
    return path

def generate_student_pdf(student_id: str, digital_twin: Dict) -> str:
    """
    Minimal wrapper to call your production PDF generator.
    Expects generate_pdf_report.generate_student_pdf(student_id, profile)
    or uses a simple fallback that writes a 1-page PDF placeholder.
    Returns absolute path to PDF file.
    """
    p = os.path.join(PDF_DIR, f"{student_id}_report.pdf")
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    except Exception:
        return _write_minimal_pdf(p, "Digital Twin Report", [f"Student ID: {student_id}", "PDF generator fallback report."])

    profile = digital_twin or {}
    input_data = profile.get("input_summary") or profile.get("input") or {}
    twin = profile.get("digital_twin") if "digital_twin" in profile else profile
    progress = profile.get("progress") or twin.get("roadmap_progress") or {}
    roadmap = twin.get("roadmap") or {}
    phases = roadmap.get("phases") or []

    doc = SimpleDocTemplate(p, pagesize=letter, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=42)
    styles = getSampleStyleSheet()
    title = ParagraphStyle("DTTitle", parent=styles["Heading1"], fontSize=22, textColor=colors.HexColor("#2a6df4"), spaceAfter=14)
    heading = ParagraphStyle("DTHeading", parent=styles["Heading2"], fontSize=14, textColor=colors.HexColor("#152238"), spaceBefore=12, spaceAfter=8)
    story: list[Any] = [
        Paragraph("Digital Twin Report", title),
        Paragraph(f"Generated on {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", styles["Normal"]),
        Spacer(1, 10),
    ]

    def text(value: Any, fallback: str = "Not provided") -> str:
        return escape(str(value if value not in (None, "") else fallback))

    def clean_country(value: Any) -> Any:
        text = str(value or "").strip().casefold()
        return None if text in {"israel", "il", "+972"} or text.startswith("+972") else value

    def row(label: str, value: Any) -> list[str]:
        return [label, text(value)]

    def language_summary() -> str:
        levels = input_data.get("language_level_map") or {}
        languages = input_data.get("languages") or []
        if isinstance(levels, dict) and levels:
            return ", ".join(
                f"{language} ({levels.get(language)})" if levels.get(language) else str(language)
                for language in languages
            )
        return ", ".join(languages)

    def add_table(section: str, rows: list[list[str]]) -> None:
        story.append(Paragraph(section, heading))
        table = Table(rows, colWidths=[150, 350])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eef4ff")),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#152238")),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d7e3ff")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 7),
        ]))
        story.append(table)
        story.append(Spacer(1, 8))

    add_table("Personal Data", [
        row("Student ID", student_id),
        row("Name", input_data.get("full_name") or twin.get("student_name")),
        row("Email", input_data.get("email")),
        row("Date of Birth", input_data.get("date_of_birth")),
        row("Age", input_data.get("age")),
        row("Residence", clean_country(input_data.get("current_residence"))),
        row("Nationality", clean_country(input_data.get("nationality"))),
        row("Country", clean_country(input_data.get("country"))),
        row("Phone", input_data.get("phone_number") or input_data.get("phone")),
        row("Address", input_data.get("address")),
        row("Height (cm)", input_data.get("height_cm")),
    ])
    add_table("Academic Data", [
        row("University", input_data.get("university")),
        row("Department", input_data.get("department")),
        row("Academic Year", input_data.get("academic_year") or input_data.get("academic_level")),
        row("GPA", input_data.get("gpa")),
    ])
    add_table("Skills Summary", [
        row("Learned Skills", ", ".join(twin.get("learned_skills") or input_data.get("technical_skills") or [])),
        row("Languages", language_summary()),
        row("Missing Skills", ", ".join(twin.get("missing_skills") or roadmap.get("missing_skills") or [])),
        row("Skill Progress", ", ".join(f"{s.get('name')}: {s.get('progress')}%" for s in progress.get("skill_progress", []))),
    ])
    add_table("Roadmap Summary", [
        row(f"Phase {index}", phase.get("title") or phase.get("tag") or "Roadmap Phase")
        for index, phase in enumerate(phases[:10])
    ] or [row("Roadmap", "No phases available")])
    add_table("Results", [
        row("Best Track", twin.get("best_track") or roadmap.get("career_path")),
        row("Recommended Roles", ", ".join(twin.get("recommended_job_roles") or [])),
        row("Certifications", ", ".join(twin.get("recommended_certifications") or [])),
        row("Overall Progress", f"{progress.get('overall_progress', profile.get('overall_progress', 0))}%"),
        row("Interests and Hobbies", ", ".join(input_data.get("interests_and_hobbies") or input_data.get("interests") or [])),
    ])
    story.append(Paragraph("Digital Twin Information", heading))
    story.append(Paragraph(text(twin.get("student_profile_summary") or twin.get("summary") or "Digital Twin data is saved for this account."), styles["Normal"]))
    try:
        doc.build(story)
    except Exception:
        return _write_minimal_pdf(p, "Digital Twin Report", [
            f"Student ID: {student_id}",
            f"Name: {input_data.get('full_name') or twin.get('student_name') or 'Not provided'}",
            f"Email: {input_data.get('email') or 'Not provided'}",
            f"Overall Progress: {progress.get('overall_progress', profile.get('overall_progress', 0))}%",
        ])
    return p
