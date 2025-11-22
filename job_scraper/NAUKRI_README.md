# Naukri.com Auto Apply Bot

An intelligent automation bot that searches Naukri.com for jobs based on your keywords and automatically applies with a **learning mode** that captures questionnaire answers for future automation.

## 🌟 Key Features

- **🎓 Trial/Learning Mode**: Bot observes while you manually fill applications and learns your answers
- **🤖 Auto-Apply Mode**: Automatically fills forms using learned answers from trial mode
- **🔍 Smart Job Search**: Search using multiple keywords and positions
- **🎯 Advanced Filtering**: Filter by location, experience, salary, keywords, and job freshness
- **🧠 Questionnaire Learning**: AI-powered pattern matching for questionnaire questions
- **📊 Database Tracking**: SQLite database to prevent duplicate applications
- **📝 Comprehensive Logging**: Detailed logs of all activities
- **⏱️ Rate Limiting**: Random delays to avoid detection

## 🆕 What Makes This Bot Unique

Unlike other job application bots, this bot has a **learning mode** specifically designed for Naukri.com's questionnaire-heavy application process:

1. **Trial Mode** (Recommended first): You manually fill out 5-10 applications while the bot watches and learns
2. **Auto Mode**: Bot uses learned answers to automatically apply to jobs

This two-phase approach ensures high-quality applications while saving you hours of repetitive form-filling.

## 📋 Prerequisites

- Python 3.7 or higher
- Google Chrome browser
- Naukri.com account
- Resume in PDF format

## 🚀 Quick Start

### 1. Installation

Navigate to the job_scraper directory and install dependencies:

```bash
cd job_scraper
pip install selenium webdriver-manager
```

### 2. Configuration

Edit [naukri_config.py](naukri_config.py) with your details:

```python
# Your Naukri credentials
NAUKRI_EMAIL = "your_email@example.com"
NAUKRI_PASSWORD = "your_password"

# Path to your resume
RESUME_PATH = "/full/path/to/your/resume.pdf"

# Job search keywords
SEARCH_KEYWORDS = [
    "Data Analyst",
    "Business Analyst",
    "Operations Analyst",
]

# Personal information (for auto-filling forms)
PERSONAL_INFO = {
    "full_name": "Your Full Name",
    "email": "your_email@example.com",
    "phone": "9876543210",
    "current_location": "Bangalore",
    "current_company": "Your Current Company",
    "current_designation": "Your Current Role",
    "total_experience_years": 3,
    "current_ctc_lakhs": 8,
    "expected_ctc_lakhs": 12,
    "notice_period_days": 30,
}
```

### 3. Run Trial Mode (IMPORTANT FIRST STEP)

Start with trial mode to teach the bot your answers:

```bash
python naukri_bot.py
```

**In Trial Mode:**
1. Bot searches for jobs and opens applications
2. You manually fill out the forms
3. Bot observes and learns your answers
4. Repeat for 5-10 applications
5. Bot saves learned patterns to JSON file

### 4. Switch to Auto Mode

After trial runs, enable auto-apply in [naukri_config.py](naukri_config.py):

```python
TRIAL_MODE = False  # Switch to auto mode
AUTO_SUBMIT = True  # Enable automatic submission (optional)
```

Run the bot again:

```bash
python naukri_bot.py
```

Now the bot will automatically fill forms using your learned answers!

## 📖 Detailed Configuration

### Job Search Filters

```python
# Locations to search
LOCATION = ["Bangalore", "Mumbai", "Delhi NCR", "Pune"]

# Experience range
EXPERIENCE_MIN = 0
EXPERIENCE_MAX = 5

# Salary range (in INR per annum)
SALARY_MIN = 300000
SALARY_MAX = 1500000

# Only apply to jobs posted within last N days
DAYS_OLD = 1  # 1 = today's jobs only
```

### Keyword Filtering

```python
# Skip jobs containing these keywords
EXCLUDE_KEYWORDS = [
    "Director",
    "Vice President",
    "10+ years",
]

# Prioritize jobs with these keywords
INCLUDE_KEYWORDS = [
    "Python",
    "SQL",
    "Power BI",
    "Analytics",
]
```

### Application Settings

