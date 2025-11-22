"""
LinkedIn Auto-Apply Bot Configuration
Configure your search preferences, credentials, and job filters here
"""

# LinkedIn Credentials
LINKEDIN_EMAIL = "chakravartyanindya98@gmail.com"  # Replace with your LinkedIn email
LINKEDIN_PASSWORD = "Asan0110#"  # Replace with your LinkedIn password

# Job Search Keywords (domain-specific)
SEARCH_KEYWORDS = [
    "Data Analyst",
    "Assistent Manager",
    "Associate Product Manager",
    "Analyst",
    "Operations Analyst",
    "Strategy Analyst", "Business Analyst banking SQL Python Power BI Agile stakeholder management Gurugram",

"Business Analyst lending domain ETL controls SDLC Jira ALM requirement gathering",

"Operations Analyst process optimization KPI tracking RCA Excel SQL dashboard",

"Process Excellence analyst Lean Six Sigma process improvement automation testing",

"Product Operations analyst fintech loan origination workflow automation",

"Risk Analyst technology risk internal controls compliance banking SDLC",

"Operational Risk Analyst control testing SOX internal audit issue remediation",

"Data Analyst Power BI Python SQL trading metrics P&L dashboards",

"Business Operations Analyst CI/CD process efficiency API monitoring",

"Strategy and Operations analyst program management stakeholder reporting",

"Quality Analyst to Business Analyst transition BA QA hybrid Agile banking",

"Automation Business Analyst Selenium API testing requirements traceability",

"Implementation Analyst fintech client onboarding UAT SIT regression",

"Reporting Analyst MIS dashboards KPI governance financial services",

"Process Analyst loan processing ETL checks pricing disbursal controls",

"Compliance Analyst banking controls testing regulatory requirements lending",

"Technology Risk Analyst SDLC control effectiveness release risk reduction",

"Operations Excellence Analyst continuous improvement RCA SOP creation",

"Business Intelligence Analyst Power BI DAX SQL banking operations",

"Product Analyst trading analytics MT5 data pipelines Python metrics"
]

# Job Search Filters
LOCATION = "India"  # Change to your preferred location
JOB_TYPE = ["Full-time", "Contract"]  # Options: Full-time, Part-time, Contract, Internship
EXPERIENCE_LEVEL = ["Entry level", "Associate", "Mid-Senior level"]  # Filter by experience
DATE_POSTED = "Past Week"  # Options: Past 24 hours, Past Week, Past Month, Any Time
REMOTE_FILTER = None  # Options: On-site, Remote, Hybrid, or None (None = all types)

# Application Settings
RESUME_PATH = "/Users/anindyachakravarty/Downloads/October_CV_EY/Anindya_Chakravarty_CV.pdf"  # Full path to your resume file
MAX_APPLICATIONS_PER_RUN = 50  # Maximum number of jobs to apply to in one session
APPLY_ONCE_AT_COMPANY = False  # Avoid applying to multiple positions at same company

# Easy Apply Settings
EASY_APPLY_ONLY = True  # Only apply to jobs with "Easy Apply" button
SKIP_COVER_LETTER = False  # Set to True to skip jobs requiring cover letters
AUTO_SUBMIT = False  # Set to True to auto-submit (WARNING: Review applications first!)

# Exclude Keywords (Skip jobs with these terms)
EXCLUDE_KEYWORDS = [
    "Director",
    "10+ years"
]

# Include Keywords (Prioritize jobs with these terms)
INCLUDE_KEYWORDS = [
    "Python",
    "Flask",
    "Database",
    "FastAPI",
    "PostgreSQL",
    "AWS",
    "Docker",
    "Excel",
    "Analytics",
    "Operations",
    "Data"
]

# Browser Settings
HEADLESS_MODE = False  # Set to True to run browser in background
BROWSER_TYPE = "chrome"  # Options: chrome, firefox
IMPLICIT_WAIT = 10  # Seconds to wait for elements to load

# Logging
LOG_FILE = "job_scraper/linkedin_bot.log"
LOG_LEVEL = "INFO"  # Options: DEBUG, INFO, WARNING, ERROR

# Database (to track applied jobs)
DATABASE_FILE = "job_scraper/applied_jobs.db"

# Rate Limiting (to avoid LinkedIn detection)
MIN_DELAY_BETWEEN_ACTIONS = 2  # Minimum seconds between actions
MAX_DELAY_BETWEEN_ACTIONS = 5  # Maximum seconds between actions
DELAY_BETWEEN_APPLICATIONS = 30  # Seconds to wait between job applications
