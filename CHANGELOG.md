# Changelog

## Version 1.1 - NoneType Fix (Current)

### 🐛 Bug Fixes

**Fixed: 'NoneType' object has no attribute 'strip' error**

**What was wrong:**
- JobSpy sometimes returns `None` values for job fields (title, company, location, etc.)
- Our parser tried to call `.strip()` on `None` values, causing a crash
- This happened when job sites returned incomplete data

**What we fixed:**
- Added proper None checks in `collectors/jobspy_collector.py`
- Convert values to strings safely: `str(value) if value else ''`
- Check for both `None` and the string `'None'`
- Added debug logging to show which jobs are skipped

**Files changed:**
- `collectors/jobspy_collector.py` - Fixed `_parse_jobspy_row()` and `fetch_jobs()`
- `cli.py` - Better error handling and logging
- Added `debug_jobspy.py` - Debug script to test JobSpy
- Added `TROUBLESHOOTING.md` - Comprehensive troubleshooting guide

### ✨ Improvements

- Better error messages in fetch command
- More detailed logging (shows parsed vs. skipped jobs)
- Empty results now handled gracefully
- Added debug tools for troubleshooting

### 📚 Documentation

- Added `TROUBLESHOOTING.md` with common issues
- Added `debug_jobspy.py` to test JobSpy directly
- Updated README with troubleshooting section
- Better logging messages throughout

---

## Version 1.0 - Initial Release

### ✅ Features

- Database setup with SQLAlchemy
- Job fetching from Indeed, LinkedIn, Glassdoor
- Deduplication by URL
- Run tracking
- Basic Streamlit dashboard
- CLI commands: init-db, fetch, stats
- Text processing utilities (TF-IDF ready)
- Configuration system (profile.yaml + .env)

### 📦 Components

- Database layer (`utils/db.py`)
- Job collectors (`collectors/`)
- Text processing (`utils/text.py`)
- Logging system (`utils/logging_config.py`)
- CLI interface (`cli.py`)
- Dashboard (`app.py`)

---

## Upgrading from 1.0 to 1.1

If you have version 1.0 (the one with the bug):

### Option 1: Download fresh (Recommended)
```bash
# Backup your data
cp data/job_agent.db data/job_agent.db.backup
cp config/profile.yaml config/profile.yaml.backup

# Download new version
# Extract and copy back your config and data
```

### Option 2: Manual fix
```bash
# Just replace the collector file
# Download the new collectors/jobspy_collector.py
```

### Option 3: Git update
```bash
git pull
```

Your database and configuration are compatible - no migration needed!

---

## Coming Soon: Stage 2

Next major update will include:
- Job scoring algorithm
- Hard filters
- Gemini API integration
- Jobs list view in dashboard
- Filtering by score

---

## How to Check Your Version

Look at the top of `collectors/jobspy_collector.py`:

**Version 1.0 (buggy):**
```python
title = row.get('title', '')
# No None checks
```

**Version 1.1 (fixed):**
```python
title = row.get('title') or ''
title = str(title).strip() if title and title != 'None' else ''
```

Or run:
```bash
python debug_jobspy.py
```

If this file exists, you have version 1.1!
