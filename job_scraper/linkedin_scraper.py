"""
LinkedIn Job Scraper Module
Handles LinkedIn login, job search, and data extraction
"""
import time
import random
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from urllib.parse import quote

logger = logging.getLogger(__name__)


class LinkedInScraper:
    """Scrapes LinkedIn job postings based on search criteria"""

    def __init__(self, config):
        self.config = config
        self.driver = None
        self.wait = None

    def setup_driver(self):
        """Initialize Selenium WebDriver"""
        try:
            options = webdriver.ChromeOptions()

            if self.config.HEADLESS_MODE:
                options.add_argument('--headless')

            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            options.add_argument('--start-maximized')
            options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

            # Get ChromeDriver path and fix if needed
            import os
            import stat
            driver_path = ChromeDriverManager().install()

            # Fix the path if it points to wrong file
            if 'THIRD_PARTY_NOTICES' in driver_path or not driver_path.endswith('chromedriver'):
                # Find the actual chromedriver binary
                driver_dir = os.path.dirname(driver_path)
                if 'chromedriver-mac-arm64' in os.listdir(driver_dir):
                    driver_dir = os.path.join(driver_dir, 'chromedriver-mac-arm64')
                for file in os.listdir(driver_dir):
                    if file == 'chromedriver':
                        driver_path = os.path.join(driver_dir, file)
                        break

            # Ensure chromedriver is executable
            if os.path.exists(driver_path):
                os.chmod(driver_path, os.stat(driver_path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

            service = Service(driver_path)
            self.driver = webdriver.Chrome(service=service, options=options)
            self.wait = WebDriverWait(self.driver, self.config.IMPLICIT_WAIT)

            logger.info("WebDriver initialized successfully")
        except Exception as e:
            logger.error(f"Error setting up WebDriver: {e}")
            raise

    def random_delay(self, min_delay=None, max_delay=None):
        """Add random delay to mimic human behavior"""
        min_d = min_delay or self.config.MIN_DELAY_BETWEEN_ACTIONS
        max_d = max_delay or self.config.MAX_DELAY_BETWEEN_ACTIONS
        delay = random.uniform(min_d, max_d)
        time.sleep(delay)

    def login(self):
        """Login to LinkedIn"""
        try:
            logger.info("Attempting to login to LinkedIn...")
            self.driver.get("https://www.linkedin.com/login")
            self.random_delay()

            # Enter email
            email_field = self.wait.until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            email_field.send_keys(self.config.LINKEDIN_EMAIL)
            self.random_delay(1, 2)

            # Enter password
            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(self.config.LINKEDIN_PASSWORD)
            self.random_delay(1, 2)

            # Click login button
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_button.click()

            # Wait for redirect to feed or handle 2FA
            self.random_delay(5, 7)

            # Check if login was successful
            if "feed" in self.driver.current_url or "mynetwork" in self.driver.current_url:
                logger.info("Successfully logged into LinkedIn")
                return True
            else:
                logger.warning("Login may require verification. Please check the browser.")
                # Give time for manual verification if needed
                time.sleep(30)
                return True

        except Exception as e:
            logger.error(f"Error during LinkedIn login: {e}")
            return False

    def build_search_url(self, keyword, location=None):
        """Build LinkedIn job search URL with filters"""
        base_url = "https://www.linkedin.com/jobs/search/?"

        params = []
        params.append(f"keywords={quote(keyword)}")

        if location:
            params.append(f"location={quote(location)}")

        # Add Easy Apply filter
        if self.config.EASY_APPLY_ONLY:
            params.append("f_AL=true")

        # Add date posted filter
        date_mapping = {
            "Past 24 hours": "r86400",
            "Past Week": "r604800",
            "Past Month": "r2592000"
        }
        if self.config.DATE_POSTED in date_mapping:
            params.append(f"f_TPR={date_mapping[self.config.DATE_POSTED]}")

        # Add remote filter
        if self.config.REMOTE_FILTER:
            remote_mapping = {
                "On-site": "1",
                "Remote": "2",
                "Hybrid": "3"
            }
            if self.config.REMOTE_FILTER in remote_mapping:
                params.append(f"f_WT={remote_mapping[self.config.REMOTE_FILTER]}")

        return base_url + "&".join(params)

    def search_jobs(self, keyword):
        """Search for jobs with given keyword"""
        try:
            search_url = self.build_search_url(keyword, self.config.LOCATION)
            logger.info(f"Searching jobs for keyword: {keyword}")
            logger.debug(f"Search URL: {search_url}")

            self.driver.get(search_url)
            self.random_delay(3, 5)

            # Scroll to load more jobs
            self.scroll_job_list()

            return True
        except Exception as e:
            logger.error(f"Error searching jobs: {e}")
            return False

    def scroll_job_list(self, scrolls=3):
        """Scroll through job listings to load more results"""
        try:
            # Try multiple possible selectors for the job list container
            job_list_container = None
            selectors = [
                (By.CSS_SELECTOR, "div.scaffold-layout__list"),
                (By.CSS_SELECTOR, "div.jobs-search-results-list"),
                (By.CSS_SELECTOR, "ul[class*='jobs-search']"),
            ]

            for by, selector in selectors:
                try:
                    job_list_container = self.driver.find_element(by, selector)
                    logger.debug(f"Found job list container with: {selector}")
                    break
                except:
                    continue

            if not job_list_container:
                logger.warning("Could not find job list container, scrolling window instead")
                # Scroll the whole page instead
                for i in range(scrolls):
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    self.random_delay(2, 3)
                    logger.debug(f"Scrolled window {i+1}/{scrolls}")
                return

            for i in range(scrolls):
                self.driver.execute_script(
                    "arguments[0].scrollTo(0, arguments[0].scrollHeight);",
                    job_list_container
                )
                self.random_delay(2, 3)
                logger.debug(f"Scrolled job list {i+1}/{scrolls}")
        except Exception as e:
            logger.warning(f"Error scrolling job list: {e}")

    def get_job_cards(self):
        """Extract job card elements from the page"""
        try:
            # Try multiple selectors - use the one that finds the most cards
            job_cards = []
            selectors = [
                "li[data-occludable-job-id]",  # 25 cards found in debug
                "li.scaffold-layout__list-item",  # 25 cards found in debug
                "div.job-card-container",  # 7 cards found in debug
            ]

            for selector in selectors:
                try:
                    cards = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if len(cards) > len(job_cards):
                        job_cards = cards
                        logger.debug(f"Found {len(cards)} job cards with: {selector}")
                except Exception as e:
                    logger.debug(f"Selector {selector} failed: {e}")
                    continue

            logger.info(f"Found {len(job_cards)} job cards on page")
            return job_cards
        except Exception as e:
            logger.error(f"Error getting job cards: {e}")
            return []

    def extract_job_details(self, job_card):
        """Extract details from a job card"""
        try:
            job_details = {}

            # Click on job card to load details
            job_card.click()
            self.random_delay(2, 3)

            # Extract job ID from the card
            try:
                job_id = job_card.get_attribute("data-occludable-job-id")
                if not job_id:
                    # Try alternative method
                    job_link = job_card.find_element(By.CSS_SELECTOR, "a.job-card-list__title")
                    job_url = job_link.get_attribute("href")
                    job_id = job_url.split("/")[-2] if job_url else None
                job_details['job_id'] = job_id
            except:
                logger.warning("Could not extract job ID")
                job_details['job_id'] = None

            # Extract job title - try multiple selectors
            try:
                title_selectors = [
                    "a.job-card-list__title",
                    "a[class*='job-card']",
                    "h3.base-search-card__title",
                    "a.base-card__full-link span[aria-hidden='true']",
                ]
                for selector in title_selectors:
                    try:
                        title_elem = job_card.find_element(By.CSS_SELECTOR, selector)
                        job_details['title'] = title_elem.text.strip()
                        if job_details['title']:
                            break
                    except:
                        continue
                if not job_details.get('title'):
                    job_details['title'] = "Unknown Title"
            except:
                job_details['title'] = "Unknown Title"

            # Extract company name - try multiple selectors
            try:
                company_selectors = [
                    "span.job-card-container__primary-description",
                    "h4.base-search-card__subtitle",
                    "a.hidden-nested-link",
                    "span[class*='company']",
                ]
                for selector in company_selectors:
                    try:
                        company_elem = job_card.find_element(By.CSS_SELECTOR, selector)
                        job_details['company'] = company_elem.text.strip()
                        if job_details['company']:
                            break
                    except:
                        continue
                if not job_details.get('company'):
                    job_details['company'] = "Unknown Company"
            except:
                job_details['company'] = "Unknown Company"

            # Extract location - try multiple selectors
            try:
                location_selectors = [
                    "li.job-card-container__metadata-item",
                    "span.job-search-card__location",
                    "div.base-search-card__metadata span",
                ]
                for selector in location_selectors:
                    try:
                        location_elem = job_card.find_element(By.CSS_SELECTOR, selector)
                        job_details['location'] = location_elem.text.strip()
                        if job_details['location']:
                            break
                    except:
                        continue
                if not job_details.get('location'):
                    job_details['location'] = "Unknown Location"
            except:
                job_details['location'] = "Unknown Location"

            # Get job URL - try multiple selectors
            try:
                url_selectors = [
                    "a.job-card-list__title",
                    "a.base-card__full-link",
                    "a[href*='/jobs/view/']",
                ]
                for selector in url_selectors:
                    try:
                        job_link = job_card.find_element(By.CSS_SELECTOR, selector)
                        job_details['url'] = job_link.get_attribute("href")
                        if job_details['url']:
                            break
                    except:
                        continue
                if not job_details.get('url'):
                    job_details['url'] = None
            except:
                job_details['url'] = None

            # Check for Easy Apply button - try multiple selectors
            try:
                easy_apply_selectors = [
                    "button.jobs-apply-button",
                    "button[aria-label*='Easy Apply']",
                    "button[class*='jobs-apply']",
                ]
                job_details['easy_apply'] = False
                for selector in easy_apply_selectors:
                    try:
                        easy_apply_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if easy_apply_btn and easy_apply_btn.is_displayed():
                            job_details['easy_apply'] = True
                            break
                    except:
                        continue
            except:
                job_details['easy_apply'] = False

            # Extract job description from details panel - try multiple selectors
            try:
                description_selectors = [
                    "div.jobs-description-content__text",
                    "div.jobs-description__content",
                    "div[class*='jobs-description']",
                    "div.job-details",
                ]
                for selector in description_selectors:
                    try:
                        description_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                        job_details['description'] = description_elem.text.strip()
                        if job_details['description']:
                            break
                    except:
                        continue
                if not job_details.get('description'):
                    job_details['description'] = ""
            except:
                job_details['description'] = ""

            logger.debug(f"Extracted details for job: {job_details['title']} at {job_details['company']}")
            return job_details

        except Exception as e:
            logger.error(f"Error extracting job details: {e}")
            return None

    def check_keywords(self, job_details):
        """Check if job matches include/exclude keywords"""
        text_to_check = f"{job_details.get('title', '')} {job_details.get('description', '')}".lower()

        # Check exclude keywords
        for keyword in self.config.EXCLUDE_KEYWORDS:
            if keyword.lower() in text_to_check:
                logger.info(f"Job excluded due to keyword: {keyword}")
                return False, []

        # Check include keywords
        matched_keywords = []
        for keyword in self.config.INCLUDE_KEYWORDS:
            if keyword.lower() in text_to_check:
                matched_keywords.append(keyword)

        return True, matched_keywords

    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            logger.info("Browser closed")
