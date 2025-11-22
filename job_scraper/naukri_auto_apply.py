"""
Naukri.com Auto-Apply Module
Handles the application process including questionnaire filling
"""
import time
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from pathlib import Path

logger = logging.getLogger(__name__)


class NaukriAutoApply:
    """Handles automated job application on Naukri.com"""

    def __init__(self, driver, wait, config, questionnaire_manager):
        self.driver = driver
        self.wait = wait
        self.config = config
        self.questionnaire_mgr = questionnaire_manager
        self.trial_mode = config.TRIAL_MODE

    def apply_to_job(self):
        """
        Main method to apply to a job
        Returns: True if successful, False if failed, 'needs_manual' if requires manual intervention
        """
        try:
            logger.info("Starting job application process...")

            # Find and click "Apply" button
            if not self.click_apply_button():
                logger.warning("Could not find or click Apply button")
                return False

            time.sleep(2)

            # Check if application form appeared
            if self.check_already_applied():
                logger.info("Already applied to this job")
                return False

            # Handle application form
            if self.trial_mode:
                logger.info("TRIAL MODE: Manual application - please fill the form...")
                result = self.handle_trial_mode_application()
                return result
            else:
                logger.info("AUTO MODE: Attempting automated application...")
                result = self.handle_auto_application()
                return result

        except Exception as e:
            logger.error(f"Error during application: {e}", exc_info=True)
            return False

    def click_apply_button(self):
        """Find and click the Apply button on job details page"""
        try:
            # Try multiple selectors for Apply button
            apply_selectors = [
                (By.ID, "apply-button"),
                (By.XPATH, "//button[contains(text(), 'Apply')]"),
                (By.XPATH, "//a[contains(@class, 'apply-button')]"),
                (By.CLASS_NAME, "apply-button"),
                (By.XPATH, "//div[@class='apply-button-container']//button"),
            ]

            for selector_type, selector_value in apply_selectors:
                try:
                    apply_button = self.wait.until(
                        EC.element_to_be_clickable((selector_type, selector_value))
                    )
                    logger.info("Found Apply button, clicking...")
                    apply_button.click()
                    return True
                except TimeoutException:
                    continue

            logger.warning("Apply button not found with any selector")
            return False

        except Exception as e:
            logger.error(f"Error clicking apply button: {e}", exc_info=True)
            return False

    def check_already_applied(self):
        """Check if already applied to this job"""
        try:
            # Look for "Already Applied" message
            already_applied_indicators = [
                "already applied",
                "you have already applied",
                "application submitted",
            ]

            page_text = self.driver.page_source.lower()
            for indicator in already_applied_indicators:
                if indicator in page_text:
                    return True

            return False

        except Exception as e:
            logger.error(f"Error checking already applied status: {e}", exc_info=True)
            return False

    def handle_trial_mode_application(self):
        """Handle application in trial mode - user fills form manually while bot learns"""
        try:
            logger.info("\n" + "="*80)
            logger.info("TRIAL MODE ACTIVE - Manual Application Required")
            logger.info("="*80)
            logger.info("Please complete the application form manually.")
            logger.info("The bot will observe and learn your answers for future applications.")
            logger.info("="*80 + "\n")

            # Wait for user to complete the form
            input("Press Enter when you've completed filling the form (DO NOT submit yet)...")

            # Capture questionnaire answers
            logger.info("Capturing your answers to learn from...")
            self.capture_form_answers()

            # Ask user if they want to submit
            submit_choice = input("\nDo you want to submit this application? (yes/no): ").strip().lower()

            if submit_choice == 'yes':
                logger.info("Submitting application...")
                if self.click_submit_button():
                    logger.info("✓ Application submitted successfully!")
                    return True
                else:
                    logger.warning("Could not find submit button. Please submit manually.")
                    input("Press Enter after submitting manually...")
                    return True
            else:
                logger.info("Application not submitted (as per user choice)")
                return 'skipped'

        except Exception as e:
            logger.error(f"Error in trial mode application: {e}", exc_info=True)
            return False

    def handle_auto_application(self):
        """Handle automated application using learned answers"""
        try:
            # Upload resume if needed
            if not self.upload_resume():
                logger.warning("Resume upload failed or not required")

            # Fill application form
            if not self.fill_application_form():
                logger.warning("Failed to fill application form completely")
                return 'needs_manual'

            # Handle questionnaire
            if not self.fill_questionnaire():
                logger.warning("Failed to fill questionnaire completely")
                return 'needs_manual'

            # Submit application if AUTO_SUBMIT is enabled
            if self.config.AUTO_SUBMIT:
                if self.click_submit_button():
                    logger.info("✓ Application submitted successfully!")
                    return True
                else:
                    logger.warning("Could not submit application automatically")
                    return 'needs_manual'
            else:
                logger.info("Application form filled but not submitted (AUTO_SUBMIT=False)")
                return 'needs_manual'

        except Exception as e:
            logger.error(f"Error in auto application: {e}", exc_info=True)
            return False

    def upload_resume(self):
        """Upload resume to application"""
        try:
            # Look for resume upload input
            upload_selectors = [
                (By.ID, "attachCV"),
                (By.NAME, "resume"),
                (By.XPATH, "//input[@type='file']"),
            ]

            for selector_type, selector_value in upload_selectors:
                try:
                    upload_input = self.driver.find_element(selector_type, selector_value)
                    logger.info("Found resume upload field...")

                    # Check if resume file exists
                    resume_path = Path(self.config.RESUME_PATH)
                    if not resume_path.exists():
                        logger.error(f"Resume file not found at: {self.config.RESUME_PATH}")
                        return False

                    # Upload resume
                    upload_input.send_keys(str(resume_path.absolute()))
                    logger.info("Resume uploaded successfully")
                    time.sleep(2)
                    return True

                except NoSuchElementException:
                    continue

            logger.debug("No resume upload field found (may not be required)")
            return True

        except Exception as e:
            logger.error(f"Error uploading resume: {e}", exc_info=True)
            return False

    def fill_application_form(self):
        """Fill basic application form fields"""
        try:
            logger.info("Filling application form...")

            # Get all input fields
            input_fields = self.driver.find_elements(By.TAG_NAME, "input")
            textarea_fields = self.driver.find_elements(By.TAG_NAME, "textarea")
            all_fields = input_fields + textarea_fields

            for field in all_fields:
                try:
                    field_type = field.get_attribute("type")
                    field_name = field.get_attribute("name") or ""
                    field_id = field.get_attribute("id") or ""
                    field_placeholder = field.get_attribute("placeholder") or ""

                    # Skip hidden, submit, button fields
                    if field_type in ["hidden", "submit", "button", "file"]:
                        continue

                    # Identify and fill field
                    self.smart_fill_field(field, field_type, field_name, field_id, field_placeholder)

                except Exception as e:
                    logger.debug(f"Could not process field: {e}")
                    continue

            logger.info("Basic form fields filled")
            return True

        except Exception as e:
            logger.error(f"Error filling application form: {e}", exc_info=True)
            return False

    def smart_fill_field(self, field, field_type, field_name, field_id, field_placeholder):
        """Intelligently fill a form field based on its attributes"""
        try:
            # Determine what this field is for
            field_identifier = (field_name + " " + field_id + " " + field_placeholder).lower()

            # Get config data
            personal_info = self.config.PERSONAL_INFO if hasattr(self.config, 'PERSONAL_INFO') else {}

            value_to_fill = None

            # Match field to appropriate data
            if "name" in field_identifier and "company" not in field_identifier:
                value_to_fill = personal_info.get('full_name')
            elif "email" in field_identifier:
                value_to_fill = personal_info.get('email')
            elif "phone" in field_identifier or "mobile" in field_identifier:
                value_to_fill = personal_info.get('phone')
            elif "location" in field_identifier or "city" in field_identifier:
                value_to_fill = personal_info.get('current_location')
            elif "current company" in field_identifier or "current employer" in field_identifier:
                value_to_fill = personal_info.get('current_company')
            elif "designation" in field_identifier or "current role" in field_identifier:
                value_to_fill = personal_info.get('current_designation')
            elif "notice period" in field_identifier:
                value_to_fill = str(personal_info.get('notice_period_days', ''))

            # Fill the field if we have a value
            if value_to_fill and not field.get_attribute('value'):
                field.clear()
                field.send_keys(str(value_to_fill))
                logger.debug(f"Filled field '{field_identifier[:30]}...' with value")

        except Exception as e:
            logger.debug(f"Could not fill field: {e}")

    def fill_questionnaire(self):
        """Fill questionnaire using learned answers"""
        try:
            logger.info("Looking for questionnaire questions...")

            # Find all question containers
            question_elements = self.find_questionnaire_questions()

            if not question_elements:
                logger.info("No questionnaire questions found")
                return True

            logger.info(f"Found {len(question_elements)} questionnaire questions")

            for idx, question_elem in enumerate(question_elements):
                try:
                    self.answer_question(question_elem, idx + 1)
                except Exception as e:
                    logger.warning(f"Could not answer question {idx + 1}: {e}")
                    continue

            return True

        except Exception as e:
            logger.error(f"Error filling questionnaire: {e}", exc_info=True)
            return False

    def find_questionnaire_questions(self):
        """Find all questionnaire question elements"""
        # Try multiple selectors for question containers
        question_selectors = [
            (By.CLASS_NAME, "question-container"),
            (By.CLASS_NAME, "form-question"),
            (By.XPATH, "//div[contains(@class, 'question')]"),
        ]

        for selector_type, selector_value in question_selectors:
            try:
                questions = self.driver.find_elements(selector_type, selector_value)
                if questions:
                    return questions
            except NoSuchElementException:
                continue

        return []

    def answer_question(self, question_elem, question_num):
        """Answer a single questionnaire question"""
        try:
            # Extract question text
            question_text = question_elem.text.strip()
            logger.info(f"Question {question_num}: {question_text[:80]}...")

            # Determine question type and find answer
            input_field = question_elem.find_element(By.TAG_NAME, "input")
            input_type = input_field.get_attribute("type")

            # Get suggested answer
            answer = self.questionnaire_mgr.get_suggested_answer(
                question_text, input_type, self.config
            )

            if answer:
                # Fill based on input type
                if input_type == "text" or input_type == "number":
                    input_field.clear()
                    input_field.send_keys(str(answer))
                    logger.info(f"  → Answered with: {answer}")
                elif input_type == "radio" or input_type == "checkbox":
                    # Handle radio/checkbox based on answer
                    if str(answer).lower() in ['yes', 'true', '1']:
                        input_field.click()
                        logger.info(f"  → Selected: Yes")
                else:
                    logger.debug(f"  → Unknown input type: {input_type}")
            else:
                logger.warning(f"  → No learned answer available")

        except Exception as e:
            logger.debug(f"Error answering question: {e}")

    def capture_form_answers(self):
        """Capture answers from filled form to learn (trial mode)"""
        try:
            logger.info("Capturing form answers for learning...")

            # Get all filled input fields
            input_fields = self.driver.find_elements(By.TAG_NAME, "input")
            textarea_fields = self.driver.find_elements(By.TAG_NAME, "textarea")
            all_fields = input_fields + textarea_fields

            learned_count = 0

            for field in all_fields:
                try:
                    field_type = field.get_attribute("type")
                    field_value = field.get_attribute("value") or field.text

                    # Skip empty fields
                    if not field_value or field_type in ["hidden", "submit", "button", "file"]:
                        continue

                    # Try to find associated label/question
                    field_id = field.get_attribute("id")
                    question_text = self.find_field_label(field, field_id)

                    if question_text:
                        # Learn this answer
                        self.questionnaire_mgr.learn_answer(
                            question_text=question_text,
                            answer=field_value,
                            question_type=field_type,
                            field_label=field_id
                        )
                        learned_count += 1
                        logger.debug(f"Learned: {question_text[:50]}... = {field_value[:30]}...")

                except Exception as e:
                    logger.debug(f"Could not capture field: {e}")
                    continue

            logger.info(f"✓ Learned {learned_count} new answer patterns")

        except Exception as e:
            logger.error(f"Error capturing form answers: {e}", exc_info=True)

    def find_field_label(self, field, field_id):
        """Find the label/question text for a form field"""
        try:
            # Try to find label by 'for' attribute
            if field_id:
                try:
                    label = self.driver.find_element(By.XPATH, f"//label[@for='{field_id}']")
                    return label.text.strip()
                except NoSuchElementException:
                    pass

            # Try to find parent container with question text
            parent = field.find_element(By.XPATH, "./..")
            parent_text = parent.text.strip()

            # Try grandparent if parent text is empty
            if not parent_text:
                grandparent = parent.find_element(By.XPATH, "./..")
                parent_text = grandparent.text.strip()

            return parent_text if parent_text else None

        except Exception:
            return None

    def click_submit_button(self):
        """Find and click the submit button"""
        try:
            # Try multiple selectors for submit button
            submit_selectors = [
                (By.XPATH, "//button[@type='submit']"),
                (By.XPATH, "//button[contains(text(), 'Submit')]"),
                (By.XPATH, "//button[contains(text(), 'Apply')]"),
                (By.XPATH, "//input[@type='submit']"),
                (By.ID, "submit-button"),
            ]

            for selector_type, selector_value in submit_selectors:
                try:
                    submit_button = self.wait.until(
                        EC.element_to_be_clickable((selector_type, selector_value))
                    )
                    logger.info("Found Submit button, clicking...")
                    submit_button.click()
                    time.sleep(3)
                    return True
                except TimeoutException:
                    continue

            logger.warning("Submit button not found")
            return False

        except Exception as e:
            logger.error(f"Error clicking submit button: {e}", exc_info=True)
            return False
