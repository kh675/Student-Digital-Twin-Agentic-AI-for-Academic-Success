"""
Recommendation API Endpoint
POST /recommend - Main recommendation endpoint
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(project_root))

# Import recommendation engines
try:
    from ai.recommendations.roadmap_generator import CareerRoadmapGenerator
    from ai.recommendations.course_recommender_v2 import CourseRecommenderV2
    from ai.recommendations.job_recommender_v3 import JobRecommenderV3
    from ai.recommendations.career_dna_report import CareerDNAReportGenerator
    from ai.recommendations.realtime_engine.realtime_recommender import recommend_for_student
    from backend.api.utils.career_role_normalizer import DEFAULT_CAREER, normalize_career, normalize_role
    from utils.performance_optimizer import get_optimizer
except ImportError as e:
    print(f"âš ï¸  Import error: {e}")

router = APIRouter()

# Initialize generators (with caching)
optimizer = get_optimizer()
roadmap_gen = CareerRoadmapGenerator()
course_rec = CourseRecommenderV2()
job_rec = JobRecommenderV3()
dna_gen = CareerDNAReportGenerator()


class RecommendationRequest(BaseModel):
    """Request model for recommendations"""
    resume_text: Optional[str] = None
    target_role: Optional[str] = None
    user_location: Optional[str] = None
    experience_level: Optional[str] = "junior"  # junior, mid, senior
    skills: Optional[List[str]] = []
    interests: Optional[List[str]] = []
    academic_level: Optional[str] = "junior"
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0)


class RecommendationResponse(BaseModel):
    """Response model for recommendations"""
    jobs: List[Dict[str, Any]]
    missing_skills: List[str]
    course_recommendations: List[Dict[str, Any]]
    pdf_link: Optional[str] = None
    roadmap: Dict[str, Any]
    career_dna: Dict[str, Any]
    skill_gaps: Dict[str, Any]


@router.post("/recommend", response_model=RecommendationResponse)
async def get_recommendations(request: RecommendationRequest):
    """
    Main recommendation endpoint
    
    Accepts resume text or structured data and returns:
    - Job recommendations
    - Missing skills
    - Course recommendations
    - PDF link
    - Career roadmap
    - Career DNA report
    """
    try:
        # Parse resume or build student profile
        student_profile = _build_student_profile(request)
        
        # Generate digital twin (would use real pipeline)
        digital_twin = _generate_digital_twin(student_profile)
        
        # Get recommendations
        try:
            recommendations = recommend_for_student(student_profile, top_k=10)
        except Exception as e:
            print(f"âš ï¸  Recommendation engine error: {e}")
            # Fallback
            recommendations = {
                'top_courses': [],
                'top_jobs': []
            }
        
        # Generate roadmap
        roadmap = roadmap_gen.generate_roadmap(student_profile, digital_twin)
        
        # Get course recommendations
        missing_skills = roadmap["skill_analysis"]["missing_skills"]
        course_recs = course_rec.recommend_courses(student_profile, missing_skills, top_k=20)
        
        # Get job recommendations (would need job data)
        jobs_data = []  # Would load from database/API
        job_recs = job_rec.recommend_jobs(student_profile, jobs_data, top_k=10)
        
        # Generate Career DNA
        career_dna = dna_gen.generate_report(student_profile, digital_twin)
        
        # Calculate skill gaps
        skill_gaps = _calculate_skill_gaps(student_profile, digital_twin, request.target_role)
        
        # Generate PDF (async, returns link)
        pdf_link = await _generate_pdf_link(student_profile, roadmap, career_dna)
        
        return RecommendationResponse(
            jobs=job_recs.get("recommended_jobs", []),
            missing_skills=missing_skills,
            course_recommendations=course_recs.get("recommended_courses", []),
            pdf_link=pdf_link,
            roadmap=roadmap,
            career_dna=career_dna,
            skill_gaps=skill_gaps
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")


def _build_student_profile(request: RecommendationRequest) -> Dict[str, Any]:
    """Build student profile from request"""
    # In production, would parse resume_text with NLP
    target_career = normalize_career(request.target_role or DEFAULT_CAREER)
    target_role = normalize_role(request.target_role, target_career)
    return {
        "full_name": "Student",
        "student_id": None,
        "technical_skills": request.skills or [],
        "interests": request.interests or [],
        "academic_level": request.academic_level or "junior",
        "gpa": request.gpa or 3.0,
        "preferred_location": request.user_location,
        "preferred_remote": True,
        "target_role": target_role,
        "desired_job_role": target_role,
        "desired_career_path": target_career,
        "preferred_track": target_career,
        "experience_level": request.experience_level
    }


def _generate_digital_twin(student_profile: Dict[str, Any]) -> Dict[str, Any]:
    """Generate digital twin (would use real pipeline)"""
    # In production, would call the actual pipeline
    target_career = normalize_career(
        student_profile.get("desired_career_path")
        or student_profile.get("target_role")
        or DEFAULT_CAREER
    )
    return {
        "best_track": target_career,
        "target_track": target_career,
        "desired_job_role": normalize_role(student_profile.get("target_role"), target_career),
        "missing_skills": [],
        "recommended_courses": [],
        "recommended_jobs": []
    }


def _calculate_skill_gaps(
    student_profile: Dict[str, Any],
    digital_twin: Dict[str, Any],
    target_role: Optional[str]
) -> Dict[str, Any]:
    """Calculate detailed skill gaps with AI"""
    from utils.skill_gap_ai import calculate_skill_gaps_ai
    
    try:
        return calculate_skill_gaps_ai(student_profile, digital_twin, target_role)
    except:
        # Fallback
        return {
            "learned_skills": student_profile.get("technical_skills", []),
            "missing_skills": digital_twin.get("missing_skills", []),
        }


async def _generate_pdf_link(
    student_profile: Dict[str, Any],
    roadmap: Dict[str, Any],
    career_dna: Dict[str, Any]
) -> Optional[str]:
    """Generate PDF and return link"""
    # In production, would generate PDF and upload to storage
    # For now, return None or a placeholder
    return None


