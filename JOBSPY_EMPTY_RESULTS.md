# 🔍 JobSpy Troubleshooting - Empty Results

## Problem: JobSpy Returns Empty DataFrame

When you run `python debug_jobspy.py` and get:
```
⚠️  JobSpy returned empty DataFrame
Try different search terms or check your internet connection
```

This means JobSpy is working, but not finding any jobs. Here's why and what to do.

---

## Why JobSpy Returns Empty Results

### 1. **Geographic Restrictions**
Job sites may block or limit access from certain countries/IPs.

**Solution:**
- Use VPN (try US, UK, or local country VPN)
- Try different job sites (Indeed, LinkedIn, Glassdoor)

### 2. **Search Terms Too Specific**
"Python developer" in "Israel" might not have results on some sites.

**Solution:**
Try broader terms:
```python
# Instead of:
"python developer" + "Israel"

# Try:
"developer" + "Israel"
"software engineer" + "Tel Aviv"
"backend" + "Remote"
```

### 3. **Location Format**
JobSpy may not recognize certain location formats.

**Working formats:**
- ✅ "Remote"
- ✅ "Tel Aviv, Israel"
- ✅ "Israel"
- ✅ "United States"
- ❌ "Rehovot" (too specific, may not work)

### 4. **Rate Limiting**
Job sites may temporarily block repeated requests.

**Solution:**
- Wait 5-10 minutes
- Reduce number of requests
- Use mock mode for testing: `python cli.py fetch --mock`

### 5. **JobSpy Version Issues**
The library may have bugs or API changes.

**Solution:**
```bash
# Update JobSpy
pip install --upgrade python-jobspy

# Check version
pip show python-jobspy
```

### 6. **Site-Specific Issues**
Some job sites may be temporarily down or changed their API.

**Solution:**
Try one site at a time:
```yaml
# config/profile.yaml
fetch:
  sources: ["indeed"]  # Start with just Indeed
```

---

## Step-by-Step Debugging

### Step 1: Run Enhanced Debug
```bash
python debug_jobspy_enhanced.py
```

This tests multiple scenarios and shows which ones work.

### Step 2: Check What Works
Look for ✅ successful tests:
```
✅ Working scenarios:
   • Indeed - Tel Aviv - Software: 5 jobs
```

### Step 3: Update Your Config
Use the settings that worked:
```yaml
# config/profile.yaml
fetch:
  sources: ["indeed"]
  search_terms:
    - "software engineer"
  locations:
    - "Tel Aviv"
  results_wanted: 50
```

### Step 4: Test with CLI
```bash
python cli.py fetch --max-results 10
```

---

## Alternative: Use Mock Mode

If JobSpy doesn't work in your region, use **mock mode** for testing:

```bash
# Fetch sample data (no real API calls)
python cli.py fetch --mock --max-results 30
```

This generates realistic sample jobs so you can:
- ✅ Test the database
- ✅ Test the dashboard
- ✅ Develop scoring logic
- ✅ Test resume generation

Later, when JobSpy works, switch back to real mode.

---

## Working Configurations by Region

### Israel:
```yaml
fetch:
  sources: ["indeed"]
  search_terms:
    - "software engineer"
    - "developer"
  locations:
    - "Tel Aviv"
    - "Israel"
  results_wanted: 50
```

### United States:
```yaml
fetch:
  sources: ["indeed", "linkedin"]
  search_terms:
    - "software engineer"
    - "backend developer"
  locations:
    - "Remote"
    - "San Francisco, CA"
  results_wanted: 100
```

### Europe:
```yaml
fetch:
  sources: ["indeed"]
  search_terms:
    - "developer"
  locations:
    - "Remote"
    - "Berlin, Germany"
    - "Amsterdam, Netherlands"
  results_wanted: 50
```

---

## Check JobSpy GitHub Issues

JobSpy is an open-source project and may have known issues:

1. Visit: https://github.com/Bunsly/JobSpy/issues
2. Search for your country or error
3. Check recent issues (last 30 days)
4. Report new issue if needed

---

## Manual Testing in Browser

Before blaming JobSpy, check if jobs exist:

1. **Indeed:**
   - Go to: https://indeed.com (or your local Indeed site)
   - Search: "software engineer"
   - Location: "Israel" (or your location)
   - Do results appear?

2. **LinkedIn:**
   - Go to: https://www.linkedin.com/jobs
   - Search similar terms
   - Check if location works

3. **If browser works but JobSpy doesn't:**
   - JobSpy may be blocked (scraping detection)
   - Try VPN
   - Try mock mode
   - Wait and retry later

---

## Development Workflow Without JobSpy

You can develop the entire system without real job data:

### 1. Use Mock Mode
```bash
# Generate sample jobs
python cli.py fetch --mock --max-results 30
```

### 2. Develop Scoring (Stage 2)
```bash
# Score the mock jobs
python cli.py score
```

### 3. Build Dashboard
```bash
streamlit run app.py
```

### 4. Test Resume Generation
```bash
python cli.py generate-resume --job-id 1
```

### 5. When JobSpy Works
Switch back to real mode by removing `--mock` flag.

---

## Try Different JobSpy Parameters

Sometimes tweaking parameters helps:

```python
from jobspy import scrape_jobs

# Try different parameters
jobs = scrape_jobs(
    site_name='indeed',
    search_term='developer',
    location='Israel',
    results_wanted=10,
    hours_old=336,  # Last 2 weeks instead of 1
    country_indeed='Israel',  # Explicitly set country
    offset=0,  # Start from first result
)
```

---

## Report Your Issue

If nothing works, document:

**Your setup:**
```
OS: macOS / Linux / Windows
Python: 3.11
JobSpy version: X.X.X
Location: Israel
```

**What you tried:**
```bash
python debug_jobspy_enhanced.py
# Results: All tests failed
```

**Error logs:**
```
Check logs/job_agent.log
```

---

## Recommended Next Steps

### Option 1: Use Mock Mode (Recommended for Development)
```bash
# Continue developing with sample data
python cli.py fetch --mock --max-results 30
python cli.py stats
streamlit run app.py
```

### Option 2: Try Different Settings
```bash
# Run enhanced debug
python debug_jobspy_enhanced.py

# Update config based on what works
nano config/profile.yaml

# Try again
python cli.py fetch --max-results 10
```

### Option 3: Report Issue & Wait
- Update JobSpy: `pip install --upgrade python-jobspy`
- Report issue: https://github.com/Bunsly/JobSpy/issues
- Check back in a few days

---

## Summary

**JobSpy empty results are usually caused by:**
1. Geographic restrictions → Use VPN
2. Search too specific → Use broader terms
3. Location format → Try "Remote" or major cities
4. Rate limiting → Wait 5-10 minutes
5. Site issues → Try different sources

**Best solution for development:**
```bash
python cli.py fetch --mock --max-results 30
```

This lets you continue building while JobSpy issues are resolved.

---

**Still stuck? Ask for help with the output of:**
```bash
python debug_jobspy_enhanced.py > debug_output.txt
cat debug_output.txt
```
