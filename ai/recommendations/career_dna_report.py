"""
Auto-Generate Student Profile Summary - Career DNA Report
Generates comprehensive career analysis including:
- Career DNA Report
- Personality-based recommendations
- Strengths and weaknesses
- Industry alignment score
- Project suggestions
- Best tech stack for them
"""
from typing import Dict, List, Any, Optional
import json
from datetime import datetime
import numpy as np

from backend.api.utils.career_role_normalizer import DEFAULT_CAREER, normalize_career


class CareerDNAReportGenerator:
    """Generate Career DNA Report for students"""
    
    # Industry alignment factors
    INDUSTRY_FACTORS = {
        "Software Development": {
            "skills": ["Python", "JavaScript", "Git / GitHub", "Software Testing Basics"],
            "personality": ["problem-solver", "collaborative", "code-quality-focused"],
            "projects": ["web applications", "APIs", "full-stack systems"],
        },
        "Artificial Intelligence": {
            "skills": ["Python", "AI Fundamentals", "Machine Learning Basics", "Model Evaluation"],
            "personality": ["innovative", "research-oriented", "mathematical"],
            "projects": ["model training", "computer vision", "NLP applications"],
        },
        "Data Science": {
            "skills": ["Python", "SQL", "Statistics", "Machine Learning"],
            "personality": ["analytical", "detail-oriented", "curious"],
            "projects": ["data analysis", "visualization", "predictive modeling"]
        },
        "Cloud Computing": {
            "skills": ["AWS", "Docker", "Kubernetes", "Terraform"],
            "personality": ["systematic", "scalable-thinking", "infrastructure-focused"],
            "projects": ["cloud deployments", "microservices", "infrastructure automation"]
        },
        "Cybersecurity": {
            "skills": ["Networking", "Linux", "Python", "PenTesting"],
            "personality": ["security-minded", "analytical", "ethical"],
            "projects": ["vulnerability assessment", "security tools", "penetration testing"]
        },
        "Networks": {
            "skills": ["Networking Fundamentals", "IP Addressing", "Routing Basics", "Network Security Basics"],
            "personality": ["systematic", "detail-oriented", "support-focused"],
            "projects": ["network topologies", "secure routing", "monitoring plans"],
        },
        "UI/UX Design": {
            "skills": ["Figma", "Wireframing", "Prototyping", "Usability Testing"],
            "personality": ["creative", "user-focused", "collaborative"],
            "projects": ["wireframes", "interactive prototypes", "case studies"],
        },
    }
    
    # Tech stack recommendations by career
    TECH_STACKS = {
        "Software Development": {
            "languages": ["Python", "Java", "JavaScript", "TypeScript"],
            "frameworks": ["React", "Node.js", "Spring", "Django"],
            "tools": ["Git", "Docker", "Jenkins", "VS Code"],
            "databases": ["PostgreSQL", "MySQL", "MongoDB"],
        },
        "Artificial Intelligence": {
            "languages": ["Python"],
            "frameworks": ["TensorFlow", "PyTorch", "Scikit-learn", "Keras"],
            "tools": ["Jupyter", "MLflow", "Docker", "Git"],
            "databases": ["PostgreSQL", "MongoDB"],
        },
        "Data Science": {
            "languages": ["Python", "R", "SQL"],
            "frameworks": ["Pandas", "NumPy", "Scikit-learn", "TensorFlow"],
            "tools": ["Jupyter", "Tableau", "Power BI", "Git"],
            "databases": ["PostgreSQL", "MongoDB", "Redis"]
        },
        "Cloud Computing": {
            "languages": ["Python", "Go", "Terraform"],
            "frameworks": ["AWS SDK", "Kubernetes", "Docker"],
            "tools": ["Terraform", "Ansible", "Jenkins", "Git"],
            "databases": ["DynamoDB", "RDS", "S3"]
        },
        "Cybersecurity": {
            "languages": ["Python", "Bash", "PowerShell"],
            "frameworks": ["Security Tooling", "SIEM"],
            "tools": ["Linux", "Wireshark", "Burp Suite", "Git"],
            "databases": ["Log Stores", "PostgreSQL"],
        },
        "Networks": {
            "languages": ["Python", "Bash"],
            "frameworks": ["Network Automation"],
            "tools": ["Packet Tracer", "Wireshark", "Linux", "Git"],
            "databases": ["Configuration Repositories"],
        },
        "UI/UX Design": {
            "languages": ["HTML", "CSS", "JavaScript"],
            "frameworks": ["Design Systems", "CSS Frameworks"],
            "tools": ["Figma", "FigJam", "Git", "Accessibility Checkers"],
            "databases": ["Research Repositories"],
        },
    }
    
    def __init__(self):
        """Initialize Career DNA Report generator"""
        pass
    
    def generate_report(
        self,
        student_profile: Dict[str, Any],
        digital_twin: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate comprehensive Career DNA Report
        
        Args:
            student_profile: Student input data
            digital_twin: Generated digital twin data
            
        Returns:
            Complete Career DNA Report
        """
        career_path = normalize_career(
            digital_twin.get("best_track")
            or digital_twin.get("target_track")
            or student_profile.get("desired_career_path")
            or DEFAULT_CAREER
        )
        
        # Analyze personality traits
        personality_traits = self._analyze_personality(student_profile, digital_twin)
        
        # Calculate industry alignment
        industry_alignment = self._calculate_industry_alignment(
            career_path, student_profile, digital_twin
        )
        
        # Identify strengths and weaknesses
        strengths_weaknesses = self._identify_strengths_weaknesses(
            student_profile, digital_twin, career_path
        )
        
        # Generate project suggestions
        project_suggestions = self._generate_project_suggestions(
            career_path, student_profile, digital_twin
        )
        
        # Recommend tech stack
        tech_stack = self._recommend_tech_stack(career_path, student_profile)
        
        # Generate personalized insights
        insights = self._generate_insights(
            student_profile, digital_twin, career_path, personality_traits
        )
        
        report = {
            "student_id": student_profile.get("student_id"),
            "student_name": student_profile.get("full_name", "Student"),
            "generated_at": datetime.now().isoformat(),
            "career_path": career_path,
            "career_dna": {
                "personality_traits": personality_traits,
                "industry_alignment_score": industry_alignment,
                "alignment_breakdown": self._breakdown_alignment(
                    career_path, student_profile, digital_twin
                )
            },
            "strengths_weaknesses": strengths_weaknesses,
            "project_suggestions": project_suggestions,
            "recommended_tech_stack": tech_stack,
            "personalized_insights": insights,
            "career_recommendations": self._generate_career_recommendations(
                career_path, industry_alignment, personality_traits
            )
        }
        
        return report
    
    def _analyze_personality(
        self,
        student_profile: Dict[str, Any],
        digital_twin: Dict[str, Any]
    ) -> Dict[str, float]:
        """Analyze personality traits from profile"""
        traits = {}
        
        # Analyze from skills and interests
        technical_skills = student_profile.get("technical_skills", [])
        interests = student_profile.get("interests", [])
        hobbies = student_profile.get("hobbies", [])
        
        # Analytical (based on data/ML skills)
        analytical_skills = ["Python", "SQL", "Statistics", "Data Analysis"]
        traits["analytical"] = len(set(technical_skills) & set(analytical_skills)) / max(len(analytical_skills), 1)
        
        # Creative (based on design/frontend skills)
        creative_skills = ["Design", "UI/UX", "Frontend", "JavaScript"]
        traits["creative"] = len(set(technical_skills) & set(creative_skills)) / max(len(creative_skills), 1)
        
        # Collaborative (based on team projects, soft skills)
        soft_skills = student_profile.get("soft_skills", [])
        traits["collaborative"] = len(soft_skills) / 10.0  # Normalize
        
        # Problem-solving (based on programming skills)
        programming_skills = ["Python", "Java", "C++", "JavaScript", "Problem Solving"]
        traits["problem_solver"] = len(set(technical_skills) & set(programming_skills)) / max(len(programming_skills), 1)
        
        # Leadership (based on leadership mentions)
        leadership_keywords = ["leadership", "team", "lead", "manage"]
        has_leadership = any(
            keyword in str(soft_skills).lower() or keyword in str(interests).lower()
            for keyword in leadership_keywords
        )
        traits["leadership"] = 0.8 if has_leadership else 0.3
        
        # Innovation (based on cutting-edge skills)
        innovative_skills = ["AI", "Machine Learning", "Blockchain", "Cloud"]
        traits["innovative"] = len(set(technical_skills) & set(innovative_skills)) / max(len(innovative_skills), 1)
        
        return {k: round(v * 100, 1) for k, v in traits.items()}
    
    def _calculate_industry_alignment(
        self,
        career_path: str,
        student_profile: Dict[str, Any],
        digital_twin: Dict[str, Any]
    ) -> float:
        """Calculate industry alignment score"""
        if career_path not in self.INDUSTRY_FACTORS:
            return 50.0
        
        factors = self.INDUSTRY_FACTORS[career_path]
        student_skills = student_profile.get("technical_skills", [])
        
        # Skill alignment (60%)
        required_skills = factors["skills"]
        skill_match = len(set(student_skills) & set(required_skills)) / max(len(required_skills), 1)
        
        # Personality alignment (25%)
        personality_traits = self._analyze_personality(student_profile, digital_twin)
        required_personality = factors["personality"]
        personality_scores = [personality_traits.get(trait.replace("-", "_"), 0) for trait in required_personality]
        personality_match = np.mean(personality_scores) / 100.0 if personality_scores else 0.5
        
        # Project interest (15%)
        student_interests = student_profile.get("interests", []) + student_profile.get("hobbies", [])
        required_projects = factors["projects"]
        interest_match = len(set([i.lower() for i in student_interests]) & set([p.lower() for p in required_projects])) / max(len(required_projects), 1)
        
        # Weighted alignment
        alignment = (skill_match * 0.60 + personality_match * 0.25 + interest_match * 0.15) * 100
        
        return round(alignment, 1)
    
    def _breakdown_alignment(
        self,
        career_path: str,
        student_profile: Dict[str, Any],
        digital_twin: Dict[str, Any]
    ) -> Dict[str, float]:
        """Break down alignment by factors"""
        factors = self.INDUSTRY_FACTORS.get(career_path, {})
        student_skills = student_profile.get("technical_skills", [])
        
        skill_match = len(set(student_skills) & set(factors.get("skills", []))) / max(len(factors.get("skills", [])), 1)
        
        personality_traits = self._analyze_personality(student_profile, digital_twin)
        required_personality = factors.get("personality", [])
        personality_scores = [personality_traits.get(trait.replace("-", "_"), 0) for trait in required_personality]
        personality_match = np.mean(personality_scores) / 100.0 if personality_scores else 0.5
        
        return {
            "skills_alignment": round(skill_match * 100, 1),
            "personality_alignment": round(personality_match * 100, 1),
            "interest_alignment": 75.0  # Default
        }
    
    def _identify_strengths_weaknesses(
        self,
        student_profile: Dict[str, Any],
        digital_twin: Dict[str, Any],
        career_path: str
    ) -> Dict[str, Any]:
        """Identify strengths and weaknesses"""
        student_skills = student_profile.get("technical_skills", [])
        missing_skills = digital_twin.get("missing_skills", [])
        
        # Strengths: skills student has that are relevant
        factors = self.INDUSTRY_FACTORS.get(career_path, {})
        required_skills = factors.get("skills", [])
        strengths = [skill for skill in student_skills if skill in required_skills]
        
        # Weaknesses: missing critical skills
        weaknesses = [skill for skill in missing_skills if skill in required_skills]
        
        # Additional strengths from personality
        personality_traits = self._analyze_personality(student_profile, digital_twin)
        top_traits = sorted(personality_traits.items(), key=lambda x: x[1], reverse=True)[:3]
        strength_traits = [trait.replace("_", " ").title() for trait, score in top_traits if score > 60]
        
        return {
            "strengths": {
                "technical_skills": strengths[:5],
                "personality_traits": strength_traits,
                "soft_skills": student_profile.get("soft_skills", [])[:5]
            },
            "weaknesses": {
                "missing_skills": weaknesses[:5],
                "skill_gaps": len(missing_skills),
                "improvement_areas": self._identify_improvement_areas(career_path, student_profile)
            }
        }
    
    def _identify_improvement_areas(
        self,
        career_path: str,
        student_profile: Dict[str, Any]
    ) -> List[str]:
        """Identify areas for improvement"""
        factors = self.INDUSTRY_FACTORS.get(career_path, {})
        student_skills = student_profile.get("technical_skills", [])
        required_skills = factors.get("skills", [])
        
        missing = [skill for skill in required_skills if skill not in student_skills]
        return missing[:3]
    
    def _generate_project_suggestions(
        self,
        career_path: str,
        student_profile: Dict[str, Any],
        digital_twin: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate personalized project suggestions"""
        projects = []
        
        # Beginner project
        projects.append({
            "name": f"{career_path} Fundamentals Project",
            "difficulty": "Beginner",
            "duration": "2-3 weeks",
            "skills_gained": self.INDUSTRY_FACTORS.get(career_path, {}).get("skills", [])[:3],
            "description": f"Build a foundational project to demonstrate core {career_path} concepts"
        })
        
        # Intermediate project
        projects.append({
            "name": f"{career_path} Portfolio Project",
            "difficulty": "Intermediate",
            "duration": "4-6 weeks",
            "skills_gained": self.INDUSTRY_FACTORS.get(career_path, {}).get("skills", []),
            "description": f"Create a comprehensive project showcasing {career_path} expertise"
        })
        
        # Advanced project
        projects.append({
            "name": f"{career_path} Capstone Project",
            "difficulty": "Advanced",
            "duration": "8-12 weeks",
            "skills_gained": self.INDUSTRY_FACTORS.get(career_path, {}).get("skills", []) + ["Deployment", "Testing"],
            "description": f"Develop a production-ready {career_path} solution"
        })
        
        return projects
    
    def _recommend_tech_stack(
        self,
        career_path: str,
        student_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Recommend best tech stack"""
        career_path = normalize_career(career_path)
        if career_path not in self.TECH_STACKS:
            career_path = DEFAULT_CAREER
        
        stack = self.TECH_STACKS[career_path].copy()
        
        # Add learning resources
        stack["learning_resources"] = [
            "Official Documentation",
            "Interactive Tutorials",
            "Video Courses",
            "Community Forums"
        ]
        
        return stack
    
    def _generate_insights(
        self,
        student_profile: Dict[str, Any],
        digital_twin: Dict[str, Any],
        career_path: str,
        personality_traits: Dict[str, float]
    ) -> List[str]:
        """Generate personalized insights"""
        insights = []
        
        # Career path insight
        insights.append(
            f"Your profile aligns {self._calculate_industry_alignment(career_path, student_profile, digital_twin):.0f}% "
            f"with {career_path}, making it an excellent fit for your skills and interests."
        )
        
        # Personality insight
        top_trait = max(personality_traits.items(), key=lambda x: x[1])
        insights.append(
            f"Your strongest trait is {top_trait[0].replace('_', ' ').title()} ({top_trait[1]:.0f}%), "
            f"which is highly valued in {career_path} roles."
        )
        
        # Skills insight
        student_skills = student_profile.get("technical_skills", [])
        if len(student_skills) >= 5:
            insights.append(
                f"You have a strong foundation with {len(student_skills)} technical skills. "
                f"Focus on deepening expertise in your top 3 skills."
            )
        else:
            insights.append(
                f"Consider expanding your skill set. Focus on learning the core technologies "
                f"for {career_path} to increase your marketability."
            )
        
        return insights
    
    def _generate_career_recommendations(
        self,
        career_path: str,
        industry_alignment: float,
        personality_traits: Dict[str, float]
    ) -> List[str]:
        """Generate career recommendations"""
        recommendations = []
        
        if industry_alignment >= 80:
            recommendations.append("You're highly aligned with this career path. Consider pursuing advanced certifications.")
        elif industry_alignment >= 60:
            recommendations.append("Good alignment. Focus on filling skill gaps to reach 80%+ alignment.")
        else:
            recommendations.append("Consider exploring related career paths or focusing on core skill development.")
        
        # Personality-based recommendations
        if personality_traits.get("analytical", 0) > 70:
            recommendations.append("Your analytical strength makes you well-suited for data-driven roles.")
        
        if personality_traits.get("innovative", 0) > 70:
            recommendations.append("Your innovative mindset aligns with cutting-edge technology roles.")
        
        return recommendations

