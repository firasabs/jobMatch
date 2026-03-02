# 🔧 Troubleshooting Guide

## Common Issues and Solutions

### Issue: "'NoneType' object has no attribute 'strip'"

**What happened:**
JobSpy returned job data with None/empty fields that our parser couldn't handle.

**✅ FIXED in latest version!**

The collector now properly handles None values. Update your files:

```bash
# Re-download the latest collector file
# Or manually apply the fix below
```

**Manual fix:**
Edit `collectors/jobspy_collector.py`, find `_parse_jobspy_row` method and ensure it handles None values:

```python
title = row.get('title') or ''
company = row.get('company') or ''
url = row.get('job_url') or row.get('url') or ''

# Convert to string and strip None values
title = str(title).strip() if title and title != 'None' else ''
company = str(company).strip() if company and company != 'None' else ''
url = str(url).strip() if url and url != 'None' else ''
```

---

### Issue: No jobs found

**Symptoms:**
```
Jobs fetched from sources: 0
New jobs: 0
```

**Solutions:**

1. **Check your internet connection**
   ```bash
   ping google.com
   ```

2. **Test JobSpy directly**
   ```bash
   python debug_jobspy.py
   ```

3. **Try simpler search terms**
   Edit `config/profile.yaml`:
   ```yaml
   search_terms:
     - "developer"
     - "software engineer"
   
   locations:
     - "Israel"
     - "Tel Aviv"
   ```

4. **Try different sources**
   ```yaml
   fetch:
     sources:
       - "indeed"  # Usually most reliable
   ```

5. **Increase results_wanted**
   ```yaml
   fetch:
     results_wanted: 100
     hours_old: 336  # Last 2 weeks instead of 1
   ```

---

### Issue: JobSpy not installed

**Symptoms:**
```
JobSpy not available (install with: pip install python-jobspy)
```

**Solution:**
```bash
source venv/bin/activate
pip install python-jobspy
```

**If that fails:**
```bash
pip install --upgrade pip
pip install python-jobspy --no-cache-dir
```

---

### Issue: Database locked

**Symptoms:**
```
sqlite3.OperationalError: database is locked
```

**Solution:**

1. **Close Streamlit**
   ```bash
   pkill -f streamlit
   ```

2. **Kill Python processes**
   ```bash
   pkill -f "python.*job_agent"
   ```

3. **Wait 5 seconds and retry**

4. **If still locked, backup and recreate:**
   ```bash
   cp data/job_agent.db data/job_agent.db.backup
   rm data/job_agent.db
   python cli.py init-db
   ```

---

### Issue: "started_at=datetime.utcnow()" printed instead of executing

**What happened:**
This is just verbose logging showing the parameter value.

**It's not an error!** The fetch command should still work.

**To reduce verbosity:**
Edit `.env`:
```bash
LOG_LEVEL=INFO  # or WARNING to reduce output
```

---

### Issue: Import errors

**Symptoms:**
```
ModuleNotFoundError: No module named 'yaml'
```

**Solution:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

**If specific module missing:**
```bash
pip install pyyaml          # for yaml
pip install sqlalchemy      # for database
pip install scikit-learn    # for scoring
pip install streamlit       # for dashboard
```

---

### Issue: "Remote" location not working

**Why:**
Different job sites handle "Remote" differently:
- Indeed: Use location "Remote"
- LinkedIn: Use "Remote" or leave empty
- Glassdoor: May not support remote-only searches

**Solution:**

1. **Include specific locations too:**
   ```yaml
   locations:
     - "Remote"
     - "Israel"
     - "Tel Aviv"
   ```

2. **Or filter by remote after fetching** (coming in Stage 2)

---

### Issue: Slow fetching

**Why:**
- Fetching from multiple sources
- Each search term × location = one request
- Job sites may rate-limit

**Expected time:**
- 3 search terms × 3 locations × 3 sources = 27 requests
- ~2-5 seconds per request = 1-2 minutes total

**To speed up:**

1. **Reduce search terms:**
   ```yaml
   search_terms:
     - "software engineer"  # Broader term
   ```

