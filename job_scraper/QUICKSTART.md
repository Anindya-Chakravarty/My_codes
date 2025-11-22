# Quick Start Guide

Get your LinkedIn Auto Apply Bot running in 5 minutes!

## Step 1: Install Dependencies

```bash
cd job_scraper
pip install -r requirements.txt
```

## Step 2: Configure Your Bot

Edit `config.py` and update these essential settings:

### Required Settings

```python
# Your LinkedIn credentials
LINKEDIN_EMAIL = "your.email@example.com"
LINKEDIN_PASSWORD = "your_secure_password"

# Path to your resume (use absolute path)
RESUME_PATH = "/Users/yourname/Documents/resume.pdf"
```

### Customize Job Search

```python
# What jobs to search for
SEARCH_KEYWORDS = [
    "Python Developer",
    "Software Engineer",
    "Data Analyst"
]

# Where to search
LOCATION = "United States"

# Optional: Words to avoid
EXCLUDE_KEYWORDS = [
    "Senior",
    "Lead",
    "10+ years"
]
```

## Step 3: Test Run

First, do a test run with safe settings:

```python
# In config.py, set:
MAX_APPLICATIONS_PER_RUN = 5  # Only 5 applications for testing
AUTO_SUBMIT = False            # Don't auto-submit yet
HEADLESS_MODE = False          # Watch what's happening
```

Then run:

```bash
python linkedin_bot.py
```

## Step 4: Monitor the Results

Watch the console output and browser to see the bot in action.

Check the logs:
```bash
tail -f linkedin_bot.log
```

View your application stats:
```bash
python view_stats.py
```

## Step 5: Go Live (Optional)

Once you've tested and are satisfied:

```python
# In config.py:
MAX_APPLICATIONS_PER_RUN = 50  # Increase limit
AUTO_SUBMIT = True             # Enable auto-submit (use carefully!)
HEADLESS_MODE = True           # Run in background
```

## Important Safety Tips

1. **Start Small**: Test with MAX_APPLICATIONS_PER_RUN = 5
2. **Review First**: Keep AUTO_SUBMIT = False until you trust it
3. **Don't Overuse**: Run once or twice per day max
4. **Check LinkedIn**: LinkedIn may flag automated activity
5. **Backup Plan**: Have your credentials ready to login manually if needed

## Troubleshooting

### Chrome driver issues?
```bash
pip install --upgrade webdriver-manager
```

### Login fails?
- Check credentials in config.py
- LinkedIn may require verification - the bot will pause
- Temporarily disable 2FA if needed

### No jobs found?
- Adjust your SEARCH_KEYWORDS
- Change DATE_POSTED to "Past Month" for more results
- Remove or relax EXCLUDE_KEYWORDS

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Customize form filling in `auto_apply.py`
- Adjust rate limiting delays in `config.py`
- Set up a daily cron job to run automatically

## Support

Check the logs for detailed error messages:
```bash
cat linkedin_bot.log
```

View application history:
```bash
python view_stats.py --stats
```

Export to spreadsheet:
```bash
python view_stats.py --export
```

Good luck with your job search! 🎯
