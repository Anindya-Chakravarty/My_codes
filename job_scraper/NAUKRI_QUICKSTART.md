# Naukri Bot - Quick Start Guide

Get started with the Naukri.com Auto Apply Bot in 5 minutes!

## 📋 Before You Start

Make sure you have:
- [ ] Python 3.7+ installed
- [ ] Google Chrome browser
- [ ] Your Naukri.com login credentials
- [ ] Resume in PDF format

## 🚀 Step-by-Step Setup

### Step 1: Install Dependencies (1 minute)

```bash
cd job_scraper
pip install selenium webdriver-manager
```

### Step 2: Configure the Bot (2 minutes)

Open [naukri_config.py](naukri_config.py) and update these **REQUIRED** fields:

```python
# 1. Your Naukri credentials
NAUKRI_EMAIL = "your_email@example.com"  # ← Change this
NAUKRI_PASSWORD = "your_password"         # ← Change this

# 2. Path to your resume (use full path)
RESUME_PATH = "/Users/yourname/Documents/resume.pdf"  # ← Change this

# 3. Job search keywords (what jobs you want)
SEARCH_KEYWORDS = [
    "Data Analyst",           # ← Change to your target roles
    "Business Analyst",
]

# 4. Your personal details (for auto-filling forms)
PERSONAL_INFO = {
    "full_name": "Your Name",              # ← Change these
    "email": "your_email@example.com",
    "phone": "9876543210",
    "current_location": "Bangalore",
    "current_company": "Current Company",
    "current_designation": "Your Role",
    "total_experience_years": 3,
    "current_ctc_lakhs": 8,
    "expected_ctc_lakhs": 12,
    "notice_period_days": 30,
}
```

### Step 3: Run Trial Mode (First Time - 30 minutes)

```bash
python naukri_bot.py
```

**What happens:**
1. Browser opens and logs into Naukri ✅
2. Searches for jobs based on your keywords ✅
3. Opens job application forms ✅
4. **YOU manually fill the forms** while bot watches 👀
5. Bot learns your answers for future automation 🧠
6. Repeat for 5 applications ✅

**Important:**
- Don't submit the form immediately
- Wait for the bot prompt: `Press Enter when you've completed filling the form`
- This allows the bot to learn your answers

### Step 4: Enable Auto Mode (After Trial Runs)

After completing 5 trial applications, edit [naukri_config.py](naukri_config.py):

```python
# Change this:
TRIAL_MODE = False  # ← Set to False to enable auto-apply

# Optionally enable auto-submit:
AUTO_SUBMIT = True  # ← Set to True for full automation (test first!)
```

### Step 5: Run Auto Mode

```bash
python naukri_bot.py
```

Now the bot will automatically:
- Search for jobs ✅
- Open applications ✅
- Fill forms using learned answers ✅
- Submit (if AUTO_SUBMIT=True) ✅

## ⚡ Common Configurations

### Conservative Settings (Recommended for Beginners)
```python
TRIAL_MODE = True           # Learn first
MAX_APPLICATIONS_PER_RUN = 5
DAYS_OLD = 1                # Only today's jobs
AUTO_SUBMIT = False         # Review before submit
```

### Aggressive Settings (After Testing)
```python
TRIAL_MODE = False
MAX_APPLICATIONS_PER_RUN = 30
DAYS_OLD = 3                # Last 3 days
AUTO_SUBMIT = True          # Full automation
```

### Targeted Search
```python
SEARCH_KEYWORDS = [
    "Python Developer Bangalore",
    "Data Analyst fintech 2-4 years",
    "Business Analyst SQL Python"
]

INCLUDE_KEYWORDS = ["Python", "SQL", "Remote"]
EXCLUDE_KEYWORDS = ["Senior", "Lead", "10+ years"]
```

## 🎯 Example Use Cases

### Use Case 1: Fresh Graduate
```python
SEARCH_KEYWORDS = ["Associate Analyst", "Trainee", "Entry Level Analyst"]
EXPERIENCE_MIN = 0
EXPERIENCE_MAX = 1
EXCLUDE_KEYWORDS = ["Senior", "2+ years", "Experienced"]
```

