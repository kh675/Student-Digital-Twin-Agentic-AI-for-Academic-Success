from __future__ import annotations

from typing import Any, Dict, Iterable, List, Sequence


ROLE_SKILLS = {
    "Software Development": {
        "Frontend Developer": ["HTML", "CSS", "JavaScript", "React", "Responsive Design", "Git / GitHub", "API Integration", "UI Components", "Web Accessibility Basics", "Deployment Basics"],
        "Backend Developer": ["Python", "JavaScript Backend", "REST APIs", "Databases", "SQL", "Authentication", "Authorization", "Backend Frameworks", "Git / GitHub", "API Security", "Server Deployment Basics"],
        "Full Stack Developer": ["HTML", "CSS", "JavaScript", "React", "Backend APIs", "Databases", "SQL", "Authentication", "Git / GitHub", "Full Stack Deployment"],
        "Mobile App Developer": ["Mobile UI Design", "Flutter", "React Native", "Dart", "JavaScript", "App Navigation", "State Management", "API Integration", "Local Storage", "Firebase Basics", "Git / GitHub", "App Deployment Basics"],
        "Desktop Application Developer": ["C#", "Java", "Desktop UI", "Object-Oriented Programming", "File Handling", "Database Integration", "SQL", "Application Architecture", "Error Handling", "Git / GitHub", "Desktop App Packaging"],
        "Software Tester / QA": ["Software Testing Basics", "Test Cases", "Bug Reporting", "Manual Testing", "Functional Testing", "Regression Testing", "API Testing Basics", "Selenium Basics", "QA Documentation", "Git / GitHub Basics"],
    },
    "Artificial Intelligence": {
        "AI Engineer": ["Python", "AI Fundamentals", "Machine Learning Basics", "Data Preprocessing", "Model Training", "Model Evaluation", "Math for AI", "Neural Networks Basics", "AI Project Building", "Model Deployment Basics"],
        "Machine Learning Engineer": ["Python", "Statistics Basics", "Data Preprocessing", "Supervised Learning", "Unsupervised Learning", "Model Evaluation", "Feature Engineering", "Scikit-Learn", "ML Pipelines", "Model Deployment Basics"],
        "Deep Learning Engineer": ["Python", "Neural Networks", "TensorFlow", "PyTorch", "CNN Basics", "RNN Basics", "Data Preprocessing", "Model Training", "GPU Basics", "Model Optimization", "Deep Learning Deployment"],
        "Computer Vision Engineer": ["Python", "Image Processing", "OpenCV", "CNN Basics", "Object Detection", "Image Classification", "Data Annotation", "Model Training", "Computer Vision Projects", "Vision Model Deployment"],
        "NLP Engineer": ["Python", "Text Preprocessing", "NLP Fundamentals", "Tokenization", "Text Classification", "Sentiment Analysis", "Transformers Basics", "Chatbot Basics", "NLP Datasets", "NLP Model Deployment"],
        "AI Research Assistant": ["Python", "AI Fundamentals", "Research Paper Reading", "Experiment Design", "Data Analysis", "Model Evaluation", "Academic Writing", "Research Documentation", "Literature Review", "Reproducible Experiments"],
    },
    "Data Science": {
        "Data Analyst": ["Excel", "SQL", "Python Basics", "Data Cleaning", "Data Visualization", "Statistics Basics", "Dashboard Building", "Power BI", "Tableau", "Business Reporting", "Data Storytelling"],
        "Data Scientist": ["Python", "SQL", "Statistics", "Data Cleaning", "Data Visualization", "Machine Learning Basics", "Feature Engineering", "Model Evaluation", "Jupyter Notebook", "Data Science Portfolio"],
        "Business Intelligence Analyst": ["Excel", "SQL", "Power BI", "Tableau", "Dashboard Design", "KPI Analysis", "Business Reporting", "Data Modeling Basics", "Data Cleaning", "Presentation Skills", "Business Decision Analysis"],
        "Data Engineer": ["SQL", "Python", "Database Basics", "ETL Concepts", "Data Pipelines", "Data Warehousing Basics", "Data Cleaning", "Cloud Data Basics", "APIs for Data", "Workflow Automation"],
        "Machine Learning Analyst": ["Python", "SQL", "Data Analysis", "Machine Learning Basics", "Model Evaluation", "Statistics Basics", "Data Visualization", "Business Interpretation", "ML Reporting", "Dashboard for ML Results"],
    },
    "Cybersecurity": {
        "Cybersecurity Analyst": ["Cybersecurity Fundamentals", "Network Security Basics", "Common Cyber Attacks", "Risk Assessment", "Security Tools Basics", "Log Analysis", "Incident Response Basics", "Security Reporting", "Linux Basics", "Security Awareness"],
        "SOC Analyst": ["SOC Fundamentals", "Log Analysis", "SIEM Basics", "Incident Detection", "Alert Investigation", "Threat Intelligence Basics", "Network Security Basics", "Linux Basics", "Security Reporting", "Incident Response Basics"],
        "Penetration Tester": ["Ethical Hacking Basics", "Linux Basics", "Networking Basics", "Web Vulnerabilities", "OWASP Top 10", "Reconnaissance", "Vulnerability Scanning", "Burp Suite Basics", "Legal Lab Practice", "Pentest Reporting"],
        "Security Engineer": ["System Security", "Network Security", "Firewall Basics", "Access Control", "Cloud Security Basics", "Secure Configuration", "Vulnerability Management", "Security Automation Basics", "Incident Response", "Security Documentation"],
        "Digital Forensics Analyst": ["Digital Forensics Basics", "Evidence Handling", "File System Basics", "Disk Analysis Basics", "Memory Analysis Basics", "Log Analysis", "Incident Investigation", "Forensic Tools Basics", "Report Writing", "Chain of Custody Basics"],
    },
    "Networks": {
        "Network Engineer": ["Networking Fundamentals", "IP Addressing", "Subnetting", "Routing Basics", "Switching Basics", "VLANs", "Network Troubleshooting", "Packet Tracer", "Network Security Basics", "Network Documentation"],
        "Network Administrator": ["Network Administration Basics", "Router Configuration", "Switch Configuration", "User Access Management", "Network Monitoring", "Troubleshooting", "Wi-Fi Basics", "Backup Configuration", "Network Documentation", "Helpdesk Communication"],
        "Network Security Engineer": ["Network Security Basics", "Firewalls", "VPNs", "IDS / IPS Basics", "Secure Network Design", "Access Control", "Threat Detection", "Network Monitoring", "Incident Response Basics", "Security Documentation"],
        "Cloud Network Engineer": ["Cloud Networking Basics", "Virtual Networks", "Subnets", "Routing in Cloud", "VPN Basics", "Load Balancing Basics", "Cloud Security Groups", "Hybrid Networking Basics", "Cloud Monitoring", "Cloud Network Documentation"],
        "Technical Support Network Specialist": ["Networking Basics", "Troubleshooting", "Router Basics", "Wi-Fi Basics", "IP Addressing Basics", "Support Ticket Writing", "Customer Communication", "Network Diagnostics", "Basic Security Awareness", "Device Configuration Basics"],
    },
    "Cloud Computing": {
        "Cloud Engineer": ["Cloud Computing Fundamentals", "Cloud Storage", "Cloud Compute", "Cloud Networking", "Linux Basics", "Cloud Security Basics", "Simple Deployment", "Monitoring Basics", "Git / GitHub", "Cloud Cost Basics"],
        "DevOps Engineer": ["Linux", "Git / GitHub", "CI/CD Basics", "Docker", "Cloud Deployment", "Scripting Basics", "Monitoring Basics", "Infrastructure Basics", "Automation Basics", "DevOps Documentation"],
        "Cloud Solutions Architect Assistant": ["Cloud Architecture Basics", "Cloud Services", "Solution Design", "Architecture Diagrams", "Cloud Security Basics", "Cost Optimization Basics", "Scalability Basics", "Cloud Documentation", "Business Requirement Analysis", "Deployment Planning"],
        "Cloud Security Engineer": ["Cloud Security Basics", "Identity and Access Management", "Secure Cloud Configuration", "Cloud Monitoring", "Network Security in Cloud", "Compliance Basics", "Incident Response Basics", "Security Automation Basics", "Vulnerability Management", "Cloud Security Documentation"],
        "Site Reliability Engineer Assistant": ["Linux Basics", "System Monitoring", "Logging Basics", "Cloud Operations", "Deployment Basics", "Incident Response Basics", "Uptime and Reliability", "Automation Basics", "Performance Monitoring", "SRE Documentation"],
    },
    "UI/UX Design": {
        "UI Designer": ["UI Design Principles", "Color Theory", "Typography", "Layout Design", "Figma", "Design Components", "Responsive Design Basics", "Design Systems Basics", "Visual Hierarchy", "UI Portfolio Building"],
        "UX Designer": ["UX Fundamentals", "User Research Basics", "User Personas", "User Flows", "Wireframing", "Prototyping", "Usability Testing", "Information Architecture", "UX Case Study Writing", "Figma"],
        "Product Designer": ["UI Design", "UX Design", "Product Thinking", "User Research", "Wireframing", "Prototyping", "Design Systems", "Usability Testing", "Product Documentation", "Portfolio Case Studies"],
        "UX Researcher": ["User Research Methods", "Survey Design", "Interview Techniques", "User Needs Analysis", "Usability Testing", "Research Documentation", "Data Analysis Basics", "Persona Creation", "Research Reporting", "Presentation Skills"],
        "Frontend UI Developer": ["HTML", "CSS", "JavaScript Basics", "Responsive Design", "UI Implementation", "Figma to Code", "CSS Frameworks", "Accessibility Basics", "Git / GitHub", "Frontend Portfolio"],
    },
    "Information Systems": {
        "Business Analyst": ["Business Analysis Basics", "Requirement Gathering", "Process Modeling", "Use Case Writing", "Business Documentation", "Stakeholder Communication", "Data Analysis Basics", "SQL Basics", "Presentation Skills", "Problem Solving"],
        "Systems Analyst": ["Systems Analysis Basics", "Requirement Analysis", "Use Case Diagrams", "Workflow Modeling", "Database Basics", "System Documentation", "UML Basics", "Stakeholder Communication", "Testing Basics", "Technical Writing"],
        "ERP Specialist": ["ERP Fundamentals", "Business Process Basics", "ERP Modules", "Inventory Workflow", "HR Workflow", "Finance Workflow", "ERP Documentation", "User Support", "Data Entry and Validation", "Process Improvement"],
        "IT Project Coordinator": ["Project Management Basics", "IT Project Lifecycle", "Task Tracking", "Team Communication", "Project Documentation", "Risk Tracking", "Meeting Notes", "Progress Reporting", "Agile Basics", "Time Management"],
        "IT Consultant Assistant": ["IT Consulting Basics", "Requirement Analysis", "Solution Comparison", "Business Process Analysis", "Technical Documentation", "Client Communication", "Presentation Skills", "Case Study Writing", "Problem Solving", "Recommendation Reports"],
    },
    "Database Administration": {
        "Database Administrator": ["Database Fundamentals", "SQL", "Backup and Restore", "User Permissions", "Database Security Basics", "Performance Monitoring", "Indexing Basics", "Database Maintenance", "Data Integrity", "Database Documentation"],
        "SQL Developer": ["SQL", "Joins", "Subqueries", "Stored Procedures", "Views", "Query Optimization", "Database Design Basics", "Reporting Queries", "Data Cleaning with SQL", "SQL Project Building"],
        "Data Warehouse Developer": ["Data Warehouse Basics", "SQL", "ETL Concepts", "Star Schema", "Fact and Dimension Tables", "Data Modeling", "Reporting Data Preparation", "Data Cleaning", "BI Integration Basics", "Warehouse Documentation"],
        "Database Security Assistant": ["Database Security Basics", "User Roles", "Access Control", "Backup Protection", "Audit Logs", "Encryption Basics", "Secure Configuration", "Risk Assessment", "Compliance Basics", "Security Documentation"],
        "Database Performance Analyst": ["SQL Performance Basics", "Indexing", "Query Optimization", "Execution Plans", "Database Monitoring", "Performance Reports", "Slow Query Analysis", "Database Tuning Basics", "Data Volume Analysis", "Performance Documentation"],
    },
    "Game Development": {
        "Unity Game Developer": ["Unity", "Unity Basics", "C# for Games", "2D Game Mechanics", "3D Game Basics", "Player Movement", "Collision System", "UI in Unity", "Game Physics Basics", "Git / GitHub", "Game Publishing Basics"],
        "Unreal Engine Developer": ["Unreal Engine", "Unreal Engine Basics", "Blueprints", "Level Design Basics", "3D Game Basics", "Gameplay Systems", "Materials Basics", "Lighting Basics", "Animation Basics", "Game Optimization Basics", "Unreal Project Packaging"],
        "Gameplay Programmer": ["Programming Fundamentals", "C#", "C++", "Player Controls", "Game Mechanics", "Collision and Physics", "AI for Games Basics", "Scoring Systems", "Game State Management", "Debugging", "Gameplay Prototyping"],
        "Game Designer": ["Game Design Basics", "Game Mechanics", "Level Design Basics", "Game Balance", "Game Design Documents", "Player Experience", "Story and World Basics", "Prototyping", "Playtesting", "Game Portfolio Building"],
        "Game Tester / QA": ["Game Testing Basics", "Bug Reporting", "Test Cases", "Gameplay Testing", "Regression Testing", "Performance Testing Basics", "Platform Testing Basics", "QA Documentation", "Issue Tracking", "Communication Skills"],
    },
}

