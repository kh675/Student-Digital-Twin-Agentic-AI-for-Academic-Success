"""
Job Recommender v3 - LinkedIn-like Features
Enhanced job recommendations with:
- Required skills matching
- Seniority match percentage
- Company culture match
- Remote/hybrid ranking
- CV fit score
- Missing skills → recommended micro-courses
"""
from typing import Dict, List, Any, Optional
import numpy as np
from pathlib import Path


class JobRecommenderV3:
    """Enhanced job recommender with LinkedIn-like features"""
    
    # Company culture profiles (mock data - in production would use real data)
    COMPANY_CULTURES = {
        "Google": {"innovation": 0.95, "work_life": 0.85, "growth": 0.90, "remote_friendly": 0.80},
        "Microsoft": {"innovation": 0.90, "work_life": 0.90, "growth": 0.85, "remote_friendly": 0.85},
        "Amazon": {"innovation": 0.85, "work_life": 0.70, "growth": 0.95, "remote_friendly": 0.75},
        "Vodafone": {"innovation": 0.75, "work_life": 0.85, "growth": 0.80, "remote_friendly": 0.70},
        "Orange": {"innovation": 0.70, "work_life": 0.90, "growth": 0.75, "remote_friendly": 0.65},
        "DEFAULT": {"innovation": 0.75, "work_life": 0.80, "growth": 0.75, "remote_friendly": 0.70}
    }
    
    # Seniority levels
    SENIORITY_LEVELS = {
        "entry": {"min_years": 0, "max_years": 2, "title_keywords": ["junior", "entry", "associate", "intern"]},
        "mid": {"min_years": 2, "max_years": 5, "title_keywords": ["mid", "engineer", "developer", "analyst"]},
        "senior": {"min_years": 5, "max_years": 10, "title_keywords": ["senior", "lead", "principal"]},
        "expert": {"min_years": 10, "max_years": 999, "title_keywords": ["architect", "director", "head", "vp"]}
    }
    
    def __init__(self):
        """Initialize job recommender"""
        self.base_dir = Path(__file__).resolve().parents[1]
    
    def recommend_jobs(
        self,
        student_profile: Dict[str, Any],
        jobs_data: List[Dict[str, Any]],
        top_k: int = 10
    ) -> Dict[str, Any]:
        """
        Generate enhanced job recommendations
        
        Args:
            student_profile: Student data
            jobs_data: List of job postings
            top_k: Number of jobs to return
            
        Returns:
            Enhanced job recommendations
        """
        enhanced_jobs = []
        
        for job in jobs_data:
            enhanced = self._enhance_job_recommendation(job, student_profile)
            enhanced_jobs.append(enhanced)
        
        # Sort by CV fit score
        enhanced_jobs.sort(key=lambda x: x['cv_fit_score'], reverse=True)
        
        # Add remote/hybrid ranking
        enhanced_jobs = self._rank_by_remote_preference(enhanced_jobs, student_profile)
        
        # Generate micro-courses for missing skills
        for job in enhanced_jobs:
            job['recommended_micro_courses'] = self._get_micro_courses_for_missing_skills(
                job.get('missing_skills', []),
                student_profile
            )
        
        return {
            "total_jobs": len(enhanced_jobs),
            "recommended_jobs": enhanced_jobs[:top_k],
            "summary": self._generate_summary(enhanced_jobs[:top_k])
        }
    
    def _enhance_job_recommendation(
        self,
        job: Dict[str, Any],
        student_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Enhance a single job recommendation with all metrics"""
        
        # Required skills matching
        required_skills = job.get("required_skills", [])
        student_skills = student_profile.get("technical_skills", [])
        skills_match = self._calculate_skills_match(required_skills, student_skills)
        missing_skills = list(set(required_skills) - set(student_skills))
        
        # Seniority match
        seniority_match = self._calculate_seniority_match(job, student_profile)
        
        # Company culture match
        culture_match = self._calculate_culture_match(job, student_profile)
        
        # CV fit score (weighted combination)
        cv_fit_score = (
            skills_match * 0.40 +
            seniority_match * 0.25 +
            culture_match * 0.20 +
            (1.0 if job.get("location") == student_profile.get("preferred_location", "") else 0.7) * 0.15
        ) * 100
        
        enhanced = {
            **job,
            "skills_match_percentage": round(skills_match * 100, 1),
            "seniority_match_percentage": round(seniority_match * 100, 1),
            "culture_match_percentage": round(culture_match * 100, 1),
            "cv_fit_score": round(cv_fit_score, 1),
            "missing_skills": missing_skills,
            "matched_skills": list(set(required_skills) & set(student_skills)),
            "remote_friendly": job.get("remote", False),
            "hybrid_available": job.get("hybrid", False)
        }
        
        return enhanced
    
    def _calculate_skills_match(
        self,
        required_skills: List[str],
        student_skills: List[str]
    ) -> float:
        """Calculate skills match percentage"""
        if not required_skills:
            return 1.0
        
        matched = len(set(required_skills) & set(student_skills))
        return matched / len(required_skills)
    
    def _calculate_seniority_match(
        self,
        job: Dict[str, Any],
        student_profile: Dict[str, Any]
    ) -> float:
        """Calculate seniority level match"""
        job_title = job.get("job_title", "").lower()
        job_level = job.get("job_level", "").lower()
        
        # Determine job seniority
        job_seniority = None
        for level, criteria in self.SENIORITY_LEVELS.items():
            if any(keyword in job_title for keyword in criteria["title_keywords"]):
                job_seniority = level
                break
        
        if not job_seniority:
            job_seniority = "mid"  # Default
        
        # Estimate student seniority from academic level
        academic_level = student_profile.get("academic_level", "").lower()
        student_seniority_map = {
            "freshman": "entry",
            "sophomore": "entry",
            "junior": "mid",
            "senior": "mid"
        }
        student_seniority = student_seniority_map.get(academic_level, "entry")
        
        # Calculate match
        seniority_order = ["entry", "mid", "senior", "expert"]
        job_idx = seniority_order.index(job_seniority) if job_seniority in seniority_order else 1
        student_idx = seniority_order.index(student_seniority) if student_seniority in seniority_order else 0
        
        # Perfect match = 1.0, one level off = 0.7, two levels = 0.4
        diff = abs(job_idx - student_idx)
        match_scores = {0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}
        return match_scores.get(diff, 0.1)
    
    def _calculate_culture_match(
        self,
        job: Dict[str, Any],
        student_profile: Dict[str, Any]
    ) -> float:
        """Calculate company culture match"""
        company = job.get("company", "DEFAULT")
        culture = self.COMPANY_CULTURES.get(company, self.COMPANY_CULTURES["DEFAULT"])
        
        # Student preferences (would come from profile)
        student_prefs = {
            "innovation": 0.8,  # Default preferences
            "work_life": 0.85,
            "growth": 0.90,
            "remote_friendly": 0.75
        }
        
        # Calculate match
        matches = []
        for key in culture.keys():
            matches.append(1 - abs(culture[key] - student_prefs.get(key, 0.8)))
        
        return np.mean(matches)
    
    def _rank_by_remote_preference(
        self,
        jobs: List[Dict[str, Any]],
        student_profile: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Rank jobs by remote/hybrid preference"""
        preferred_remote = student_profile.get("preferred_remote", True)  # Default to True
        
        for job in jobs:
            remote_score = 0
            if job.get("remote", False):
                remote_score = 1.0
            elif job.get("hybrid", False):
                remote_score = 0.7
            else:
                remote_score = 0.3
            
            # Boost CV fit score if remote preference matches
            if preferred_remote and remote_score >= 0.7:
                job['cv_fit_score'] *= 1.1
            
            job['remote_score'] = remote_score
        
        # Re-sort with remote preference
        jobs.sort(key=lambda x: (x['cv_fit_score'], x['remote_score']), reverse=True)
        
        return jobs
    
    def _get_micro_courses_for_missing_skills(
        self,
        missing_skills: List[str],
        student_profile: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Get micro-courses to fill skill gaps"""
        micro_courses = []
        
        # Map skills to quick courses (Kaggle, YouTube, etc.)
        skill_to_course = {
            "Python": {"name": "Python for Data Science", "duration": "4 hours", "provider": "Kaggle"},
            "SQL": {"name": "Intro to SQL", "duration": "4 hours", "provider": "Kaggle"},
            "Machine Learning": {"name": "Machine Learning Crash Course", "duration": "15 hours", "provider": "Google"},
            "AWS": {"name": "AWS Cloud Practitioner Essentials", "duration": "6 hours", "provider": "AWS"},
            "Docker": {"name": "Docker Tutorial for Beginners", "duration": "3 hours", "provider": "YouTube"},
            "Kubernetes": {"name": "Kubernetes Basics", "duration": "5 hours", "provider": "Kubernetes.io"}
        }
        
        for skill in missing_skills[:5]:  # Top 5 missing skills
            if skill in skill_to_course:
                course = skill_to_course[skill].copy()
                course["skill"] = skill
                course["estimated_completion"] = "1-2 weeks"
                micro_courses.append(course)
            else:
                # Generic micro-course
                micro_courses.append({
                    "skill": skill,
                    "name": f"{skill} Fundamentals",
                    "duration": "4-6 hours",
                    "provider": "Online",
                    "estimated_completion": "1 week"
                })
        
        return micro_courses
    
    def _generate_summary(
        self,
        jobs: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate summary statistics"""
        if not jobs:
            return {}
        
        avg_cv_fit = np.mean([j['cv_fit_score'] for j in jobs])
        avg_skills_match = np.mean([j['skills_match_percentage'] for j in jobs])
        remote_count = sum(1 for j in jobs if j.get('remote', False))
        hybrid_count = sum(1 for j in jobs if j.get('hybrid', False))
        
        return {
            "average_cv_fit": round(avg_cv_fit, 1),
            "average_skills_match": round(avg_skills_match, 1),
            "remote_jobs": remote_count,
            "hybrid_jobs": hybrid_count,
            "on_site_jobs": len(jobs) - remote_count - hybrid_count
        }

