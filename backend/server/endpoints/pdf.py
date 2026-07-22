"""
PDF Generation API Endpoint
POST /pdf/generate - Generate PDF report
GET /pdf/{student_id} - Get existing PDF
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(project_root))

router = APIRouter()


class PDFRequest(BaseModel):
    """Request model for PDF generation"""
    student_id: str
    include_roadmap: bool = True
    include_career_dna: bool = True
    include_jobs: bool = True
    include_courses: bool = True


@router.post("/pdf/generate")
@router.post("/generate_pdf")  # Alternative endpoint name
async def generate_pdf(request: PDFRequest):
    """
    Generate PDF report for a student
    
    Returns PDF file or download link
    """
    try:
        # Import the runtime-safe PDF generator used by the authenticated API.
        from backend.api.utils.pdf_wrapper import generate_student_pdf
        
        # Generate PDF
        pdf_file = generate_student_pdf(request.student_id, {}, {})
        
        if not pdf_file:
            raise HTTPException(status_code=404, detail="Failed to generate PDF")
        
        # Return PDF file path
        pdf_path = Path(pdf_file)
        
        if not pdf_path.exists():
            raise HTTPException(status_code=404, detail="PDF not found")
        
        return FileResponse(
            path=str(pdf_path),
            media_type="application/pdf",
            filename=f"{request.student_id}_report.pdf"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating PDF: {str(e)}")


@router.get("/pdf/{student_id}")
async def get_pdf(student_id: str):
    """Get existing PDF for a student"""
    pdf_path = Path("reports") / "pdf_reports" / f"{student_id}_report.pdf"
    
    if not pdf_path.exists():
        raise HTTPException(status_code=404, detail="PDF not found")
    
    return FileResponse(
        path=str(pdf_path),
        media_type="application/pdf",
        filename=f"{student_id}_report.pdf"
    )

