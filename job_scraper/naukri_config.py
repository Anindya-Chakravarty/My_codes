"""
Naukri.com Auto-Apply Bot Configuration
Configure your search preferences, credentials, and job filters here
"""

# Naukri Credentials
NAUKRI_EMAIL = "anindyanarayan8@gmail.com"  # Replace with your Naukri email/username
NAUKRI_PASSWORD = "Coco124@"  # Replace with your Naukri password

# Job Search Keywords and Positions
SEARCH_KEYWORDS = [
    "Data Analyst",
    "Business Analyst",
    "Operations Analyst",
    "Strategy Analyst",
    "Product Analyst",
]

# Job Positions/Designations
JOB_POSITIONS = [
    "Analyst",
    "Associate",
    "Assistant Manager",
    "Senior Analyst",
]

# Job Search Filters
LOCATION = ["Bangalore", "Mumbai", "Delhi NCR", "Pune", "Hyderabad"]  # Preferred locations
EXPERIENCE_MIN = 0  # Minimum years of experience
EXPERIENCE_MAX = 5  # Maximum years of experience
SALARY_MIN = 700000  # Minimum salary in INR per annum (0 = no minimum)
SALARY_MAX = 1800000  # Maximum salary in INR per annum (0 = no maximum)

# Job Posting Freshness
DAYS_OLD = 1  # Only apply to jobs posted within last N days (1 = today's jobs)

# Application Settings
RESUME_PATH = "/Users/anindyachakravarty/Downloads/October_CV_EY/Anindya_Chakravarty_CV.pdf"  # Full path to your primary resume file
MAX_APPLICATIONS_PER_RUN = 30  # Maximum number of jobs to apply to in one session
AVOID_DUPLICATE_COMPANIES = False  # Avoid applying to multiple positions at same company

# Trial/Learning Mode
TRIAL_MODE = True  # Set to True for manual questionnaire learning, False for auto-apply
TRIAL_APPLICATIONS = 10  # Number of applications to manually complete in trial mode
QUESTIONNAIRE_DB_FILE = "job_scraper/naukri_questionnaires.json"  # Stores learned answers

# Exclude Keywords (Skip jobs with these terms in title or description)
EXCLUDE_KEYWORDS = [
    "Director",
    "Vice President",
    "VP",
    "10+ years",
    "15+ years",
    "Senior Manager",
    
]

# Include Keywords (Prioritize jobs with these terms)
INCLUDE_KEYWORDS = [
    "Python",
    "SQL",
    "Excel",
    "Power BI",
    "Analytics",
    "Operations",
    "Data",
    "Banking",
    "Finance",
    "Trading",
]

# Browser Settings
HEADLESS_MODE = False  # Set to True to run browser in background (not recommended for trial mode)
BROWSER_TYPE = "chrome"  # Options: chrome, firefox
IMPLICIT_WAIT = 10  # Seconds to wait for elements to load
PAGE_LOAD_TIMEOUT = 30  # Seconds to wait for page to load

# Logging
LOG_FILE = "job_scraper/naukri_bot.log"
LOG_LEVEL = "INFO"  # Options: DEBUG, INFO, WARNING, ERROR

# Database (to track applied jobs)
DATABASE_FILE = "job_scraper/naukri_applied_jobs.db"

# Rate Limiting (to avoid Naukri detection)
MIN_DELAY_BETWEEN_ACTIONS = 2  # Minimum seconds between actions
MAX_DELAY_BETWEEN_ACTIONS = 5  # Maximum seconds between actions
DELAY_BETWEEN_APPLICATIONS = 45  # Seconds to wait between job applications
DELAY_AFTER_LOGIN = 5  # Seconds to wait after login

# Auto-fill Personal Details (for application forms)
PERSONAL_INFO = {
    "full_name": "Your Full Name",
    "email": "your_email@example.com",
    "phone": "9876543210",
    "current_location": "Bangalore",
    "current_company": "Your Current Company",
    "current_designation": "Your Current Role",
    "total_experience_years": 3,
    "total_experience_months": 6,
    "current_ctc_lakhs": 8,
    "expected_ctc_lakhs": 12,
    "notice_period_days": 30,
}

# Education Details (for application forms)
EDUCATION = {
    "highest_qualification": "Bachelor of Technology",
    "university": "Your University",
    "graduation_year": 2020,
    "specialization": "Computer Science",
}

# Skills (for skill matching questions)
SKILLS = [
    "Python", "SQL", "Excel", "Power BI", "Tableau",
    "Data Analysis", "Business Analysis", "Stakeholder Management",
    "Process Improvement", "Project Management"
]

# Common Questionnaire Answers (These will be learned and expanded in trial mode)
DEFAULT_ANSWERS = {
    # Yes/No questions
    "willing_to_relocate": "yes",
    "have_own_laptop": "yes",
    "willing_to_work_night_shift": "no",
    "currently_serving_notice_period": "no",

    # Numeric questions
    "years_of_experience_in_python": "2",
    "years_of_experience_in_sql": "3",
    "years_of_experience_in_excel": "4",

    # Text questions
    "why_should_we_hire_you": "I am a dedicated professional with strong analytical skills and experience in data-driven decision making.",
    "cover_letter": "Dear Hiring Manager,\n\nI am excited to apply for this position...",
}
