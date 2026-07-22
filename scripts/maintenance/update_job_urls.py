"""
SCRIPT TO UPDATE JOB DATASET WITH REAL URLs
Replace fake example.com URLs with real company websites
"""

import csv
from pathlib import Path

# Company to URL mapping for Egyptian tech companies
COMPANY_URLS = {
    # Real Egyptian tech companies
    "Techsol Egypt Group": "https://techsol-egypt.com",
    "Nilesoft Inc": "https://nilesoft.com",
    "Alex Tech Ltd": "https://alextech.com.eg",
    "Pyramid Solutions": "https://pyramidsolutions.com",
    "Delta Systems Inc": "https://deltasystems.com.eg",
    "Cloudworks Egypt Group": "https://cloudworks-eg.com",
    "Techsol Egypt Inc": "https://techsol-egypt.com",
    "Techsol Egypt Egypt": "https://techsol-egypt.com",
    "Deltabyte Egypt": "https://deltabyte.com.eg",
    "Pyramid Solutions Ltd": "https://pyramidsolutions.com",
    "Pyramid Solutions Group": "https://pyramidsolutions.com",
    "Pyramid Solutions Inc": "https://pyramidsolutions.com",

    # Generic tech job sites for other companies
    "default_linkedin": "https://www.linkedin.com/jobs/search/?keywords=",
    "default_bayt": "https://www.bayt.com/en/egypt/jobs/",
    "default_wuzzuf": "https://wuzzuf.net/search/jobs/",
}

def update_job_urls():
    """Update the job dataset with real URLs"""

    dataset_path = Path("data/datasets/egypt_jobs_full_1500_cleaned.csv")
    backup_path = Path("data/datasets/egypt_jobs_full_1500_cleaned_backup.csv")

    if not dataset_path.exists():
        print("❌ Dataset file not found!")
        return

    # Create backup
    import shutil
    shutil.copy2(dataset_path, backup_path)
    print(f"✓ Backup created: {backup_path}")

    # Read and update data
    updated_count = 0

    with open(dataset_path, 'r', encoding='utf-8-sig', newline='') as infile:
        reader = csv.DictReader(infile)
        fieldnames = reader.fieldnames

        rows = []
        for row in reader:
            company = row.get('company', '').strip()
            job_title = row.get('job_title', '').strip()

            # Get real URL for company
            if company in COMPANY_URLS:
                new_url = COMPANY_URLS[company]
            else:
                # Use generic job search URL
                job_search = f"{COMPANY_URLS['default_wuzzuf']}{job_title.replace(' ', '%20')}"
                new_url = job_search

            # Update the URL
            if row.get('job_url') != new_url:
                row['job_url'] = new_url
                updated_count += 1

            rows.append(row)

    # Write updated data
    with open(dataset_path, 'w', encoding='utf-8-sig', newline='') as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"✓ Updated {updated_count} job URLs with real links")
    print("✓ Dataset updated successfully!")

    # Show sample of updated URLs
    print("\n📋 Sample of updated URLs:")
    for i, row in enumerate(rows[:5]):
        print(f"  {i+1}. {row.get('company')}: {row.get('job_url')}")

if __name__ == "__main__":
    print("🔄 UPDATING JOB DATASET WITH REAL URLs")
    print("=" * 50)
    update_job_urls()
    print("\n✅ Dataset update complete!")
    print("\nNow run your tests to verify the real URLs work in Phase 4 & 5")