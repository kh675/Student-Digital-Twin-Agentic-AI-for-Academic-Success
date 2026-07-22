"""
Data Structure and Content Verification
"""
import csv
from pathlib import Path

def check_job_dataset():
    job_file = Path('data/datasets/egypt_jobs_full_1500_cleaned.csv')
    with open(job_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    print("="*80)
    print("JOB DATASET VERIFICATION")
    print("="*80)
    print(f"\nTotal Jobs in Dataset: {len(rows)}")
    
    if rows:
        print(f"\nColumn Headers: {list(rows[0].keys())}")
        
        print(f"\nFirst 5 Jobs:")
        for i, row in enumerate(rows[:5]):
            print(f"  {i+1}. Title: {row.get('JobTitle', 'N/A'):50} | Company: {row.get('Company', 'N/A')}")
        
        # Get unique companies and titles
        titles = set(row.get('JobTitle', '') for row in rows if row.get('JobTitle'))
        companies = set(row.get('Company', '') for row in rows if row.get('Company'))
        
        print(f"\nTotal Unique Job Titles: {len(titles)}")
        print(f"Total Unique Companies: {len(companies)}")
        
        print(f"\nSample Job Titles:")
        for title in list(titles)[:10]:
            print(f"  - {title}")
        
        print(f"\nSample Companies:")
        for company in list(companies)[:10]:
            print(f"  - {company}")
        
        # Check for Data Science related jobs
        ds_jobs = [row for row in rows if 'data' in str(row.get('JobTitle', '')).lower() or 'analyst' in str(row.get('JobTitle', '')).lower()]
        print(f"\nData Science/Analyst Related Jobs: {len(ds_jobs)}")
        if ds_jobs:
            for job in ds_jobs[:3]:
                print(f"  - {job.get('JobTitle')} at {job.get('Company')}")


def check_course_dataset():
    course_file = Path('data/datasets/digital_twin_courses_1500_cleaned.csv')
    with open(course_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    print("\n" + "="*80)
    print("COURSE DATASET VERIFICATION")
    print("="*80)
    print(f"\nTotal Courses in Dataset: {len(rows)}")
    
    if rows:
        print(f"\nColumn Headers: {list(rows[0].keys())}")
        
        print(f"\nFirst 5 Courses:")
        for i, row in enumerate(rows[:5]):
            print(f"  {i+1}. {row.get('CourseTitle', 'N/A'):50} | Provider: {row.get('CourseProvider', 'N/A')}")
        
        # Get providers
        providers = set(row.get('CourseProvider', '') for row in rows if row.get('CourseProvider'))
        print(f"\nUnique Course Providers: {sorted(providers)}")
        
        # Check ML/AI courses
        ml_courses = [row for row in rows if 'machine' in str(row.get('CourseTitle', '')).lower() or 'ai' in str(row.get('CourseTitle', '')).lower() or 'ml' in str(row.get('SkillsGained', '')).lower()]
        print(f"\nMachine Learning/AI Related Courses: {len(ml_courses)}")
        if ml_courses:
            for course in ml_courses[:3]:
                print(f"  - {course.get('CourseTitle')} | Provider: {course.get('CourseProvider')}")


if __name__ == "__main__":
    check_job_dataset()
    check_course_dataset()
