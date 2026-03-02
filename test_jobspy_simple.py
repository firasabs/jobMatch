#!/usr/bin/env python3
"""
Simple JobSpy test - avoids parameter issues.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

print("🔍 Simple JobSpy Test\n")
print("="*60)

# Test 1: Check JobSpy
print("\n1️⃣ Checking JobSpy...")
try:
    from jobspy import scrape_jobs
    print("   ✅ JobSpy installed")
except ImportError as e:
    print(f"   ❌ JobSpy not installed: {e}")
    sys.exit(1)

# Test 2: Simple scrape (minimal parameters)
print("\n2️⃣ Testing with minimal parameters...")
print("   Site: Indeed")
print("   Search: 'software engineer'")
print("   Location: 'Remote'\n")

try:
    # Use only the most basic parameters
    jobs_df = scrape_jobs(
        site_name='indeed',
        search_term='software engineer',
        location='Remote',
        results_wanted=5,
    )
    
    if jobs_df is None:
        print("   ❌ Returned None")
    elif jobs_df.empty:
        print("   ⚠️  Empty results")
        print("\n   This is normal for JobSpy - it often returns empty results.")
        print("   Recommendation: Use mock mode instead")
        print("   Run: python cli.py fetch --mock --max-results 30")
    else:
        print(f"   ✅ Success! Found {len(jobs_df)} jobs")
        
        # Show first job
        if len(jobs_df) > 0:
            print("\n   First job:")
            job = jobs_df.iloc[0]
            print(f"   Title: {job.get('title', 'N/A')}")
            print(f"   Company: {job.get('company', 'N/A')}")
            print(f"   Location: {job.get('location', 'N/A')}")

except Exception as e:
    print(f"   ❌ Error: {e}")
    print("\n   JobSpy has issues. This is common.")

# Test 3: Test our mock mode
print("\n3️⃣ Testing Mock Mode (alternative)...")
try:
    from collectors.mock_collector import MockCollector
    from collectors.base import CollectorConfig
    
    collector = MockCollector('indeed')
    config = CollectorConfig(
        search_terms=['software engineer'],
        locations=['Remote'],
        results_wanted=5
    )
    
    jobs = collector.fetch_jobs(config)
    print(f"   ✅ Mock mode works! Generated {len(jobs)} jobs")
    
    if jobs:
        print("\n   Sample mock job:")
        job = jobs[0]
        print(f"   Title: {job.title}")
        print(f"   Company: {job.company}")
        print(f"   Location: {job.location}")

except Exception as e:
    print(f"   ❌ Mock mode error: {e}")

# Summary
print("\n" + "="*60)
print("RECOMMENDATION")
print("="*60)
print("\n✅ Use Mock Mode for reliable results:")
print("\n   python cli.py fetch --mock --max-results 30")
print("\nMock mode:")
print("  • Works everywhere")
print("  • No API dependencies")
print("  • Realistic sample data")
print("  • Perfect for development")
print("\n" + "="*60)
