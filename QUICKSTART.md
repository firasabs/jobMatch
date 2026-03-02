# 🚀 Quick Start Guide

## Stage 1 is Complete! Here's what works:

### ✅ Ready to Use:
1. Database setup
2. Job fetching from Indeed/LinkedIn/Glassdoor
3. Basic dashboard
4. Statistics tracking

---

## Installation (5 minutes)

### 1. Extract and Setup

```bash
# Extract the archive
tar -xzf job_agent_stage1.tar.gz
cd job_agent

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Configure

```bash
# Copy environment file
cp .env.example .env

# Edit your profile (IMPORTANT!)
nano config/profile.yaml
```

**Edit `config/profile.yaml`:**
- Set your target roles
- Add your locations
- List your skills (must-have and nice-to-have)
- Add keywords to exclude (Senior, Lead, etc.)

### 3. Initialize Database

```bash
python cli.py init-db
```

### 4. Test Installation

```bash
python test_installation.py
```

You should see all ✅ checks pass!

---

## First Run (2 minutes)

### Fetch Jobs

```bash
# Fetch up to 50 jobs
python cli.py fetch --max-results 50
```

This will:
- Search Indeed, LinkedIn, Glassdoor
- Download job postings
- Store in SQLite database
- Deduplicate by URL

**Expected output:**
```
Starting FETCH run
Fetching jobs...
Available sources: ['indeed', 'linkedin', 'glassdoor']
Jobs fetched: 45
New jobs: 42
Duplicates skipped: 3
✅ Fetch completed!
```

### View Statistics

```bash
python cli.py stats
```

### Launch Dashboard

```bash
streamlit run app.py
```

Open browser to http://localhost:8501

---

## What You Can Do Now

### ✅ Working Commands:

```bash
# Initialize database
python cli.py init-db

# Fetch new jobs
python cli.py fetch --max-results 100

# View stats
python cli.py stats

# Launch dashboard
streamlit run app.py
```

### ⏳ Coming in Stage 2:

```bash
# Score jobs (not yet implemented)
python cli.py score

# Full pipeline (partial)
python cli.py run-all
```

---

## Troubleshooting

### "No jobs found" or "Empty DataFrame"

**This is a common JobSpy issue!** JobSpy may not work in all regions/countries.

**Quick fix - Use Mock Mode:**
```bash
# Generate sample jobs for testing
python cli.py fetch --mock --max-results 30
python cli.py stats
streamlit run app.py
```

Mock mode generates realistic sample data so you can:
- ✅ Test the entire system
- ✅ Develop scoring logic
- ✅ Build the dashboard
- ✅ Test resume generation

**For real job data:**
1. Run: `python debug_jobspy_enhanced.py`
2. See which scenarios work
3. Update `config/profile.yaml` accordingly
4. Try with VPN if needed
5. See: `JOBSPY_EMPTY_RESULTS.md` for detailed guide

### "JobSpy not available"

```bash
pip install python-jobspy
```

### "Database locked"

Kill any running processes:
```bash
pkill -f streamlit
pkill -f python
```

### Check logs

```bash
tail -f logs/job_agent.log
```

---

## Project Structure

```
job_agent/
├── cli.py              # Main CLI (python cli.py <command>)
├── app.py              # Dashboard (streamlit run app.py)
├── config/
│   └── profile.yaml    # YOUR PREFERENCES (edit this!)
├── data/
│   └── job_agent.db    # SQLite database (auto-created)
├── logs/
│   └── job_agent.log   # Application logs
└── outputs/            # Generated resumes (Stage 5)
```

---

## Configuration Tips

### Good `profile.yaml` example:

```yaml
target_roles:
  - "Backend Developer"
  - "Software Engineer"
  - "Python Developer"

locations:
  - "Remote"
  - "Israel"
  - "Tel Aviv"

must_have_keywords:
  - "Python"
  - "SQL"
  - "REST API"

nice_to_have_keywords:
  - "Docker"
  - "Kubernetes"
  - "PostgreSQL"

exclude_keywords:
  - "Senior"
  - "Lead"
  - "5+ years"
  - "Manager"

scoring:
  min_score_to_show: 60

fetch:
  sources:
    - "indeed"
    - "linkedin"
  results_wanted: 100
  hours_old: 168  # Last 7 days
```

---

## Next Steps

### Ready for Stage 2?

Stage 2 will add:
- ✅ Job scoring (0-100)
- ✅ Hard filters (auto-exclude)
- ✅ Scoring reasons (why this score?)
- ✅ TF-IDF similarity
- ✅ Optional Gemini integration
- ✅ Full jobs list in dashboard

Say **"Let's do Stage 2!"** when ready! 🚀

---

## Need Help?

1. Check logs: `logs/job_agent.log`
2. Run test: `python test_installation.py`
3. Read full docs: `README.md`
4. Check Stage 1 summary: `STAGE1_COMPLETE.md`

---

## What's Working vs. What's Coming

| Feature | Status |
|---------|--------|
| Database setup | ✅ Working |
| Job fetching | ✅ Working |
| Deduplication | ✅ Working |
| Basic dashboard | ✅ Working |
| Statistics | ✅ Working |
| **Job scoring** | ⏳ Stage 2 |
| **Hard filters** | ⏳ Stage 2 |
| **Jobs list view** | ⏳ Stage 2 |
| **Resume generation** | ⏳ Stage 5 |
| **Cover letters** | ⏳ Future |

---

Enjoy! 🎉
