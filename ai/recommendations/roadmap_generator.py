"""
Enhanced Career Roadmap Generator (GPT-style)
Generates comprehensive, personalized learning roadmaps with:
- Skill radar analysis
- Gap analysis with % mastery
- 6-month and 2-year roadmaps
- Stage-by-stage progress tracking
- Learning milestones
- Required projects
- Expected outcomes (job title + salary range)
"""
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np

from backend.api.utils.career_role_normalizer import DEFAULT_CAREER, normalize_career


class CareerRoadmapGenerator:
    """Generate comprehensive career roadmaps"""
    
    # Salary ranges by career path (Egypt market, EGP/year)
    SALARY_RANGES = {
        "Software Development": {"entry": 100000, "mid": 200000, "senior": 400000},
        "Artificial Intelligence": {"entry": 160000, "mid": 320000, "senior": 650000},
        "Data Science": {"entry": 120000, "mid": 240000, "senior": 480000},
        "Cybersecurity": {"entry": 130000, "mid": 260000, "senior": 520000},
        "Networks": {"entry": 110000, "mid": 220000, "senior": 440000},
        "Cloud Computing": {"entry": 140000, "mid": 280000, "senior": 550000},
        "UI/UX Design": {"entry": 90000, "mid": 180000, "senior": 360000},
        "Information Systems": {"entry": 95000, "mid": 190000, "senior": 380000},
        "Database Administration": {"entry": 105000, "mid": 210000, "senior": 420000},
        "Game Development": {"entry": 90000, "mid": 190000, "senior": 390000},
    }
    
    # Job titles by career path
    JOB_TITLES = {
        "Software Development": ["Junior Developer", "Software Developer", "Senior Software Developer"],
        "Artificial Intelligence": ["Junior AI Engineer", "Machine Learning Engineer", "Senior AI Engineer"],
        "Data Science": ["Junior Data Analyst", "Data Scientist", "Senior Data Scientist"],
        "Cybersecurity": ["SOC Analyst", "Security Engineer", "Security Architect"],
        "Networks": ["Network Engineer", "Network Administrator", "Network Architect"],
        "Cloud Computing": ["Cloud Engineer", "DevOps Engineer", "Cloud Solutions Architect"],
        "UI/UX Design": ["UI Designer", "UX Designer", "Product Designer"],
        "Information Systems": ["Business Analyst", "Systems Analyst", "IT Consultant Assistant"],
        "Database Administration": ["Database Administrator", "SQL Developer", "Data Warehouse Developer"],
        "Game Development": ["Unity Game Developer", "Gameplay Programmer", "Game Designer"],
    }
    
    def __init__(self):
        """Initialize roadmap generator"""
        self.base_dir = Path(__file__).resolve().parents[1]
        
    def generate_roadmap(
        self,
        student_profile: Dict[str, Any],
        digital_twin: Dict[str, Any],
        career_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate comprehensive roadmap for a student
        
        Args:
            student_profile: Student input data
            digital_twin: Generated digital twin data
            career_path: Optional explicit career path
            
        Returns:
            Complete roadmap dictionary
        """
        # Determine career path
        if not career_path:
            career_path = (
                digital_twin.get("best_track")
                or digital_twin.get("target_track")
                or student_profile.get("desired_career_path")
                or DEFAULT_CAREER
            )
        career_path = normalize_career(career_path)
        
        # Extract skills data
        current_skills = student_profile.get("technical_skills", [])
        missing_skills = digital_twin.get("missing_skills", [])
        all_required_skills = current_skills + missing_skills
        
        # Calculate skill mastery percentages
        skill_mastery = self._calculate_skill_mastery(current_skills, all_required_skills)
        
        # Generate roadmap stages
        six_month_roadmap = self._generate_six_month_roadmap(
            career_path, current_skills, missing_skills, student_profile
        )
        two_year_roadmap = self._generate_two_year_roadmap(
            career_path, six_month_roadmap
        )
        
        # Generate milestones and projects
        milestones = self._generate_milestones(career_path, six_month_roadmap)
        projects = self._generate_projects(career_path, current_skills)
        
        # Calculate expected outcomes
        expected_outcomes = self._calculate_expected_outcomes(
            career_path, skill_mastery, student_profile.get("academic_level", "Junior")
        )
        
        # Build comprehensive roadmap
        roadmap = {
            "student_id": student_profile.get("student_id"),
            "student_name": student_profile.get("full_name", "Student"),
            "career_path": career_path,
            "generated_at": datetime.now().isoformat(),
            "skill_analysis": {
                "learned_skills": current_skills,
                "missing_skills": missing_skills,
                "skill_mastery": skill_mastery,
                "total_skills": len(all_required_skills),
                "learned_skill_count": len(current_skills),
                "mastery_percentage": round((len(current_skills) / max(len(all_required_skills), 1)) * 100, 1)
            },
            "six_month_roadmap": six_month_roadmap,
            "two_year_roadmap": two_year_roadmap,
            "milestones": milestones,
            "projects": projects,
            "expected_outcomes": expected_outcomes,
            "progress_tracking": {
                "current_stage": "Beginner",
                "completion_percentage": 0,
                "stages_completed": 0,
                "total_stages": len(six_month_roadmap.get("stages", []))
            }
        }
        
        return roadmap
    
    def _calculate_skill_mastery(
        self,
        current_skills: List[str],
        all_required_skills: List[str]
    ) -> Dict[str, float]:
        """Calculate mastery percentage for each skill"""
        mastery = {}
        
        for skill in all_required_skills:
            if skill in current_skills:
                # Assume mastery based on skill presence
                # In production, this could use grades, projects, etc.
                mastery[skill] = 100.0
            else:
                mastery[skill] = 0.0
        
        return mastery
    
    def _generate_six_month_roadmap(
        self,
        career_path: str,
        current_skills: List[str],
        missing_skills: List[str],
        student_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate 6-month learning roadmap"""
        
        # Split missing skills into stages
        beginner_skills = missing_skills[:5] if len(missing_skills) > 0 else []
        next_missing_skills = missing_skills[5:10] if len(missing_skills) > 5 else []
        advanced_skills = missing_skills[10:15] if len(missing_skills) > 10 else []
        
        stages = [
            {
                "stage": "Beginner",
                "duration": "4-6 weeks",
                "focus": "Fundamentals & Core Concepts",
                "missing_skills": beginner_skills,
                "courses": self._get_stage_courses(career_path, "Beginner"),
                "certifications": [],
                "projects": self._get_stage_projects(career_path, "Beginner"),
                "milestones": [
                    "Complete fundamentals course",
                    "Build first project",
                    "Pass assessment quiz"
                ]
            },
            {
                "stage": "Intermediate",
                "duration": "6-8 weeks",
                "focus": "Application & Practice",
                "missing_skills": next_missing_skills,
                "courses": self._get_stage_courses(career_path, "Intermediate"),
                "certifications": self._get_certifications(career_path)[:1],
                "projects": self._get_stage_projects(career_path, "Intermediate"),
                "milestones": [
                    "Complete intermediate course",
                    "Build portfolio project",
                    "Earn first certification"
                ]
            },
            {
                "stage": "Advanced",
                "duration": "8-10 weeks",
                "focus": "Mastery & Job Readiness",
                "missing_skills": advanced_skills,
                "courses": self._get_stage_courses(career_path, "Advanced"),
                "certifications": self._get_certifications(career_path)[1:2],
                "projects": self._get_stage_projects(career_path, "Advanced"),
                "milestones": [
                    "Complete advanced course",
                    "Build capstone project",
                    "Earn professional certification",
                    "Prepare for interviews"
                ]
            }
        ]
        
        return {
            "timeline": "6 months",
            "stages": stages,
            "total_duration_weeks": sum([int(s["duration"].split("-")[1].split()[0]) for s in stages])
        }
    
    def _generate_two_year_roadmap(
        self,
        career_path: str,
        six_month_roadmap: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate 2-year career progression roadmap"""
        
        phases = [
            {
                "phase": "Foundation (Months 1-6)",
                "focus": "Learning & Skill Building",
                "outcomes": [
                    "Master core skills",
                    "Complete certifications",
                    "Build portfolio"
                ],
                "job_title": self.JOB_TITLES.get(career_path, ["Junior Role", "Mid-Level Role", "Senior Role"])[0]
            },
            {
                "phase": "Growth (Months 7-12)",
                "focus": "Experience & Specialization",
                "outcomes": [
                    "Gain practical experience",
                    "Specialize in niche area",
                    "Contribute to open source"
                ],
                "job_title": self.JOB_TITLES.get(career_path, ["Junior Role", "Mid-Level Role", "Senior Role"])[1]
            },
            {
                "phase": "Mastery (Months 13-18)",
                "focus": "Leadership & Advanced Skills",
                "outcomes": [
                    "Lead projects",
                    "Mentor others",
                    "Advanced certifications"
                ],
                "job_title": self.JOB_TITLES.get(career_path, ["Junior Role", "Mid-Level Role", "Senior Role"])[1]
            },
            {
                "phase": "Expertise (Months 19-24)",
                "focus": "Architecture & Strategy",
                "outcomes": [
                    "Design systems",
                    "Make technical decisions",
                    "Industry recognition"
                ],
                "job_title": self.JOB_TITLES.get(career_path, ["Junior Role", "Mid-Level Role", "Senior Role"])[2]
            }
        ]
        
        return {
            "timeline": "2 years",
            "phases": phases
        }
    
    def _generate_milestones(
        self,
        career_path: str,
        six_month_roadmap: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate learning milestones"""
        milestones = []
        
        for stage in six_month_roadmap.get("stages", []):
            for milestone_text in stage.get("milestones", []):
                milestones.append({
                    "text": milestone_text,
                    "stage": stage["stage"],
                    "estimated_date": None,  # Would calculate based on start date
                    "completed": False
                })
        
        return milestones
    
    def _generate_projects(
        self,
        career_path: str,
        current_skills: List[str]
    ) -> List[Dict[str, Any]]:
        """Generate required projects"""
        project_templates = {
            "Software Development": [
                {"name": "Portfolio Website", "difficulty": "Beginner", "skills": ["HTML", "CSS", "JavaScript"]},
                {"name": "REST API", "difficulty": "Intermediate", "skills": ["Node.js", "Express"]},
                {"name": "Full Stack E-commerce", "difficulty": "Advanced", "skills": ["React", "Backend", "Database"]},
            ],
            "Artificial Intelligence": [
                {"name": "AI Classifier", "difficulty": "Beginner", "skills": ["Python", "Scikit-Learn"]},
                {"name": "Computer Vision Prototype", "difficulty": "Intermediate", "skills": ["OpenCV", "CNN"]},
                {"name": "Model Deployment Project", "difficulty": "Advanced", "skills": ["PyTorch", "API Deployment"]},
            ],
            "Data Science": [
                {"name": "Exploratory Data Analysis", "difficulty": "Beginner", "skills": ["Python", "Pandas", "Matplotlib"]},
                {"name": "Predictive Model", "difficulty": "Intermediate", "skills": ["Scikit-learn", "ML"]},
                {"name": "End-to-End ML Pipeline", "difficulty": "Advanced", "skills": ["MLOps", "Deployment"]}
            ],
            "Cloud Computing": [
                {"name": "Static Website on S3", "difficulty": "Beginner", "skills": ["AWS", "S3"]},
                {"name": "Serverless API", "difficulty": "Intermediate", "skills": ["Lambda", "API Gateway"]},
                {"name": "Microservices Architecture", "difficulty": "Advanced", "skills": ["Kubernetes", "Docker"]}
            ],
            "Cybersecurity": [
                {"name": "Security Audit Lab", "difficulty": "Beginner", "skills": ["Linux", "Network Security"]},
                {"name": "Incident Response Playbook", "difficulty": "Intermediate", "skills": ["SIEM", "Log Analysis"]},
                {"name": "Secure Cloud Baseline", "difficulty": "Advanced", "skills": ["Cloud Security", "Automation"]},
            ],
            "Networks": [
                {"name": "Packet Tracer Topology", "difficulty": "Beginner", "skills": ["Subnetting", "Routing"]},
                {"name": "Secure Office Network", "difficulty": "Intermediate", "skills": ["VLANs", "Firewalls"]},
                {"name": "Hybrid Network Plan", "difficulty": "Advanced", "skills": ["VPN", "Cloud Networking"]},
            ],
            "UI/UX Design": [
                {"name": "Mobile App Wireframes", "difficulty": "Beginner", "skills": ["Figma", "Wireframing"]},
                {"name": "Clickable Product Prototype", "difficulty": "Intermediate", "skills": ["Prototyping", "User Flows"]},
                {"name": "Design System Case Study", "difficulty": "Advanced", "skills": ["Design Systems", "Usability Testing"]},
            ],
        }
        
        return project_templates.get(career_path, project_templates[DEFAULT_CAREER])
    
    def _calculate_expected_outcomes(
        self,
        career_path: str,
        skill_mastery: Dict[str, float],
        academic_level: str
    ) -> Dict[str, Any]:
        """Calculate expected job title and salary range"""
        
        # Determine level based on mastery
        avg_mastery = np.mean(list(skill_mastery.values())) if skill_mastery else 0
        
        if avg_mastery < 30:
            level = "entry"
            job_title = self.JOB_TITLES.get(career_path, ["Junior Role"])[0]
        elif avg_mastery < 70:
            level = "mid"
            job_title = self.JOB_TITLES.get(career_path, ["Mid-Level Role"])[1]
        else:
            level = "senior"
            job_title = self.JOB_TITLES.get(career_path, ["Senior Role"])[2]
        
        salary_range = self.SALARY_RANGES.get(career_path, {"entry": 100000, "mid": 200000, "senior": 400000})
        
        return {
            "job_title": job_title,
            "salary_range": {
                "min": salary_range[level],
                "max": salary_range[level] * 1.5,
                "currency": "EGP/year"
            },
            "estimated_timeline": "6-12 months" if level == "entry" else "12-24 months",
            "confidence": "High" if avg_mastery > 50 else "Medium"
        }
    
    def _get_stage_courses(self, career_path: str, stage: str) -> List[str]:
        """Get courses for a specific stage"""
        # This would integrate with course recommender
        return [f"{career_path} {stage} Course"]
    
    def _get_stage_projects(self, career_path: str, stage: str) -> List[str]:
        """Get projects for a specific stage"""
        projects = self._generate_projects(career_path, [])
        return [p["name"] for p in projects if p["difficulty"].lower() == stage.lower()]
    
    def _get_certifications(self, career_path: str) -> List[str]:
        """Get certifications for career path"""
        certs = {
            "Software Development": ["Oracle Java Associate", "Meta Front-End Developer"],
            "Artificial Intelligence": ["TensorFlow Developer", "AWS ML Specialty"],
            "Cloud Computing": ["AWS Cloud Practitioner", "AWS Solutions Architect"],
            "Data Science": ["Google Data Analytics", "Azure Data Scientist"],
            "Cybersecurity": ["CompTIA Security+", "CEH"],
            "Networks": ["Cisco CCNA", "Huawei HCIA-Datacom"],
            "UI/UX Design": ["Google UX Design", "Figma UI/UX Design"],
            "Database Administration": ["Oracle Database SQL", "Microsoft Azure Database"],
        }
        return certs.get(career_path, ["Industry Certification"])