DEPARTMENT_SKILLS = {
    "Computer Science": [
        "Programming Fundamentals",
        "Object-Oriented Programming",
        "Data Structures",
        "Algorithmic Thinking",
        "Database Basics",
        "SQL",
        "Git / GitHub",
        "Technical Writing",
    ],
    "Artificial Intelligence": [
        "Python",
        "AI Fundamentals",
        "Data Preprocessing",
        "Machine Learning Basics",
        "Model Training",
        "Model Evaluation",
        "Data Visualization",
        "Research Documentation",
    ],
    "Network": [
        "Networking Fundamentals",
        "IP Addressing",
        "Subnetting",
        "Routing Basics",
        "Switching Basics",
        "Network Troubleshooting",
        "Network Security Basics",
        "Network Documentation",
    ],
    "Information System": [
        "Business Analysis Basics",
        "Requirement Gathering",
        "Process Modeling",
        "Database Basics",
        "SQL Basics",
        "Business Documentation",
        "Stakeholder Communication",
        "Technical Writing",
    ],
}

CAREER_CATEGORY_SKILLS = {
    "Software Development": [
        "Software Development Lifecycle",
        "Programming Fundamentals",
        "Clean Code",
        "Debugging",
        "Git / GitHub",
        "Software Testing Basics",
        "Project Documentation",
        "Deployment Basics",
    ],
    "Artificial Intelligence": [
        "AI Fundamentals",
        "Python",
        "Data Preprocessing",
        "Machine Learning Basics",
        "Model Training",
        "Model Evaluation",
        "Jupyter Notebook",
        "Model Deployment Basics",
    ],
    "Data Science": [
        "SQL",
        "Python",
        "Data Cleaning",
        "Data Visualization",
        "Statistics Basics",
        "Dashboard Building",
        "Business Reporting",
        "Data Storytelling",
    ],
    "Cybersecurity": [
        "Cybersecurity Fundamentals",
        "Network Security Basics",
        "Linux Basics",
        "Security Tools Basics",
        "Log Analysis",
        "Incident Response Basics",
        "Security Reporting",
        "Risk Assessment",
    ],
    "Networks": [
        "Networking Fundamentals",
        "IP Addressing",
        "Subnetting",
        "Routing Basics",
        "Switching Basics",
        "Packet Tracer",
        "Network Troubleshooting",
        "Network Documentation",
    ],
    "Cloud Computing": [
        "Cloud Computing Fundamentals",
        "Cloud Storage",
        "Cloud Compute",
        "Cloud Networking",
        "Linux Basics",
        "Cloud Security Basics",
        "Simple Deployment",
        "Monitoring Basics",
    ],
    "UI/UX Design": [
        "UI Design Principles",
        "UX Fundamentals",
        "Figma",
        "Wireframing",
        "Prototyping",
        "Usability Testing",
        "Design Systems Basics",
        "Portfolio Case Studies",
    ],
    "Information Systems": [
        "Business Analysis Basics",
        "Requirement Gathering",
        "Process Modeling",
        "Business Documentation",
        "Stakeholder Communication",
        "SQL Basics",
        "Presentation Skills",
        "Problem Solving",
    ],
    "Database Administration": [
        "Database Fundamentals",
        "SQL",
        "Backup and Restore",
        "User Permissions",
        "Database Security Basics",
        "Performance Monitoring",
        "Query Optimization",
        "Database Documentation",
    ],
    "Game Development": [
        "Game Design Basics",
        "Unity",
        "Unreal Engine",
        "C# for Games",
        "Game Mechanics",
        "Player Controls",
        "Collision and Physics",
        "Game Testing Basics",
    ],
}

