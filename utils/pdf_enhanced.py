"""
Enhanced PDF Export with Advanced Features
Includes:
- Enhanced radar charts with skill mastery
- Skill bars (current vs missing)
- Detailed roadmap sections
- Job recommendations
- Course recommendations
- AI-generated narrative
"""
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import pandas as pd


def generate_enhanced_radar_chart(
    student_id: str,
    skill_mastery: dict,
    output_path: Path,
    title: str = "Skill Mastery Radar"
) -> bool:
    """Generate enhanced radar chart with mastery percentages"""
    try:
        if not skill_mastery or len(skill_mastery) < 3:
            return False
        
        # Get top skills
        skills = list(skill_mastery.keys())[:10]
        values = [skill_mastery[s] for s in skills]
        
        # Close the plot
        values += values[:1]
        angles = np.linspace(0, 2 * np.pi, len(skills), endpoint=False).tolist()
        angles += angles[:1]
        
        fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(projection='polar'))
        
        # Plot with gradient fill
        ax.plot(angles, values, 'o-', linewidth=3, color='#1f77b4', label='Mastery %')
        ax.fill(angles, values, alpha=0.25, color='#1f77b4')
        
        # Add threshold lines
        ax.plot(angles, [50] * len(angles), '--', linewidth=1, color='orange', alpha=0.5, label='50% Threshold')
        ax.plot(angles, [75] * len(angles), '--', linewidth=1, color='green', alpha=0.5, label='75% Threshold')
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(skills, size=10, wrap=True)
        ax.set_ylim(0, 100)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_yticklabels(['0%', '25%', '50%', '75%', '100%'], size=8)
        ax.set_title(title, fontsize=14, fontweight='bold', pad=30)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=200, bbox_inches='tight')
        plt.close()
        return True
    except Exception as e:
        print(f"   Error generating enhanced radar: {e}")
        return False


def generate_skill_bars_chart(
    student_id: str,
    current_skills: list,
    missing_skills: list,
    output_path: Path
) -> bool:
    """Generate skill bars showing current vs missing"""
    try:
        # Combine and count
        all_skills = list(set(current_skills + missing_skills))[:15]
        
        current_counts = [1 if skill in current_skills else 0 for skill in all_skills]
        missing_counts = [1 if skill in missing_skills else 0 for skill in all_skills]
        
        x = np.arange(len(all_skills))
        width = 0.35
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        bars1 = ax.bar(x - width/2, current_counts, width, label='Learned Skills', color='#2a6df4', alpha=0.8)
        bars2 = ax.bar(x + width/2, missing_counts, width, label='Missing Skills', color='#e74c3c', alpha=0.8)
        
        ax.set_xlabel('Skills', fontsize=12, fontweight='bold')
        ax.set_ylabel('Status', fontsize=12, fontweight='bold')
        ax.set_title('Current vs Missing Skills Analysis', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(all_skills, rotation=45, ha='right', fontsize=9)
        ax.legend()
        ax.set_ylim(0, 1.2)
        ax.set_yticks([0, 1])
        ax.set_yticklabels(['No', 'Yes'])
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=200, bbox_inches='tight')
        plt.close()
        return True
    except Exception as e:
        print(f"   Error generating skill bars: {e}")
        return False


def generate_roadmap_gantt_chart(
    student_id: str,
    roadmap_stages: list,
    output_path: Path
) -> bool:
    """Generate enhanced Gantt chart for roadmap"""
    try:
        if not roadmap_stages:
            return False
        
        fig, ax = plt.subplots(figsize=(12, 4))
        
        colors_map = {'Beginner': '#3498db', 'Intermediate': '#f39c12', 'Advanced': '#e74c3c'}
        
        y_pos = np.arange(len(roadmap_stages))
        durations = []
        labels = []
        
        for i, stage in enumerate(roadmap_stages):
            duration_str = stage.get('duration', '4-6 weeks')
            # Extract weeks (assume average of range)
            try:
                if '-' in duration_str:
                    weeks = [int(x) for x in duration_str.split('-')[0].split() if x.isdigit()]
                    duration = sum(weeks) / len(weeks) if weeks else 5
                else:
                    duration = 5
            except:
                duration = 5
            
            durations.append(duration)
            labels.append(f"{stage.get('stage', 'Stage')}\n({duration_str})")
        
        # Create horizontal bars
        start_weeks = [0]
        for i in range(len(durations) - 1):
            start_weeks.append(start_weeks[-1] + durations[i])
        
        for i, (start, duration, stage) in enumerate(zip(start_weeks, durations, roadmap_stages)):
            stage_name = stage.get('stage', 'Unknown')
            color = colors_map.get(stage_name, '#95a5a6')
            ax.barh(i, duration, left=start, height=0.6, color=color, alpha=0.8, edgecolor='black', linewidth=1)
            # Add stage name in center
            ax.text(start + duration/2, i, stage_name, ha='center', va='center', 
                   fontweight='bold', fontsize=10, color='white')
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, fontsize=10)
        ax.set_xlabel('Timeline (Weeks)', fontsize=12, fontweight='bold')
        ax.set_title('6-Month Learning Roadmap Timeline', fontsize=14, fontweight='bold', pad=20)
        ax.set_xlim(0, sum(durations) + 2)
        ax.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=200, bbox_inches='tight')
        plt.close()
        return True
    except Exception as e:
        print(f"   Error generating Gantt chart: {e}")
        return False


