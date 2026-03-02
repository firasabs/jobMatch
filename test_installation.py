#!/usr/bin/env python3
"""
Quick test script to verify the installation.
"""
import sys
from pathlib import Path

# Add project root
sys.path.insert(0, str(Path(__file__).parent))

print("🔍 Testing JobMatch Resume Tailor Installation\n")
print("="*60)

# Test 1: Import core modules
print("\n1️⃣ Testing core imports...")
try:
    from utils.db import get_db_manager
    from utils.logging_config import get_logger
    from utils.text import clean_text, TFIDFMatcher
    print("   ✅ Utils imported successfully")
except ImportError as e:
    print(f"   ❌ Failed to import utils: {e}")
    sys.exit(1)

# Test 2: Import collectors
print("\n2️⃣ Testing collector imports...")
try:
    from collectors.base import BaseCollector, JobPosting, CollectorConfig
    from collectors.jobspy_collector import JobSpyCollector, MultiSourceCollector
    print("   ✅ Collectors imported successfully")
except ImportError as e:
    print(f"   ❌ Failed to import collectors: {e}")
    sys.exit(1)

# Test 3: Check dependencies
print("\n3️⃣ Checking dependencies...")
dependencies = {
    'sqlalchemy': 'Database ORM',
    'yaml': 'Configuration',
    'nltk': 'Text processing',
    'sklearn': 'ML/scoring',
    'streamlit': 'Dashboard',
    'jobspy': 'Job scraping (optional)',
}

missing = []
for module, description in dependencies.items():
    try:
        __import__(module)
        print(f"   ✅ {module:15s} - {description}")
    except ImportError:
        print(f"   ⚠️  {module:15s} - {description} (not installed)")
        if module != 'jobspy':  # JobSpy is optional
            missing.append(module)

if missing:
    print(f"\n   ❌ Missing required dependencies: {', '.join(missing)}")
    print("   Run: pip install -r requirements.txt")
    sys.exit(1)

# Test 4: Database initialization
print("\n4️⃣ Testing database...")
try:
    db = get_db_manager()
    db.create_tables()
    print(f"   ✅ Database initialized at: {db.db_path}")
    
    # Test session
    with db.get_session() as session:
        from utils.db import Run
        count = session.query(Run).count()
        print(f"   ✅ Database connection works (runs: {count})")
except Exception as e:
    print(f"   ❌ Database error: {e}")
    sys.exit(1)

# Test 5: Text processing
print("\n5️⃣ Testing text processing...")
try:
    text = "Hello World! This is a TEST."
    cleaned = clean_text(text)
    assert len(cleaned) > 0
    print(f"   ✅ Text cleaning works: '{text}' → '{cleaned}'")
    
    matcher = TFIDFMatcher(max_features=100)
    profile = "Python developer with SQL experience"
    matcher.fit_profile(profile)
    
    job_desc = "Looking for a Python developer with database skills"
    similarity = matcher.compute_similarity(job_desc)
    print(f"   ✅ TF-IDF similarity works: {similarity:.3f}")
except Exception as e:
    print(f"   ❌ Text processing error: {e}")
    sys.exit(1)

# Test 6: Logger
print("\n6️⃣ Testing logger...")
try:
    logger = get_logger()
    logger.info("Test log message")
    print(f"   ✅ Logger works")
except Exception as e:
    print(f"   ❌ Logger error: {e}")
    sys.exit(1)

# Test 7: Configuration
print("\n7️⃣ Testing configuration...")
try:
    import yaml
    config_path = Path('config/profile.yaml')
    if config_path.exists():
        with open(config_path) as f:
            config = yaml.safe_load(f)
        print(f"   ✅ Config loaded: {len(config.get('target_roles', []))} target roles")
    else:
        print(f"   ⚠️  Config file not found: {config_path}")
except Exception as e:
    print(f"   ❌ Config error: {e}")

# Test 8: JobSpy availability
print("\n8️⃣ Testing JobSpy collector...")
try:
    collector = JobSpyCollector()
    if collector.is_available():
        print("   ✅ JobSpy is available and ready")
    else:
        print("   ⚠️  JobSpy not available (install with: pip install python-jobspy)")
except Exception as e:
    print(f"   ⚠️  JobSpy test error: {e}")

# Summary
print("\n" + "="*60)
print("✅ Installation test completed successfully!")
print("\nNext steps:")
print("  1. Edit config/profile.yaml with your preferences")
print("  2. Copy .env.example to .env and configure")
print("  3. Run: python cli.py init-db")
print("  4. Run: python cli.py fetch")
print("  5. Launch dashboard: streamlit run app.py")
print("="*60)