```python
# Trial mode settings
TRIAL_MODE = True  # Start with True for learning
TRIAL_APPLICATIONS = 5  # Number of manual applications for learning

# Auto mode settings
MAX_APPLICATIONS_PER_RUN = 30  # Max applications per session
AUTO_SUBMIT = False  # Set True to auto-submit (test first!)
AVOID_DUPLICATE_COMPANIES = False  # Avoid multiple applications to same company
```

## 🎓 How Trial Mode Works

The learning system uses intelligent pattern matching:

**Example: Notice Period Question**

```
Trial Run 1: "What is your notice period?" → You answer: "30"
Trial Run 2: "Notice period in days?" → Bot recognizes pattern and suggests: "30"
Trial Run 3: "Current notice period?" → Bot auto-fills: "30"
```

**Pattern Recognition Examples:**

- "Willing to relocate?" → Recognizes as relocation question
- "Years of experience in Python?" → Recognizes as skill experience question
- "Current CTC?" → Recognizes as salary question
- "Why should we hire you?" → Recognizes as motivational question

Learned answers are stored in [naukri_questionnaires.json](naukri_questionnaires.json).

## 📊 Viewing Application History

The bot tracks all applications in a SQLite database. View your stats:

```python
from database import JobDatabase

db = JobDatabase("job_scraper/naukri_applied_jobs.db")

# Get recent applications
apps = db.get_all_applications(limit=50)
for app in apps:
    print(f"{app[0]} at {app[1]} - Status: {app[4]}")

# Get statistics
stats = db.get_application_stats(days=7)
print(f"Last 7 days: {stats}")
```

Or check the log file: [job_scraper/naukri_bot.log](naukri_bot.log)

## 🛡️ Safety Features

### Rate Limiting
- Random delays between actions (2-5 seconds)
- Longer delays between applications (45 seconds)
- Human-like browsing patterns

### Duplicate Prevention
- Database tracking of applied jobs
- Optional company-level deduplication
- Job ID verification

### Error Handling
- Graceful handling of missing elements
- Automatic tab cleanup
- Detailed error logging

## ⚠️ Important Notes

### Naukri.com Detection
- Naukri may detect automated activity
- Use responsibly (1-2 sessions per day max)
- The bot includes anti-detection measures but is not foolproof
- Long delays and human-like behavior are built-in

### Trial Mode Best Practices
1. Complete at least 5 applications in trial mode
2. Apply to diverse job types to learn various question patterns
3. Be consistent with your answers
4. Review learned patterns before enabling auto mode

### Auto Mode Precautions
- Start with `AUTO_SUBMIT = False` to review applications
- Test thoroughly before enabling auto-submit
- Monitor first few auto applications closely
- Some applications may still require manual intervention

### Legal & Ethical Considerations
- This bot is for personal use and educational purposes
- May violate Naukri.com Terms of Service
- Use at your own risk
- Personalized applications generally have better success rates

## 🔧 Troubleshooting

### Login Issues
- Check credentials in config
- Naukri may require 2FA/OTP - bot will pause for manual verification
- Try logging in manually first to verify credentials

### Resume Upload Fails
- Ensure resume path is absolute (full path)
- File must be PDF format
- File size should be < 2MB
- Check file permissions

### Questions Not Being Learned
- Ensure you're in Trial Mode (`TRIAL_MODE = True`)
- Wait until prompted to press Enter before submitting
- Check [naukri_questionnaires.json](naukri_questionnaires.json) to verify saved answers

### Bot Can't Find Jobs
- Verify search keywords in config
- Check if Naukri UI has changed (may need selector updates)
- Enable DEBUG logging for detailed information

### Element Not Found Errors
- Naukri frequently updates their website
- Selectors in [naukri_scraper.py](naukri_scraper.py) and [naukri_auto_apply.py](naukri_auto_apply.py) may need updates
- Enable DEBUG logging to identify failing selectors

## 📁 Project Structure

