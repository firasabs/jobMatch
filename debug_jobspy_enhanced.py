#!/usr/bin/env python3
"""
Enhanced debug script to test JobSpy with multiple scenarios.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

print("🔍 JobSpy Enhanced Debug Test\n")
print("="*60)

# Test 1: Check if JobSpy is installed
print("\n1️⃣ Checking JobSpy installation...")
try:
    from jobspy import scrape_jobs
    import jobspy
    print(f"   ✅ JobSpy installed (version: {jobspy.__version__ if hasattr(jobspy, '__version__') else 'unknown'})")
except ImportError as e:
    print(f"   ❌ JobSpy not installed: {e}")
    print("   Install with: pip install python-jobspy")
    sys.exit(1)

# Test 2: Check internet connectivity
print("\n2️⃣ Checking internet connection...")
try:
    import requests
    response = requests.get("https://www.google.com", timeout=5)
    print("   ✅ Internet connection OK")
except Exception as e:
    print(f"   ⚠️  Internet connection issue: {e}")
    print("   JobSpy requires internet to scrape job sites")

# Test scenarios
test_scenarios = [
    {
        "name": "Indeed - Israel (no country param)",
        "site": "indeed",
        "search": "software engineer",
        "location": "Israel",
        "results": 5,
        "use_country": False
    },
    {
        "name": "Indeed - Tel Aviv",
        "site": "indeed", 
        "search": "developer",
        "location": "Tel Aviv, Israel",
        "results": 5,
        "use_country": False
    },
    {
        "name": "Indeed - Remote",
        "site": "indeed",
        "search": "backend developer",
        "location": "Remote",
        "results": 5,
        "use_country": False
    },
    {
        "name": "LinkedIn - Israel",
        "site": "linkedin",
        "search": "python developer",
        "location": "Israel",
        "results": 5,
        "use_country": False
    },
]

print("\n3️⃣ Testing different scenarios...")
print("   (This may take 30-60 seconds)\n")

successful_tests = []
failed_tests = []

for i, scenario in enumerate(test_scenarios, 1):
    print(f"   Test {i}/{len(test_scenarios)}: {scenario['name']}")
    print(f"     Site: {scenario['site']}, Search: '{scenario['search']}', Location: '{scenario['location']}'")
    
    try:
        # Build parameters carefully to avoid NoneType errors
        scrape_params = {
            'site_name': scenario['site'],
            'search_term': scenario['search'],
            'location': scenario['location'],
            'results_wanted': scenario['results'],
            'hours_old': 168,
        }
        
        # Only add country_indeed if explicitly requested and value is not None
        if scenario.get('use_country') and scenario['site'] == 'indeed':
            scrape_params['country_indeed'] = 'Israel'
        
        jobs_df = scrape_jobs(**scrape_params)
        
        if jobs_df is None:
            print(f"     ❌ Returned None")
            failed_tests.append(scenario['name'])
        elif jobs_df.empty:
            print(f"     ⚠️  Empty results (0 jobs)")
            failed_tests.append(scenario['name'])
        else:
            print(f"     ✅ Found {len(jobs_df)} jobs!")
            successful_tests.append((scenario['name'], len(jobs_df), jobs_df))
    
    except Exception as e:
        print(f"     ❌ Error: {e}")
        failed_tests.append(scenario['name'])
    
    print()

# Summary
print("="*60)
print("SUMMARY")
print("="*60)
print(f"✅ Successful tests: {len(successful_tests)}/{len(test_scenarios)}")
print(f"❌ Failed tests: {len(failed_tests)}/{len(test_scenarios)}")

if successful_tests:
    print("\n✅ Working scenarios:")
    for name, count, df in successful_tests:
        print(f"   • {name}: {count} jobs")
    
    # Analyze first successful result
    print("\n4️⃣ Analyzing first successful result...")
    _, _, first_df = successful_tests[0]
    
    print(f"   Columns: {list(first_df.columns)}")
    
    # Check first job
    first_job = first_df.iloc[0]
    print("\n   First job sample:")
    fields = ['title', 'company', 'location', 'job_url', 'url', 'description']
    for field in fields:
        if field in first_job.index:
            value = first_job[field]
            if value is None or value == '':
                print(f"     {field:15s}: [EMPTY]")
            else:
                preview = str(value)[:50] + "..." if len(str(value)) > 50 else str(value)
                print(f"     {field:15s}: {preview}")
    
    # Test our parser
    print("\n5️⃣ Testing our parser...")
    from collectors.jobspy_collector import JobSpyCollector
    
    collector = JobSpyCollector('indeed')
    parsed = 0
    skipped = 0
    
    for idx, row in first_df.iterrows():
        job = collector._parse_jobspy_row(row)
        if job:
            parsed += 1
        else:
            skipped += 1
    
    print(f"   ✅ Parsed: {parsed}/{len(first_df)}")
    if skipped > 0:
        print(f"   ⚠️  Skipped: {skipped}/{len(first_df)} (missing data)")

else:
    print("\n❌ No tests succeeded!")
    print("\nPossible issues:")
    print("   1. Job sites may be blocking requests")
    print("   2. Search terms too specific / no matching jobs")
    print("   3. Location not recognized by job sites")
    print("   4. JobSpy API may have changed")
    print("   5. Rate limiting from too many requests")
    
    print("\n💡 Suggestions:")
    print("   • Check if you can access job sites in your browser:")
    print("     https://il.indeed.com")
    print("     https://www.linkedin.com/jobs")
    print("   • Try using a VPN if job sites are geo-restricted")
    print("   • Wait a few minutes and try again (rate limiting)")
    print("   • Update JobSpy: pip install --upgrade python-jobspy")

if failed_tests:
    print("\n⚠️  Failed scenarios:")
    for name in failed_tests:
        print(f"   • {name}")

# Recommendations
print("\n" + "="*60)
print("RECOMMENDATIONS")
print("="*60)

if successful_tests:
    best_scenario = max(successful_tests, key=lambda x: x[1])
    print(f"\n✅ Best working scenario: {best_scenario[0]} ({best_scenario[1]} jobs)")
    print("\nUpdate your config/profile.yaml to use similar settings:")
    
    # Find the original scenario
    for scenario in test_scenarios:
        if scenario['name'] == best_scenario[0]:
            print(f"""
fetch:
  sources: ["{scenario['site']}"]
  search_terms:
    - "{scenario['search']}"
  locations:
    - "{scenario['location']}"
  results_wanted: 50
            """)
            break
    
    print("\nThen run:")
    print("  python cli.py fetch --max-results 20")

else:
    print("\n❌ JobSpy is not returning results.")
    print("\nNext steps:")
    print("  1. Update JobSpy:")
    print("     pip install --upgrade python-jobspy")
    print("  2. Check job sites in browser:")
    print("     https://il.indeed.com")
    print("  3. Try with VPN if needed")
    print("  4. Wait 5-10 minutes (rate limiting)")
    print("  5. Report issue to JobSpy: https://github.com/Bunsly/JobSpy")

print("="*60)
