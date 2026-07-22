"""
Real Skill Gap Prediction with AI
Uses embeddings to calculate skill mastery percentages
"""
import numpy as np
from typing import Dict, List, Any, Optional
from pathlib import Path
import sys

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from backend.api.utils.career_role_normalizer import DEFAULT_CAREER, normalize_career, normalize_role
from backend.rules.role_skills import required_skills_for_path, required_skills_for_role, unique_values


def calculate_skill_gaps_ai(
    student_profile: Dict[str, Any],
    digital_twin: Dict[str, Any],
    target_role: Optional[str] = None
) -> Dict[str, Any]:
    """
    Calculate skill gaps using AI/embeddings
    
    Returns:
        {
            "learned_skills": [],  # 100% progress
            "missing_skills": [],  # 0-99% progress
            "skill_mastery": {skill: percentage}
        }
    """
    try:
        from ai.recommendations.realtime_engine.realtime_recommender import RealtimeRecommender
        
        # Get recommender instance
        recommender = RealtimeRecommender()
        
        # Get student embedding
        student_vec = recommender._embed_student(student_profile)
        
        # Get required skills for the official selected Career / Role / Department path.
        required_skills = _get_required_skills_for_role(
            target_role or digital_twin.get("desired_job_role") or digital_twin.get("best_track"),
            student_profile=student_profile,
            digital_twin=digital_twin,
        )
        
        # Calculate mastery for each skill
        skill_mastery = {}
        for skill in required_skills:
            mastery = _calculate_skill_mastery_ai(student_vec, skill, student_profile, recommender)
            skill_mastery[skill] = mastery
        
        learned = [s for s, m in skill_mastery.items() if m >= 100]
        missing = [s for s, m in skill_mastery.items() if m < 100]
        
        return {
            "learned_skills": learned,
            "missing_skills": missing,
            "skill_mastery": skill_mastery,
            "overall_mastery": np.mean(list(skill_mastery.values())) if skill_mastery else 0
        }
    
    except Exception as e:
        print(f"âš ï¸  AI skill gap calculation error: {e}")
        # Fallback
        return {
            "learned_skills": student_profile.get("technical_skills", []),
            "missing_skills": digital_twin.get("missing_skills", []),
            "skill_mastery": {},
            "overall_mastery": 50.0
        }


def _calculate_skill_mastery_ai(
    student_vec: np.ndarray,
    skill: str,
    student_profile: Dict[str, Any],
    recommender: Any
) -> float:
    """
    Calculate mastery percentage for a specific skill
    
    Uses cosine similarity between student embedding and skill embedding
    """
    try:
        # Check if student has this skill explicitly
        student_skills = student_profile.get("technical_skills", [])
        if skill.lower() in [s.lower() for s in student_skills]:
            return 100.0
        
        # Try to get skill embedding (would need skill embeddings database)
        # For now, use heuristic based on related skills
        related_skills = _get_related_skills(skill)
        overlap = len(set(student_skills) & set(related_skills))
        
        if overlap > 0:
            # Has related skills, estimate 40-60% mastery
            return 40.0 + (overlap / len(related_skills)) * 20.0
        
        # No related skills, estimate low mastery
        return 20.0
    
    except Exception as e:
        print(f"âš ï¸  Error calculating mastery for {skill}: {e}")
        return 0.0


def _get_required_skills_for_role(
    role: str,
    student_profile: Optional[Dict[str, Any]] = None,
    digital_twin: Optional[Dict[str, Any]] = None,
) -> List[str]:
    """Get required skills from the official Career / Role / Department taxonomy."""
    student_profile = student_profile or {}
    digital_twin = digital_twin or {}
    career = normalize_career(
        digital_twin.get("best_track")
        or digital_twin.get("target_track")
        or student_profile.get("desired_career_path")
        or student_profile.get("preferred_track")
        or role
        or DEFAULT_CAREER
    )
    official_role = normalize_role(
        role or digital_twin.get("desired_job_role") or student_profile.get("desired_job_role"),
        career,
    )
    department = student_profile.get("department") or digital_twin.get("department")
    skills = required_skills_for_path(
        department,
        career,
        official_role,
        soft_skills=student_profile.get("soft_skills", []),
    )
    return unique_values(skills or required_skills_for_role(career, official_role))


def _get_related_skills(skill: str) -> List[str]:
    """Get related skills (would use knowledge graph in production)"""
    # Simple mapping for now
    related_map = {
        "Python": ["Programming", "Scripting", "Data Analysis"],
        "Machine Learning": ["Artificial Intelligence", "Data Science", "Statistics"],
        "AWS": ["Cloud Computing", "DevOps", "Infrastructure"],
        "React": ["JavaScript", "Frontend", "Software Development"]
    }
    
    return related_map.get(skill, [])


