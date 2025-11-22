"""
Naukri.com Job Scraper
Handles login, job search, and job listing extraction
"""
import time
import random
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

logger = logging.getLogger(__name__)


class NaukriScraper:
    """Handles Naukri.com job scraping operations"""

    def __init__(self, config):
        self.config = config
        self.driver = None
        self.wait = None

    def random_delay(self, min_seconds=None, max_seconds=None):
        """Add random delay to mimic human behavior"""
        min_delay = min_seconds or self.config.MIN_DELAY_BETWEEN_ACTIONS
        max_delay = max_seconds or self.config.MAX_DELAY_BETWEEN_ACTIONS
        delay = random.uniform(min_delay, max_delay)
        logger.debug(f"Waiting {delay:.2f} seconds...")
        time.sleep(delay)

    def setup_driver(self):
        """Initialize Selenium WebDriver"""
        try:
            logger.info("Setting up Chrome WebDriver...")

            chrome_options = Options()

            if self.config.HEADLESS_MODE:
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--disable-gpu")

            # Additional options to avoid detection
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option("useAutomationExtension", False)
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

            # Set download preferences
            prefs = {
                "download.default_directory": "/tmp",
                "download.prompt_for_download": False,
            }
            chrome_options.add_experimental_option("prefs", prefs)

            # Initialize driver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.implicitly_wait(self.config.IMPLICIT_WAIT)
            self.driver.set_page_load_timeout(self.config.PAGE_LOAD_TIMEOUT)

            # Maximize window
            self.driver.maximize_window()

            # Setup explicit wait
            self.wait = WebDriverWait(self.driver, self.config.IMPLICIT_WAIT)

            logger.info("WebDriver setup successful")
            return True

        except Exception as e:
            logger.error(f"Error setting up WebDriver: {e}", exc_info=True)
            return False

    def login(self):
        """Login to Naukri.com using email and password"""
        try:
            logger.info("Navigating to Naukri.com...")
            self.driver.get("https://www.naukri.com/nlogin/login")
            self.random_delay()

            # Wait for login form
            logger.info("Waiting for login form...")
            email_field = self.wait.until(
                EC.presence_of_element_located((By.ID, "usernameField"))
            )

            # Enter email
            logger.info("Entering email...")
            email_field.clear()
            email_field.send_keys(self.config.NAUKRI_EMAIL)
            self.random_delay(1, 2)

            # Enter password
            logger.info("Entering password...")
            password_field = self.driver.find_element(By.ID, "passwordField")
            password_field.clear()
            password_field.send_keys(self.config.NAUKRI_PASSWORD)
            self.random_delay(1, 2)

            # Click login button
            logger.info("Clicking login button...")
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit' and contains(text(), 'Login')]")
            login_button.click()

            # Wait for login to complete
            logger.info("Waiting for login to complete...")
            time.sleep(self.config.DELAY_AFTER_LOGIN)

            # Check if login was successful by looking for user profile or dashboard elements
            try:
                # Look for common elements after login (profile icon, etc.)
                self.wait.until(
                    EC.presence_of_element_located((By.CLASS_NAME, "nI-gNb-drawer__icon"))
                )
                logger.info("✓ Login successful!")
                return True
            except TimeoutException:
                # Check if we need to handle 2FA or captcha
                if "verification" in self.driver.current_url.lower() or "captcha" in self.driver.page_source.lower():
                    logger.warning("Manual verification required (2FA/Captcha). Please complete it...")
                    logger.info("Waiting 30 seconds for manual verification...")
                    time.sleep(30)
                    return True
                else:
                    logger.error("Login appears to have failed - could not find expected elements")
                    return False

        except Exception as e:
            logger.error(f"Error during login: {e}", exc_info=True)
            return False

    def build_search_url(self, keyword):
        """Build Naukri search URL with filters"""
        base_url = "https://www.naukri.com/jobs"

        # Format keyword for URL
        keyword_formatted = keyword.replace(" ", "-").lower()

        # Build URL with parameters
        params = []

        # Experience range
        if hasattr(self.config, 'EXPERIENCE_MIN') and hasattr(self.config, 'EXPERIENCE_MAX'):
            params.append(f"experience={self.config.EXPERIENCE_MIN}-{self.config.EXPERIENCE_MAX}")

        # Days old filter
        if hasattr(self.config, 'DAYS_OLD'):
            params.append(f"qp={self.config.DAYS_OLD}")  # 1=last 24 hours, 7=last week, etc.

        # Build full URL
        url = f"{base_url}?k={keyword_formatted}"
        if params:
            url += "&" + "&".join(params)

        logger.debug(f"Search URL: {url}")
        return url

    def search_jobs(self, keyword):
        """Search for jobs with given keyword"""
        try:
            logger.info(f"Searching for: {keyword}")
            url = self.build_search_url(keyword)

            self.driver.get(url)
            self.random_delay(3, 5)

            # Wait for job listings to load
            try:
                self.wait.until(
                    EC.presence_of_element_located((By.CLASS_NAME, "srp-jobtuple-wrapper"))
                )
                logger.info("Job listings loaded successfully")
                return True
            except TimeoutException:
                logger.warning("No job listings found or page didn't load properly")
                return False

        except Exception as e:
            logger.error(f"Error during job search: {e}", exc_info=True)
            return False

    def get_job_cards(self):
        """Extract job cards from current search results page"""
        try:
            # Find all job cards
            job_cards = self.driver.find_elements(By.CLASS_NAME, "srp-jobtuple-wrapper")
            logger.info(f"Found {len(job_cards)} job cards on current page")
            return job_cards

        except Exception as e:
            logger.error(f"Error extracting job cards: {e}", exc_info=True)
            return []

    def extract_job_details(self, job_card):
        """Extract details from a job card"""
        try:
            job_details = {}

            # Scroll to job card
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", job_card)
            self.random_delay(0.5, 1)

            # Extract job title
            try:
                title_elem = job_card.find_element(By.CLASS_NAME, "title")
                job_details['title'] = title_elem.text.strip()
            except NoSuchElementException:
                job_details['title'] = "Unknown Title"

            # Extract company name
            try:
                company_elem = job_card.find_element(By.CLASS_NAME, "comp-name")
                job_details['company'] = company_elem.text.strip()
            except NoSuchElementException:
                job_details['company'] = "Unknown Company"

            # Extract location
            try:
                location_elem = job_card.find_element(By.CLASS_NAME, "locWdth")
                job_details['location'] = location_elem.text.strip()
            except NoSuchElementException:
                job_details['location'] = "Not specified"

            # Extract experience required
            try:
                exp_elem = job_card.find_element(By.CLASS_NAME, "expwdth")
                job_details['experience'] = exp_elem.text.strip()
            except NoSuchElementException:
                job_details['experience'] = "Not specified"

            # Extract salary
            try:
                salary_elem = job_card.find_element(By.CLASS_NAME, "salaryWdth")
                job_details['salary'] = salary_elem.text.strip()
            except NoSuchElementException:
                job_details['salary'] = "Not disclosed"

            # Extract job description snippet
            try:
                desc_elem = job_card.find_element(By.CLASS_NAME, "job-desc")
                job_details['description'] = desc_elem.text.strip()
            except NoSuchElementException:
                job_details['description'] = ""

            # Extract job URL/ID
            try:
                link_elem = job_card.find_element(By.CLASS_NAME, "title")
                job_url = link_elem.get_attribute("href")
                job_details['url'] = job_url

                # Extract job ID from URL
                if "job-listings-" in job_url:
                    job_id = job_url.split("job-listings-")[-1].split("?")[0]
                    job_details['job_id'] = job_id
                else:
                    job_details['job_id'] = job_url.split("/")[-1].split("?")[0]
            except Exception:
                job_details['url'] = ""
                job_details['job_id'] = ""

            # Extract posted date
            try:
                date_elem = job_card.find_element(By.CLASS_NAME, "fleft")
                job_details['posted_date'] = date_elem.text.strip()
            except NoSuchElementException:
                job_details['posted_date'] = "Unknown"

            # Store reference to the job card element for clicking
            job_details['card_element'] = job_card

            logger.debug(f"Extracted job: {job_details['title']} at {job_details['company']}")
            return job_details

        except Exception as e:
            logger.error(f"Error extracting job details: {e}", exc_info=True)
            return None

    def check_keywords(self, job_details):
        """Check if job matches include/exclude keyword filters"""
        try:
            # Combine title and description for keyword matching
            text_to_check = (job_details.get('title', '') + " " +
                           job_details.get('description', '')).lower()

            # Check exclude keywords
            for keyword in self.config.EXCLUDE_KEYWORDS:
                if keyword.lower() in text_to_check:
                    logger.debug(f"Job excluded due to keyword: {keyword}")
                    return False, []

            # Check include keywords
            matched_keywords = []
            for keyword in self.config.INCLUDE_KEYWORDS:
                if keyword.lower() in text_to_check:
                    matched_keywords.append(keyword)

            return True, matched_keywords

        except Exception as e:
            logger.error(f"Error checking keywords: {e}", exc_info=True)
            return True, []

    def click_job_card(self, job_card_element):
        """Click on a job card to open details"""
        try:
            # Scroll to element
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", job_card_element)
            self.random_delay(0.5, 1)

            # Click the job title link
            title_link = job_card_element.find_element(By.CLASS_NAME, "title")
            title_link.click()
            self.random_delay(2, 3)

            # Switch to new tab if opened
            if len(self.driver.window_handles) > 1:
                self.driver.switch_to.window(self.driver.window_handles[-1])
                logger.info("Switched to job details tab")
                return True
            else:
                logger.warning("Job details did not open in new tab")
                return False

        except Exception as e:
            logger.error(f"Error clicking job card: {e}", exc_info=True)
            return False

    def close_current_tab(self):
        """Close current tab and switch back to main window"""
        try:
            if len(self.driver.window_handles) > 1:
                self.driver.close()
                self.driver.switch_to.window(self.driver.window_handles[0])
                logger.debug("Closed tab and switched back to main window")
                self.random_delay(1, 2)
        except Exception as e:
            logger.error(f"Error closing tab: {e}", exc_info=True)

    def close(self):
        """Close browser and cleanup"""
        try:
            if self.driver:
                logger.info("Closing browser...")
                self.driver.quit()
                logger.info("Browser closed")
        except Exception as e:
            logger.error(f"Error closing browser: {e}", exc_info=True)
