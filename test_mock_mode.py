#!/usr/bin/env python3
"""
Test mock collector to verify it works.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

print("🎭 Testing Mock Collector\n")
print("="*60)

# Test 1: Import mock collector
print("\n1️⃣ Importing mock collector...")
try:
    from collectors.mock_collector import MockCollector, enable_mock_mode
    print("   ✅ Mock collector imported")
except ImportError as e:
    print(f"   ❌ Import failed: {e}")
    sys.exit(1)

# Test 2: Create mock collector
print("\n2️⃣ Creating mock collector instance...")
try:
    collector = MockCollector('indeed')
    print(f"   ✅ Collector created: {collector.source_name}")
    print(f"   ✅ Available: {collector.is_available()}")
except Exception as e:
    print(f"   ❌ Failed: {e}")
    sys.exit(1)

# Test 3: Generate mock jobs
print("\n3️⃣ Generating mock jobs...")
try:
    from collectors.base import CollectorConfig
    
    config = CollectorConfig(
        search_terms=["backend developer", "python developer"],
        locations=["Tel Aviv", "Remote"],
        results_wanted=20
    )
    
    jobs = collector.fetch_jobs(config)
    
    print(f"   ✅ Generated {len(jobs)} mock jobs")
    
    # Show samples
    if jobs:
        print("\n   Sample jobs:")
        for i, job in enumerate(jobs[:3], 1):
            print(f"\n   Job {i}:")
            print(f"     Title: {job.title}")
            print(f"     Company: {job.company}")
            print(f"     Location: {job.location}")
            print(f"     Remote: {job.is_remote}")
            print(f"     URL: {job.url}")
            desc_preview = job.description[:100] + "..." if len(job.description) > 100 else job.description
            print(f"     Description: {desc_preview}")

except Exception as e:
    print(f"   ❌ Failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Test enable_mock_mode
print("\n4️⃣ Testing enable_mock_mode()...")
try:
    enable_mock_mode()
    print("   ✅ Mock mode enabled")
    
    # Check registry
    from collectors.base import get_collector_registry
    registry = get_collector_registry()
    
    sources = registry.list_sources()
    print(f"   ✅ Registered sources: {sources}")
    
    # Test fetching
    from collectors.jobspy_collector import MultiSourceCollector
    
    multi = MultiSourceCollector(['indeed', 'linkedin'])
    available = multi.get_available_sources()
    
    print(f"   ✅ Available sources: {available}")

except Exception as e:
    print(f"   ❌ Failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Success!
print("\n" + "="*60)
print("✅ All tests passed! Mock mode is working.")
print("\nYou can now use:")
print("  python cli.py fetch --mock --max-results 30")
print("\nThis will generate sample jobs without calling real APIs.")
print("="*60)