SOFT_SKILLS = [
    "Adaptability",
    "Analytical Thinking",
    "Communication",
    "Critical Thinking",
    "Leadership",
    "Presentation Skills",
    "Problem Solving",
    "Project Management Basics",
    "Team Communication",
    "Teamwork",
    "Time Management",
]


PROGRAMMING_LANGUAGES = [
    "C",
    "C#",
    "C++",
    "Java",
    "Python",
    "JavaScript",
    "TypeScript",
    "PHP",
    "Ruby",
    "Go",
    "Swift",
    "Kotlin",
    "Dart",
    "R",
    "SQL",
    "HTML",
    "CSS",
]

ALIASES = {
    "apis": "REST APIs",
    "api": "REST APIs",
    "backend apis": "REST APIs",
    "backend api": "REST APIs",
    "git": "Git / GitHub",
    "github": "Git / GitHub",
    "git github": "Git / GitHub",
    "git workflow": "Git / GitHub",
    "version control": "Git / GitHub",
    "programming basics": "Programming Fundamentals",
    "software lifecycle": "Software Development Lifecycle",
    "ai basics": "AI Fundamentals",
    "ml workflow": "Machine Learning Workflow",
    "networking basics": "Networking Fundamentals",
    "ui design": "UI Design Principles",
    "ui": "UI Design Principles",
    "ux": "UX Fundamentals",
    "database administration": "Database Fundamentals",
    "databases": "Databases",
    "database": "Database Basics",
    "communication": "Communication",
    "presentation": "Presentation Skills",
    "project management": "Project Management Basics",
    "team communication": "Team Communication",
    "teamwork": "Teamwork",
    "problem solving": "Problem Solving",
    "time management": "Time Management",
}