def add_job_recommendations_section(
    story: list,
    jobs: list,
    styles: dict,
    heading_style: ParagraphStyle
):
    """Add job recommendations section to PDF"""
    story.append(Paragraph("Job Recommendations", heading_style))
    story.append(Spacer(1, 0.1*inch))
    
    if not jobs:
        story.append(Paragraph("No job recommendations available at this time.", styles['Normal']))
        return
    
    # Create table for top 5 jobs
    job_data = [['Job Title', 'Company', 'Match %', 'Location']]
    
    for job in jobs[:5]:
        job_data.append([
            job.get('job_title', 'N/A')[:30],
            job.get('company', 'N/A')[:20],
            f"{job.get('cv_fit_score', 0):.0f}%",
            job.get('location', 'N/A')[:15]
        ])
    
    job_table = Table(job_data, colWidths=[2.5*inch, 1.5*inch, 1*inch, 1.5*inch])
    job_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1f77b4")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
    ]))
    story.append(job_table)
    story.append(Spacer(1, 0.2*inch))


def add_course_recommendations_section(
    story: list,
    courses: list,
    styles: dict,
    heading_style: ParagraphStyle
):
    """Add course recommendations section to PDF"""
    story.append(Paragraph("Course Recommendations", heading_style))
    story.append(Spacer(1, 0.1*inch))
    
    if not courses:
        story.append(Paragraph("No course recommendations available at this time.", styles['Normal']))
        return
    
    # Group by provider
    by_provider = {}
    for course in courses:
        provider = course.get('provider', 'Other')
        if provider not in by_provider:
            by_provider[provider] = []
        by_provider[provider].append(course)
    
    # Add courses by provider
    for provider, provider_courses in list(by_provider.items())[:3]:  # Top 3 providers
        story.append(Paragraph(f"<b>{provider}</b>", styles['Heading3']))
        
        for course in provider_courses[:3]:  # Top 3 per provider
            course_name = course.get('title', course.get('course_name', 'N/A'))
            match_pct = course.get('match_percentage', 0)
            duration = course.get('duration', 'N/A')
            
            story.append(Paragraph(
                f"• <b>{course_name}</b> - Match: {match_pct:.0f}% | Duration: {duration}",
                styles['Normal']
            ))
        
        story.append(Spacer(1, 0.1*inch))


def generate_ai_narrative(
    student_name: str,
    career_path: str,
    mastery_pct: float,
    industry_alignment: float
) -> str:
    """Generate AI-style narrative explanation"""
    narrative = f"""
    <b>Career Path Analysis for {student_name}</b><br/><br/>
    
    Based on comprehensive analysis of your skills, academic profile, and career interests, 
    your profile shows <b>{industry_alignment:.0f}% alignment</b> with <b>{career_path}</b> career path.
    
    Your current skill mastery stands at <b>{mastery_pct:.0f}%</b>, indicating a {'strong' if mastery_pct > 60 else 'developing'} 
    foundation in the core competencies required for this field.
    
    {'With your strong foundation, you are well-positioned to pursue advanced certifications and specialized roles.' if mastery_pct > 60 
     else 'Focus on building core skills through the recommended courses and projects to accelerate your career growth.'}
    
    The personalized roadmap provided in this report outlines a clear path from your current level to job readiness, 
    with specific milestones, projects, and learning resources tailored to your profile.
    """
    return narrative