### Use Case 2: Mid-Level Professional
```python
SEARCH_KEYWORDS = ["Business Analyst", "Data Analyst", "Operations Manager"]
EXPERIENCE_MIN = 3
EXPERIENCE_MAX = 6
SALARY_MIN = 800000
SALARY_MAX = 1500000
```

### Use Case 3: Remote Jobs Only
```python
SEARCH_KEYWORDS = [
    "Remote Python Developer",
    "Work from Home Analyst",
    "Remote Data Scientist"
]
INCLUDE_KEYWORDS = ["Remote", "Work from home", "WFH"]
```

## 📊 Checking Your Progress

### View Today's Applications
```bash
tail -f job_scraper/naukri_bot.log
```

### Check Learned Answers
```bash
cat job_scraper/naukri_questionnaires.json
```

### Database Query
```bash
sqlite3 job_scraper/naukri_applied_jobs.db "SELECT job_title, company_name, applied_date FROM applied_jobs ORDER BY applied_date DESC LIMIT 10;"
```

## ⚠️ Important Tips

### DO ✅
- Start with TRIAL_MODE = True for first 5-10 runs
- Use specific, targeted keywords
- Monitor the first few runs with browser visible
- Run once or twice per day maximum
- Keep resume updated and relevant
- Review logs after each run

### DON'T ❌
- Don't enable AUTO_SUBMIT without testing first
- Don't run bot more than 2-3 times per day
- Don't use generic keywords like "job" or "work"
- Don't skip trial mode (bot won't know how to answer questions)
- Don't leave bot unattended on first run

## 🐛 Quick Troubleshooting

### Bot can't login
```python
# Check credentials in config
NAUKRI_EMAIL = "correct_email@example.com"
NAUKRI_PASSWORD = "correct_password"
```

### Resume not uploading
```bash
# Use absolute path (not relative)
# Mac/Linux example:
RESUME_PATH = "/Users/yourname/Documents/resume.pdf"

# Windows example:
RESUME_PATH = "C:/Users/yourname/Documents/resume.pdf"
```

### No jobs found
```python
# Make keywords more specific
SEARCH_KEYWORDS = ["Data Analyst Bangalore fintech"]

# Increase date range
DAYS_OLD = 7  # Last week instead of just today
```

### Bot not learning answers
```python
# Make sure trial mode is ON
TRIAL_MODE = True

# Wait for prompt before pressing Enter
# Bot shows: "Press Enter when you've completed filling the form"
```

## 📞 Need Help?

1. **Read the full documentation**: [NAUKRI_README.md](NAUKRI_README.md)
2. **Check logs**: `cat job_scraper/naukri_bot.log`
3. **Enable debug mode**: Set `LOG_LEVEL = "DEBUG"` in config
4. **Test with conservative settings first**

## 🎓 Learning Path

**Week 1**: Trial mode (5-10 manual applications)
```python
TRIAL_MODE = True
TRIAL_APPLICATIONS = 10
```

**Week 2**: Semi-auto mode (review before submit)
```python
TRIAL_MODE = False
AUTO_SUBMIT = False
MAX_APPLICATIONS_PER_RUN = 10
```

**Week 3+**: Full auto mode (if confident)
```python
TRIAL_MODE = False
AUTO_SUBMIT = True
MAX_APPLICATIONS_PER_RUN = 30
```

## ✅ Pre-Flight Checklist

Before running the bot, verify:

- [ ] Python 3.7+ installed (`python --version`)
- [ ] Dependencies installed (`pip list | grep selenium`)
- [ ] Chrome browser installed
- [ ] [naukri_config.py](naukri_config.py) edited with your details
- [ ] Resume file exists at specified path
- [ ] Naukri credentials are correct
- [ ] Keywords are relevant to your job search

## 🚀 Ready to Go!

If you've completed the checklist, you're ready to start:

```bash
# First run (trial mode)
python naukri_bot.py

# After 5-10 trial runs, switch to auto mode in config
# Then run again
python naukri_bot.py
```

---

**Good luck with your job search! 🎯**

The bot will save you hours of repetitive form-filling. Use the time saved to:
- Customize your resume for top positions
- Prepare for interviews
- Network with recruiters
- Learn new skills

Happy job hunting! 🚀