LOOKUP_ALIASES = {
    "software": "Software Development",
    "softwareengineering": "Software Development",
    "softwareengineer": "Software Development",
    "softwaredeveloper": "Software Development",
    "softwaredevelopment": "Software Development",
    "web": "Software Development",
    "webdevelopment": "Software Development",
    "webappdevelopment": "Software Development",
    "network": "Networks",
    "networks": "Networks",
    "networkengineer": "Networks",
    "informationsystem": "Information Systems",
    "informationsystems": "Information Systems",
    "businessanalyst": "Information Systems",
    "database": "Database Administration",
    "databases": "Database Administration",
    "databaseadministration": "Database Administration",
    "databaseadministrator": "Database Administration",
    "ai": "Artificial Intelligence",
    "aiengineer": "Artificial Intelligence",
    "artificialintelligence": "Artificial Intelligence",
    "uiux": "UI/UX Design",
    "uiuxdesign": "UI/UX Design",
    "uiuxdesigner": "UI/UX Design",
    "uidesigner": "UI/UX Design",
    "uxdesigner": "UI/UX Design",
    "gamedevelopment": "Game Development",
    "gamedeveloper": "Game Development",
}


def skill_key(skill: str) -> str:
    return "".join(ch for ch in str(skill).casefold() if ch.isalnum() or ch in {"#", "+"})


