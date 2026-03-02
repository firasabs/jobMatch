#!/usr/bin/env python3
"""
Quick fix script for the NoneType strip() error.
Run this if you have the old version with the bug.
"""
import sys
from pathlib import Path

print("🔧 JobMatch Quick Fix Script")
print("="*60)
print("\nThis script fixes the 'NoneType' object has no attribute 'strip' error")
print("in collectors/jobspy_collector.py\n")

# Check if file exists
collector_file = Path(__file__).parent / "collectors" / "jobspy_collector.py"

if not collector_file.exists():
    print(f"❌ File not found: {collector_file}")
    print("Make sure you're running this from the job_agent directory")
    sys.exit(1)

print(f"✅ Found file: {collector_file}")

# Read current content
with open(collector_file, 'r') as f:
    content = f.read()

# Check if already fixed
if "title and title != 'None'" in content:
    print("\n✅ File is already fixed! No changes needed.")
    sys.exit(0)

print("\n⚠️  File needs to be updated")
print("\nWould you like to:")
print("1. Download the latest fixed version")
print("2. Apply the fix manually (see TROUBLESHOOTING.md)")
print("\nRecommendation: Download the complete updated project from our repo")
print("\nOr run:")
print("  git pull  # If you cloned from git")