2. **Reduce locations:**
   ```yaml
   locations:
     - "Remote"
   ```

3. **Use fewer sources:**
   ```yaml
   sources:
     - "indeed"  # Just one source
   ```

---

### Issue: Job descriptions are empty

**Why:**
Some job sites don't provide full descriptions in search results.

**This is normal!** Not all jobs will have descriptions.

**In Stage 2**, we'll handle this by:
- Scoring based on title + available description
- Optionally fetching full descriptions for high-scoring jobs

---

### Issue: Debug script shows parsing failures

**Example:**
```
Successfully parsed: 3/5
Failed to parse: 2/5
```

**Why:**
Some jobs have incomplete data (missing title, company, or URL).

**This is okay!** We skip jobs with missing critical fields.

**Only worry if:**
- ALL jobs fail to parse (0/X)
- Or if less than 50% parse successfully

---

### Issue: Too many duplicates

**Symptoms:**
```
New jobs: 5
Duplicates skipped: 45
```

**Why:**
You've run fetch recently with the same search terms.

**This is working correctly!** The system prevents re-fetching the same jobs.

**To force new jobs:**
- Wait a few days (new jobs will be posted)
- Or try different search terms/locations

---

## Debug Checklist

Run through this checklist if something isn't working:

```bash
# 1. Check installation
python test_installation.py

# 2. Check database
python cli.py stats

# 3. Test JobSpy
python debug_jobspy.py

# 4. Check logs
tail -f logs/job_agent.log

# 5. Check configuration
cat config/profile.yaml

# 6. Try simple fetch
python cli.py fetch --max-results 10
```

---

## Getting Help

### 1. Check the logs
```bash
# Real-time logs
tail -f logs/job_agent.log

# Last 50 lines
tail -n 50 logs/job_agent.log

# Search for errors
grep ERROR logs/job_agent.log
```

### 2. Run debug script
```bash
python debug_jobspy.py
```

### 3. Enable debug logging
Edit `.env`:
```bash
LOG_LEVEL=DEBUG
```

Then run:
```bash
python cli.py fetch --max-results 5
```

### 4. Test each component separately

**Test database:**
```python
from utils.db import get_db_manager
db = get_db_manager()
db.create_tables()
print("✅ Database works")
```

**Test text processing:**
```python
from utils.text import clean_text, TFIDFMatcher
text = clean_text("Hello World!")
print(f"✅ Text processing works: {text}")
```

**Test collector:**
```python
from collectors.jobspy_collector import JobSpyCollector
collector = JobSpyCollector('indeed')
print(f"✅ Collector available: {collector.is_available()}")
```

---

## Still Having Issues?

1. **Update dependencies:**
   ```bash
   pip install --upgrade -r requirements.txt
   ```

2. **Recreate virtual environment:**
   ```bash
   deactivate
   rm -rf venv
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Check Python version:**
   ```bash
   python --version  # Should be 3.11+
   ```

4. **Try minimal config:**
   ```yaml
   # config/profile.yaml
   fetch:
     sources: ["indeed"]
     search_terms: ["developer"]
     locations: ["Israel"]
     results_wanted: 10
   ```

---

## Known Limitations

These are expected behaviors, not bugs:

1. **Some jobs have no descriptions** - Normal for aggregated results
2. **"Remote" searches vary by site** - Each site handles remote differently
3. **Parsing may skip some jobs** - Jobs with incomplete data are skipped
4. **Duplicates detected** - Working as intended (prevents re-fetching)
5. **Fetching takes 1-2 minutes** - Multiple API calls to job sites

---

## Report a Bug

If you found a real bug (not listed above), document:

1. **What you did:**
   ```bash
   python cli.py fetch --max-results 50
   ```

2. **What happened:**
   ```
   Error: ...
   ```

3. **Expected behavior:**
   "Should have fetched 50 jobs"

4. **Logs:**
   ```bash
   cat logs/job_agent.log
   ```

5. **System info:**
   ```bash
   python --version
   pip list | grep jobspy
   ```