def canonical_skill_name(skill: Any) -> str:
    text = str(skill or "").strip()
    if not text:
        return ""
    normalized = " ".join(replace_separators(text).split()).casefold()
    return ALIASES.get(normalized, text)


def replace_separators(value: str) -> str:
    return str(value).replace("/", " ").replace("-", " ").replace("_", " ")


def unique_values(values: Iterable[str]) -> List[str]:
    output: List[str] = []
    seen = set()
    for value in values:
        text = canonical_skill_name(value)
        key = skill_key(text)
        if text and key not in seen:
            output.append(text)
            seen.add(key)
    return output


def all_role_skills() -> List[str]:
    return unique_values(
        skill
        for roles in ROLE_SKILLS.values()
        for skills in roles.values()
        for skill in skills
    )


def all_backend_skills() -> List[str]:
    return unique_values(
        [
            *all_role_skills(),
            *PROGRAMMING_LANGUAGES,
            *SOFT_SKILLS,
            *(skill for skills in DEPARTMENT_SKILLS.values() for skill in skills),
            *(skill for skills in CAREER_CATEGORY_SKILLS.values() for skill in skills),
        ]
    )


def technical_skill_options() -> List[str]:
    return ["None", *sorted(all_backend_skills(), key=str.casefold)]


def required_skills_for_role(career_path: str | None, preferred_job_role: str | None) -> List[str]:
    career_roles = ROLE_SKILLS.get(str(career_path or "").strip(), {})
    return list(career_roles.get(str(preferred_job_role or "").strip(), []))