```
job_scraper/
├── naukri_bot.py              # Main bot orchestrator
├── naukri_scraper.py          # Job search and scraping
├── naukri_auto_apply.py       # Application automation
├── naukri_questionnaire.py    # Learning system
├── naukri_config.py           # Configuration (EDIT THIS!)
├── database.py                # SQLite database (shared with LinkedIn bot)
├── naukri_applied_jobs.db     # Applied jobs database (created on first run)
├── naukri_questionnaires.json # Learned answers (created in trial mode)
└── naukri_bot.log             # Log file (created on first run)
```

## 🔄 Typical Workflow

### Phase 1: Learning (Day 1)
1. Configure [naukri_config.py](naukri_config.py) with your details
2. Set `TRIAL_MODE = True`
3. Run bot: `python naukri_bot.py`
4. Manually complete 5-10 applications while bot learns
5. Review [naukri_questionnaires.json](naukri_questionnaires.json)

### Phase 2: Semi-Auto (Day 2-3)
1. Set `TRIAL_MODE = False`, keep `AUTO_SUBMIT = False`
2. Run bot: `python naukri_bot.py`
3. Bot fills forms automatically
4. You review and submit manually
5. Learn any new question patterns

### Phase 3: Full Auto (Day 4+)
1. Set `AUTO_SUBMIT = True`
2. Run bot: `python naukri_bot.py`
3. Bot applies automatically
4. Monitor logs and database for results

## 📚 Advanced Features

### Exporting Learned Answers

```python
from naukri_questionnaire import QuestionnaireManager

qm = QuestionnaireManager("job_scraper/naukri_questionnaires.json")
qm.export_answers("my_learned_answers.txt")
```

### Importing Answers from Another Session

```python
qm.import_answers("previous_session_questionnaires.json")
```

### Viewing Learning Statistics

```python
stats = qm.get_statistics()
print(f"Total learned patterns: {stats['total_patterns']}")
print(f"By type: {stats['by_type']}")
print(f"Most common questions: {stats['most_common']}")
```

### Custom Question Patterns

Edit [naukri_questionnaire.py](naukri_questionnaire.py) `extract_question_pattern()` method to add custom patterns.

## 🎯 Tips for Best Results

1. **Be Specific with Keywords**: Use exact job titles from Naukri listings
2. **Start Conservative**: Use `DAYS_OLD = 1` to apply to fresh postings
3. **Monitor First Run**: Keep `HEADLESS_MODE = False` to watch the bot
4. **Iterate on Filters**: Adjust `INCLUDE_KEYWORDS` and `EXCLUDE_KEYWORDS` based on results
5. **Regular Runs**: Run once daily for best results (don't over-use)
6. **Review Logs**: Check logs after each run to understand bot behavior
7. **Update Resume**: Keep resume updated and targeted for your search

## 🤝 Comparison with LinkedIn Bot

This project also includes a LinkedIn bot ([linkedin_bot.py](linkedin_bot.py)). Here's how they compare:

| Feature | Naukri Bot | LinkedIn Bot |
|---------|-----------|--------------|
| Learning Mode | ✅ Yes | ❌ No |
| Questionnaires | ✅ Advanced handling | ⚠️ Basic |
| Easy Apply | N/A | ✅ Yes |
| Trial Mode | ✅ Yes | ❌ No |
| Pattern Recognition | ✅ AI-powered | ❌ Rule-based |

**Recommendation**: Use both bots for maximum job applications!

## 📞 Support

For issues:
1. Check this README and troubleshooting section
2. Review log files: [job_scraper/naukri_bot.log](job_scraper/naukri_bot.log)
3. Enable DEBUG logging: Set `LOG_LEVEL = "DEBUG"` in config
4. Check if Naukri UI has changed

## 📜 License

This project is for educational and personal use only. Use responsibly and at your own risk.

## ⚡ Quick Reference Commands

```bash
# Install dependencies
pip install selenium webdriver-manager

# Run in trial mode (learning)
python naukri_bot.py

# View learned patterns
cat job_scraper/naukri_questionnaires.json

# View application history
cat job_scraper/naukri_bot.log

# Check database
sqlite3 job_scraper/naukri_applied_jobs.db "SELECT * FROM applied_jobs ORDER BY applied_date DESC LIMIT 10;"
```

---

**Made with ❤️ for job seekers who are tired of filling the same forms repeatedly!**

Good luck with your job hunt! 🚀
