# JobMatch Resume Tailor

> A local, free, self-hosted job search and resume tailoring system for macOS.

## 🎯 What is this?

JobMatch is a personal tool that helps you:

1. **Fetch** job postings from public sources (Indeed, LinkedIn, Glassdoor)
2. **Score** jobs based on your profile and preferences
3. **Generate** tailored resumes per job
4. **Track** your applications with a simple dashboard

**Key principles:**
- ✅ 100% local (or hybrid with free Gemini API)
- ✅ Never invents fake experience
- ✅ Simple, predictable workflow
- ✅ Free and open-source

## 📋 Prerequisites

- **macOS** (tested on macOS 12+)
- **Python 3.11+**
- **Git** (for cloning)

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd job_agent
```

### 2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Setup configuration

```bash
# Copy environment template
cp .env.example .env

# Edit your profile
nano config/profile.yaml
```

Edit `config/profile.yaml` to match your:
- Target roles
- Locations
- Skills (must-have and nice-to-have)
- Excluded keywords

### 5. Initialize database

```bash
python cli.py init-db
```

### 6. Create your base resume

Create `resume/base_resume.json` with your experience (see `resume/base_resume.example.json`).

## 📖 Usage

### Basic Workflow

```bash
# 1. Fetch new jobs
python cli.py fetch

# 2. Score jobs
python cli.py score

# 3. Launch dashboard
streamlit run app.py

# Or run everything at once:
python cli.py run-all
```

### Command Reference

```bash
# Initialize database
python cli.py init-db

# Fetch jobs from configured sources
python cli.py fetch [--max-results 100]

# Score all unscored jobs
python cli.py score [--run-id <id>]

# Generate resume for a specific job
python cli.py generate-resume --job-id <id>

# Run full pipeline
python cli.py run-all

# Show statistics
python cli.py stats
```

## 🎛️ Scoring Modes

### Mode 1: Local Only (Default)

Uses TF-IDF for fast, deterministic scoring.

```bash
# In .env
SCORING_MODE=local
```

**Pros:** Fast, 100% private, no API dependencies
**Cons:** Basic semantic understanding

### Mode 2: Hybrid (Local + Gemini)

Uses TF-IDF for initial filtering, then Gemini API for deep analysis of top jobs.

```bash
# Get free API key from https://aistudio.google.com/apikey

# In .env
SCORING_MODE=hybrid
GEMINI_API_KEY=your_key_here
```

**Pros:** Smarter matching, detailed reasoning
**Cons:** Requires internet, shares data with Google (but stays in free tier)

## 📊 Dashboard

Launch with:

```bash
streamlit run app.py
```

Features:
- Filter jobs by score, location, status
- View detailed scoring reasons
- Generate tailored resumes
- Mark as applied/skipped
- Track application status

## 🏗️ Project Structure

```
job_agent/
├── app.py                    # Streamlit dashboard
├── cli.py                    # Command-line interface
├── config/
│   └── profile.yaml          # Your preferences
├── collectors/               # Job scrapers
├── scoring/                  # Scoring logic
├── resume/                   # Resume generation
├── utils/                    # Database, logging, text
├── data/                     # SQLite database
└── outputs/                  # Generated resumes
```

## 🔧 Configuration

### profile.yaml

Main configuration file:

```yaml
target_roles:
  - "Junior Backend Developer"

locations:
  - "Israel"
  - "Remote"

must_have_keywords:
  - "SQL"
  - ".NET"

exclude_keywords:
  - "Senior"
  - "5+ years"

scoring:
  min_score_to_show: 60
```

### .env

Environment variables:

```bash
DATABASE_PATH=data/job_agent.db
LOG_LEVEL=INFO
SCORING_MODE=local
GEMINI_API_KEY=  # Optional
```

## 📝 Resume Format

Your `resume/base_resume.json` should follow JSON Resume schema:

```json
{
  "basics": {
    "name": "Your Name",
    "email": "you@example.com",
    ...
  },
  "work": [...],
  "education": [...],
  "skills": [...]
}
```

See `resume/base_resume.example.json` for full example.

## 🎯 Scoring Algorithm

### Hard Filters (Automatic Exclusion)

Jobs are excluded if:
- Contains exclude_keywords ("Senior", "Lead", etc.)
- Requires too much experience (5+ years)
- Location not in allowed list

### Scoring (0-100)

For non-excluded jobs:

```
Score = Must-Have Coverage (30) 
      + Nice-to-Have Coverage (20) 
      + Text Similarity (50)
```

- **Must-Have (30 pts):** Proportion of required keywords found
- **Nice-to-Have (20 pts):** Bonus for optional keywords
- **Similarity (50 pts):** TF-IDF cosine similarity with your profile

### Gemini Mode (Hybrid Only)

Top 20 jobs get re-analyzed by Gemini for:
- Semantic understanding
- Detailed reasoning
- Nuanced matching

## 🔒 Privacy & Ethics

**Data honesty:**
- System NEVER invents experience
- Only reorders, selects, rephrases existing content
- Gemini validates resume truthfulness (in hybrid mode)

**Scraping ethics:**
- Only public job listings
- Respectful rate limits
- No login automation
- Final application is always manual

**Privacy:**
- Local mode: 100% private, all processing on your machine
- Hybrid mode: Job descriptions sent to Google Gemini API (free tier)

## 🐛 Troubleshooting

### Common issues:

**"'NoneType' object has no attribute 'strip'"**
- ✅ Fixed in latest version! Re-download `collectors/jobspy_collector.py`

**No jobs found**
- Check internet connection
- Try simpler search terms
- Run: `python debug_jobspy.py`

**Database locked**
```bash
pkill -f streamlit
pkill -f "python.*job_agent"
```

**Gemini API errors**
- Verify API key in `.env`
- Check you haven't exceeded free tier limits
- Ensure internet connection

📚 **Full troubleshooting guide:** See `TROUBLESHOOTING.md`

Check logs: `tail -f logs/job_agent.log`

## 🚀 Future Enhancements

- [ ] Cover letter generation
- [ ] Email/LinkedIn application automation
- [ ] More job sources (custom parsers)
- [ ] ML-based resume scoring
- [ ] Browser extension

## 📄 License

MIT License - see LICENSE file

## 🤝 Contributing

This is a personal tool, but contributions are welcome!

1. Fork the repo
2. Create feature branch
3. Make your changes
4. Submit PR

## ⚠️ Disclaimer

This tool is for personal use only. Always:
- Review generated resumes before sending
- Respect job sites' terms of service
- Apply manually (don't automate applications)
- Be honest in your resume content

---

**Questions?** Open an issue or check the logs in `logs/job_agent.log`
