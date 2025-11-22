# LinkedIn Auto Apply Bot

An intelligent automation bot that scrapes LinkedIn job postings based on your specified keywords and automatically applies to matching positions with your resume.

## Features

- **Keyword-based Job Search**: Search for jobs using multiple domain-specific keywords
- **Smart Filtering**: Include/exclude jobs based on keyword matching in title and description
- **Auto-Apply**: Automatically fill out and submit LinkedIn Easy Apply applications
- **Resume Upload**: Automatically uploads your resume to job applications
- **Duplicate Prevention**: Tracks applied jobs to avoid duplicate applications
- **Company Filter**: Option to apply only once per company
- **Database Tracking**: SQLite database to track all applications and statistics
- **Configurable Filters**: Filter by location, job type, experience level, date posted, remote options
- **Rate Limiting**: Random delays to mimic human behavior and avoid detection
- **Comprehensive Logging**: Detailed logs of all actions and errors
- **Application Statistics**: Track success/failure rates and application history

## Project Structure

```
job_scraper/
├── linkedin_bot.py          # Main bot script
├── linkedin_scraper.py      # LinkedIn job scraping logic
├── auto_apply.py            # Auto-apply functionality
├── database.py              # SQLite database management
├── config.py                # Configuration file (EDIT THIS!)
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── linkedin_bot.log        # Log file (created on first run)
└── applied_jobs.db         # SQLite database (created on first run)
```

## Installation

### Prerequisites

- Python 3.7 or higher
- Google Chrome browser installed
- LinkedIn account
- Resume in PDF format

### Setup Steps

1. **Navigate to the project directory**:
   ```bash
   cd job_scraper
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

Before running the bot, you MUST edit the [config.py](config.py) file:

### 1. LinkedIn Credentials

```python
LINKEDIN_EMAIL = "your_email@example.com"  # Your LinkedIn login email
LINKEDIN_PASSWORD = "your_password"        # Your LinkedIn password
```

### 2. Resume Path

```python
RESUME_PATH = "/full/path/to/your/resume.pdf"  # Absolute path to your resume
```

### 3. Search Keywords

Customize the job titles/roles you're looking for:

```python
SEARCH_KEYWORDS = [
    "Python Developer",
    "Software Engineer",
    "Backend Developer",
    "Full Stack Developer"
]
```

### 4. Location and Filters

```python
LOCATION = "United States"  # Your preferred location
JOB_TYPE = ["Full-time", "Contract"]
EXPERIENCE_LEVEL = ["Entry level", "Associate", "Mid-Senior level"]
DATE_POSTED = "Past Week"
REMOTE_FILTER = "Remote"  # Options: "On-site", "Remote", "Hybrid"
```

### 5. Include/Exclude Keywords

Fine-tune which jobs to apply to:

```python
# Skip jobs with these terms
EXCLUDE_KEYWORDS = [
    "Senior",
    "Lead",
    "Manager",
    "10+ years"
]

# Prioritize jobs with these terms
INCLUDE_KEYWORDS = [
    "Python",
    "Flask",
    "Django",
    "AWS",
    "Docker"
]
```

### 6. Application Settings

```python
MAX_APPLICATIONS_PER_RUN = 50  # Maximum applications per session
EASY_APPLY_ONLY = True         # Only apply to Easy Apply jobs
AUTO_SUBMIT = False            # Set to True to auto-submit (WARNING: Test first!)
APPLY_ONCE_AT_COMPANY = True   # Avoid multiple applications to same company
```

## Usage

### Running the Bot

1. **Activate your virtual environment** (if using one):
   ```bash
   source venv/bin/activate  # macOS/Linux
   # or
   venv\Scripts\activate  # Windows
   ```

2. **Run the bot**:
   ```bash
   python linkedin_bot.py
   ```

3. **Monitor the output**: The bot will:
   - Login to LinkedIn
   - Search for jobs using your keywords
   - Filter jobs based on your criteria
   - Apply to matching jobs
   - Log all activities to console and log file

### First Run Recommendations

1. **Start with AUTO_SUBMIT = False**: This allows you to review applications before they're submitted
2. **Set MAX_APPLICATIONS_PER_RUN to a low number** (e.g., 5-10) for testing
3. **Monitor the browser** (keep HEADLESS_MODE = False) to see what's happening
4. **Review the logs** after the run to check for any issues

### Viewing Application History

The bot tracks all applications in a SQLite database. To view your application history:

```python
from database import JobDatabase
import config

