"""
LinkedIn Auto Apply Module
Handles the automatic job application process
"""
import time
import logging
import os
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

logger = logging.getLogger(__name__)


class LinkedInAutoApply:
    """Handles automated job applications on LinkedIn"""

    def __init__(self, driver, wait, config):
        self.driver = driver
        self.wait = wait
        self.config = config

    def random_delay(self, min_delay=None, max_delay=None):
        """Add random delay to mimic human behavior"""
        import random
        min_d = min_delay or self.config.MIN_DELAY_BETWEEN_ACTIONS
        max_d = max_delay or self.config.MAX_DELAY_BETWEEN_ACTIONS
        delay = random.uniform(min_d, max_d)
        time.sleep(delay)

    def click_easy_apply(self):
        """Click the Easy Apply button"""
        try:
            easy_apply_button = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button.jobs-apply-button"))
            )
            easy_apply_button.click()
            logger.info("Clicked Easy Apply button")
            self.random_delay(2, 3)
            return True
        except TimeoutException:
            logger.warning("Easy Apply button not found or not clickable")
            return False
        except Exception as e:
            logger.error(f"Error clicking Easy Apply button: {e}")
            return False

    def upload_resume(self):
        """Upload resume if prompted"""
        try:
            # Check if resume upload is needed
            upload_input = self.driver.find_elements(By.CSS_SELECTOR, "input[type='file']")

            if upload_input:
                if not os.path.exists(self.config.RESUME_PATH):
                    logger.error(f"Resume file not found at: {self.config.RESUME_PATH}")
                    return False

                upload_input[0].send_keys(self.config.RESUME_PATH)
                logger.info("Resume uploaded successfully")
                self.random_delay(2, 3)
                return True
            else:
                logger.debug("No resume upload required")
                return True

        except Exception as e:
            logger.error(f"Error uploading resume: {e}")
            return False

    def fill_text_field(self, field_element, value):
        """Fill a text input field"""
        try:
            field_element.clear()
            field_element.send_keys(value)
            self.random_delay(0.5, 1)
            return True
        except Exception as e:
            logger.error(f"Error filling text field: {e}")
            return False

    def handle_application_form(self):
        """Handle the multi-step application form"""
        try:
            max_pages = 10  # Maximum number of form pages to handle
            current_page = 0

            while current_page < max_pages:
                current_page += 1
                logger.info(f"Processing application form page {current_page}")

                # Check if there's a "Next" button or "Review" button
                try:
                    # Look for Next button
                    next_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Continue to next step']")
                    if next_button:
                        # Try to fill form fields on this page first
                        self.fill_form_fields()
                        self.random_delay(1, 2)

                        # Click next
                        next_button.click()
                        logger.debug("Clicked Next button")
                        self.random_delay(2, 3)
                        continue
                except NoSuchElementException:
                    pass

                # Look for Review button
                try:
                    review_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Review your application']")
                    if review_button:
                        # Fill any remaining fields
                        self.fill_form_fields()
                        self.random_delay(1, 2)

                        # Click review
                        review_button.click()
                        logger.debug("Clicked Review button")
                        self.random_delay(2, 3)

                        # Now look for Submit button
                        return self.submit_application()
                except NoSuchElementException:
                    pass

                # Look for Submit button directly
                try:
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Submit application']")
                    if submit_button:
                        return self.submit_application()
                except NoSuchElementException:
                    pass

                # If we can't find any navigation buttons, break
                logger.warning("No navigation buttons found, breaking loop")
                break

            logger.warning("Reached maximum form pages or couldn't complete application")
            return False

        except Exception as e:
            logger.error(f"Error handling application form: {e}")
            return False

    def fill_form_fields(self):
        """Fill out form fields with default values"""
        try:
            # Find all text inputs
            text_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='text']")

            for input_field in text_inputs:
                try:
                    # Get field label or name
                    field_label = ""
                    field_id = input_field.get_attribute("id")

                    # Try to find associated label
                    if field_id:
                        try:
                            label = self.driver.find_element(By.CSS_SELECTOR, f"label[for='{field_id}']")
                            field_label = label.text.lower()
                        except:
                            pass

                    # Skip if field is already filled
                    if input_field.get_attribute("value"):
                        continue

                    # Fill based on field type
                    if "phone" in field_label or "mobile" in field_label:
                        self.fill_text_field(input_field, "555-0100")
                    elif "email" in field_label:
                        self.fill_text_field(input_field, self.config.LINKEDIN_EMAIL)
                    elif "linkedin" in field_label or "profile" in field_label:
                        self.fill_text_field(input_field, "https://linkedin.com/in/yourprofile")
                    elif "years" in field_label or "experience" in field_label:
                        self.fill_text_field(input_field, "3")
                    else:
                        # Generic text field - leave empty or fill with placeholder
                        logger.debug(f"Skipping unknown field: {field_label}")

                except Exception as e:
                    logger.debug(f"Error filling individual field: {e}")
                    continue

            # Handle text areas
            text_areas = self.driver.find_elements(By.CSS_SELECTOR, "textarea")
            for textarea in text_areas:
                if not textarea.get_attribute("value") and not self.config.SKIP_COVER_LETTER:
                    # You can add a default cover letter here
                    logger.debug("Found textarea, but skipping (cover letter)")

            # Handle dropdowns
            dropdowns = self.driver.find_elements(By.CSS_SELECTOR, "select")
            for dropdown in dropdowns:
                try:
                    # Select first non-empty option
                    from selenium.webdriver.support.ui import Select
                    select = Select(dropdown)
                    if len(select.options) > 1:
                        select.select_by_index(1)
                        self.random_delay(0.5, 1)
                except Exception as e:
                    logger.debug(f"Error handling dropdown: {e}")

            logger.debug("Filled form fields")
            return True

        except Exception as e:
            logger.error(f"Error filling form fields: {e}")
            return False

    def submit_application(self):
        """Submit the application"""
        try:
            if not self.config.AUTO_SUBMIT:
                logger.warning("AUTO_SUBMIT is disabled. Application ready but not submitted.")
                logger.warning("Please review and submit manually, or enable AUTO_SUBMIT in config.py")

                # Close the application modal
                try:
                    close_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Dismiss']")
                    close_button.click()
                    self.random_delay(1, 2)
                except:
                    pass

                return "pending_review"

            # Find and click submit button
            submit_button = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label='Submit application']"))
            )
            submit_button.click()
            logger.info("Application submitted successfully!")
            self.random_delay(3, 5)

            # Close confirmation modal if it appears
            try:
                done_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Dismiss']")
                done_button.click()
                self.random_delay(1, 2)
            except:
                pass

            return True

        except TimeoutException:
            logger.error("Submit button not found")
            return False
        except Exception as e:
            logger.error(f"Error submitting application: {e}")
            return False

    def apply_to_job(self):
        """Complete the full application process"""
        try:
            logger.info("Starting application process...")

            # Step 1: Click Easy Apply button
            if not self.click_easy_apply():
                return False

            # Step 2: Upload resume if needed
            if not self.upload_resume():
                logger.warning("Resume upload failed, but continuing...")

            # Step 3: Handle multi-step form
            result = self.handle_application_form()

            if result == "pending_review":
                logger.info("Application prepared but not submitted (review required)")
                return "pending_review"
            elif result:
                logger.info("Application completed successfully!")
                return True
            else:
                logger.warning("Application process incomplete")
                return False

        except Exception as e:
            logger.error(f"Error in apply_to_job: {e}")
            return False

    def close_application_modal(self):
        """Close the application modal if open"""
        try:
            # Try multiple selectors for close button
            close_selectors = [
                "button[aria-label='Dismiss']",
                "button.artdeco-modal__dismiss",
                "button[data-test-modal-close-btn]"
            ]

            for selector in close_selectors:
                try:
                    close_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    close_button.click()
                    logger.debug("Closed application modal")
                    self.random_delay(1, 2)
                    return True
                except:
                    continue

            return False
        except Exception as e:
            logger.debug(f"Error closing modal: {e}")
            return False
