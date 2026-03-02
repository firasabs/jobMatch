#!/usr/bin/env python3
"""
Debug script to test JobSpy collector directly and see what data it returns.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

print("🔍 JobSpy Debug Test\n")
print("="*60)

# Test 1: Check if JobSpy is installed
print("\n1️⃣ Checking JobSpy installation...")
try:
    from jobspy import scrape_jobs
    print("   ✅ JobSpy installed")
except ImportError as e:
    print(f"   ❌ JobSpy not installed: {e}")
    print("   Install with: pip install python-jobspy")
    sys.exit(1)

# Test 2: Try a simple scrape
print("\n2️⃣ Testing simple scrape (5 jobs)...")
print("   Search: 'python developer'")
print("   Location: 'Israel'")
print("   Source: Indeed")

try:
    jobs_df = scrape_jobs(
        site_name='indeed',
        search_term='python developer',
        location='Israel',
        results_wanted=5,
        hours_old=168,
    )
    
    if jobs_df is None:
        print("   ⚠️  JobSpy returned None")
        sys.exit(1)
    
    if jobs_df.empty:
        print("   ⚠️  JobSpy returned empty DataFrame")
        print("   Try different search terms or check your internet connection")
        sys.exit(1)
    
    print(f"   ✅ Found {len(jobs_df)} jobs")
    
    # Test 3: Check columns
    print("\n3️⃣ Checking DataFrame columns...")
    print(f"   Columns: {list(jobs_df.columns)}")
    
    # Test 4: Check first job
    print("\n4️⃣ Inspecting first job...")
    first_job = jobs_df.iloc[0]
    
    fields_to_check = ['title', 'company', 'location', 'job_url', 'url', 'description']
    
    for field in fields_to_check:
        value = first_job.get(field)
        value_type = type(value).__name__
        is_none = value is None
        is_empty = value == '' if isinstance(value, str) else False
        
        status = "❌" if (is_none or is_empty) else "✅"
        
        if is_none:
            print(f"   {status} {field:15s}: None")
        elif is_empty:
            print(f"   {status} {field:15s}: '' (empty string)")
        else:
            preview = str(value)[:50] + "..." if len(str(value)) > 50 else str(value)
            print(f"   {status} {field:15s}: {preview}")
    
    # Test 5: Check for None values in key fields
    print("\n5️⃣ Checking for None/empty values across all jobs...")
    
    for field in ['title', 'company', 'job_url', 'url']:
        none_count = jobs_df[field].isna().sum() if field in jobs_df.columns else 'N/A'
        empty_count = (jobs_df[field] == '').sum() if field in jobs_df.columns and none_count != 'N/A' else 'N/A'
        
        if none_count == 'N/A':
            print(f"   ⚠️  {field:15s}: column not found")
        elif none_count > 0 or empty_count > 0:
            print(f"   ⚠️  {field:15s}: {none_count} None, {empty_count} empty")
        else:
            print(f"   ✅ {field:15s}: all valid")
    
    # Test 6: Show sample data
    print("\n6️⃣ Sample job data:")
    print("-" * 60)
    
    sample = jobs_df.iloc[0]
    print(f"Title:    {sample.get('title', 'N/A')}")
    print(f"Company:  {sample.get('company', 'N/A')}")
    print(f"Location: {sample.get('location', 'N/A')}")
    print(f"URL:      {sample.get('job_url') or sample.get('url', 'N/A')}")
    print(f"Date:     {sample.get('date_posted', 'N/A')}")
    
    desc = sample.get('description', 'N/A')
    if desc and desc != 'N/A':
        preview = desc[:200] + "..." if len(desc) > 200 else desc
        print(f"Description: {preview}")
    
    print("-" * 60)
    
    # Test 7: Test our parser
    print("\n7️⃣ Testing our JobPosting parser...")
    
    from collectors.jobspy_collector import JobSpyCollector
    
    collector = JobSpyCollector('indeed')
    
    successful_parses = 0
    failed_parses = 0
    
    for idx, row in jobs_df.iterrows():
        job = collector._parse_jobspy_row(row)
        if job:
            successful_parses += 1
        else:
            failed_parses += 1
    
    print(f"   ✅ Successfully parsed: {successful_parses}/{len(jobs_df)}")
    if failed_parses > 0:
        print(f"   ⚠️  Failed to parse: {failed_parses}/{len(jobs_df)}")
    
    # Success summary
    print("\n" + "="*60)
    print("✅ Debug test completed!")
    
    if failed_parses > 0:
        print("\n⚠️  Some jobs failed to parse. This might be okay if they have missing data.")
    
    print("\nJobSpy is working! You can now run:")
    print("  python cli.py fetch --max-results 50")
    print("="*60)

except Exception as e:
    print(f"\n❌ Error during test: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