def required_skills_for_path(
    department: str | None,
    career_path: str | None,
    preferred_job_role: str | None,
    soft_skills: Sequence[str] | None = None,
) -> List[str]:
    department_name = _lookup_key(DEPARTMENT_SKILLS, department)
    career_name = _lookup_key(CAREER_CATEGORY_SKILLS, career_path)
    role_career = _lookup_key(ROLE_SKILLS, career_path)
    role_name = _lookup_key(ROLE_SKILLS.get(role_career, {}), preferred_job_role)
    return unique_values(
        [
            *DEPARTMENT_SKILLS.get(department_name, []),
            *CAREER_CATEGORY_SKILLS.get(career_name, []),
            *ROLE_SKILLS.get(role_career, {}).get(role_name, []),
            *(soft_skills or []),
        ]
    )


def missing_skills_for_path(
    department: str | None,
    career_path: str | None,
    preferred_job_role: str | None,
    selected_skills: Iterable[str],
    soft_skills: Sequence[str] | None = None,
) -> Dict[str, List[str]]:
    required_skills = required_skills_for_path(department, career_path, preferred_job_role, soft_skills)
    selected = unique_values([*list(selected_skills or []), *(soft_skills or [])])
    missing = [skill for skill in required_skills if not _has_skill(selected, skill)]
    learned = [skill for skill in required_skills if _has_skill(selected, skill)]
    return {
        "selected_skills": selected,
        "learned_skills": learned,
        "required_skills": required_skills,
        "missing_skills": missing,
    }


def missing_skills_for_role(career_path: str | None, preferred_job_role: str | None, selected_skills: Iterable[str]) -> Dict[str, List[str]]:
    required_skills = required_skills_for_role(career_path, preferred_job_role)
    selected = unique_values(selected_skills)
    missing = [skill for skill in required_skills if not _has_skill(selected, skill)]
    return {
        "selected_skills": selected,
        "learned_skills": [skill for skill in required_skills if _has_skill(selected, skill)],
        "required_skills": required_skills,
        "missing_skills": missing,
    }


def _lookup_key(mapping: Dict[str, Any], value: Any) -> str:
    wanted = skill_key(str(value or ""))
    alias = LOOKUP_ALIASES.get(wanted)
    if alias in mapping:
        return alias
    for key in mapping:
        if skill_key(key) == wanted:
            return key
    return str(value or "").strip()


def _has_skill(selected: Sequence[str], required: str) -> bool:
    required_key = skill_key(required)
    for skill in selected:
        selected_key = skill_key(skill)
        if selected_key == required_key:
            return True
        if len(selected_key) >= 4 and (selected_key in required_key or required_key in selected_key):
            return True
    return False