db = JobDatabase(config.DATABASE_FILE)

# Get recent applications
applications = db.get_all_applications(limit=50)
for app in applications:
    print(f"{app[0]} at {app[1]} - {app[2]} - Status: {app[4]}")

# Get statistics
stats = db.get_application_stats(days=7)
print(f"Last 7 days: {stats}")
```

## Important Notes

### LinkedIn Rate Limits

- LinkedIn may detect and block automated activity
- The bot includes random delays to mimic human behavior
- Don't run the bot too frequently (recommended: once or twice per day max)
- If you get locked out, wait 24 hours before trying again

### Security Considerations

- **Never commit config.py with real credentials** to version control
- Store your credentials securely
- Consider using environment variables for credentials
- Use a strong, unique password for your LinkedIn account
- Enable 2FA on your LinkedIn account (you may need to disable it temporarily for the bot)

### AUTO_SUBMIT Warning

When `AUTO_SUBMIT = True`, the bot will automatically submit applications without your review. This is convenient but risky:

- You cannot review the application before submission
- Some applications may have additional questions you should answer personally
- Test thoroughly before enabling this feature
- Consider leaving it disabled and manually reviewing/submitting

### Legal and Ethical Considerations

- This bot is for educational purposes and personal use
- Check LinkedIn's Terms of Service - automated activity may violate their terms
- Use responsibly and at your own risk
- Consider the ethical implications of mass applications
- Personalized applications often have better success rates

## Troubleshooting

### "Element not found" errors

LinkedIn frequently updates their website structure. If you encounter element not found errors:

1. Check if LinkedIn has changed their UI
2. Update the CSS selectors in `linkedin_scraper.py` and `auto_apply.py`
3. Enable DEBUG logging to see detailed error information

### Login fails or requires verification

- LinkedIn may require 2FA or email verification
- The bot will pause to allow manual verification
- Disable 2FA temporarily if needed (not recommended for security)
- Check that your credentials are correct in `config.py`

### Resume not uploading

- Verify the resume path is absolute and correct
- Ensure the file is in PDF format
- Check file permissions
- File size should be reasonable (< 2MB recommended)

### Bot is too slow

- Reduce delays in config.py (MIN_DELAY_BETWEEN_ACTIONS, MAX_DELAY_BETWEEN_ACTIONS)
- Enable HEADLESS_MODE for faster execution
- Note: Being too fast may trigger LinkedIn's detection

### Database errors

- Ensure the `job_scraper` directory is writable
- Delete `applied_jobs.db` to reset the database
- Check Python has sqlite3 support (usually built-in)

## Logs

All bot activity is logged to:

- **Console**: Real-time output
- **Log file**: `job_scraper/linkedin_bot.log`

Log levels (set in config.py):
- `DEBUG`: Very detailed information
- `INFO`: General information about bot progress (default)
- `WARNING`: Warning messages
- `ERROR`: Error messages

## Customization

### Adding Custom Form Filling Logic

Edit the `fill_form_fields()` method in [auto_apply.py](auto_apply.py) to handle additional form fields:

```python
def fill_form_fields(self):
    # Add your custom logic here
    if "github" in field_label:
        self.fill_text_field(input_field, "https://github.com/yourusername")
```

### Adding More Search Filters

Edit the `build_search_url()` method in [linkedin_scraper.py](linkedin_scraper.py) to add more LinkedIn search filters.

### Custom Database Queries

The `JobDatabase` class in [database.py](database.py) can be extended with custom queries for analytics.

## Contributing

This is a personal automation project. Feel free to fork and customize for your needs.

## Disclaimer

This bot is provided as-is for educational purposes. Using automation on LinkedIn may violate their Terms of Service. The authors are not responsible for any consequences of using this bot, including but not limited to account suspension, job application issues, or other problems. Use at your own risk.

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the log files for detailed error information
3. Check LinkedIn's current website structure hasn't changed
4. Ensure all configuration is correct

## Future Enhancements

Potential improvements:
- [ ] Support for multiple resume versions
- [ ] Cover letter templates
- [ ] More sophisticated keyword matching (NLP)
- [ ] Integration with job boards beyond LinkedIn
- [ ] Email notifications for application status
- [ ] Dashboard for tracking applications
- [ ] Machine learning to prioritize best-fit jobs
