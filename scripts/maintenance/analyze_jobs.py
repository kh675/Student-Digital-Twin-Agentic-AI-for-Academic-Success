"""
Detailed Job Dataset Analysis
"""
import csv

with open('data/datasets/egypt_jobs_full_1500_cleaned.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    rows = list(reader)

print('FIRST ROW COLUMNS AND DATA:')
print('='*80)
if rows:
    for key, value in rows[0].items():
        print(f'{key:30} : {str(value)[:50]}')
    
    print('\n' + '='*80)
    print('SEARCHING FOR NON-EMPTY ROWS:')
    print('='*80)
    
    # Find non-empty rows
    found = 0
    for i, row in enumerate(rows):
        if row.get('job_title') or row.get('job_title') == '':
            if found < 3 and row.get('job_title') and row.get('company'):
                print(f'\nRow {i+1}:')
                print(f'  job_title: {row.get("job_title")[:50]}')
                print(f'  company: {row.get("company")[:50]}')
                print(f'  job_level: {row.get("job_level")[:50]}')
                print(f'  department: {row.get("department")[:50]}')
                print(f'  required_skills: {row.get("required_skills")[:80]}')
                found += 1

    print(f'\n\nTOTAL JOBS: {len(rows)}')
    
    # Count non-empty
    non_empty = sum(1 for row in rows if row.get('job_title') and row.get('company'))
    print(f'JOBS WITH TITLE AND COMPANY: {non_empty}')
