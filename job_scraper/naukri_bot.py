"""
Main Naukri.com Auto Apply Bot
Coordinates scraping and application processes with learning capabilities
"""
import logging
import sys
import time
from pathlib import Path

# Import modules
import naukri_config as config
from database import JobDatabase
from naukri_scraper import NaukriScraper
from naukri_auto_apply import NaukriAutoApply
from naukri_questionnaire import QuestionnaireManager


def setup_logging():
    """Setup logging configuration"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    log_level = getattr(logging, config.LOG_LEVEL.upper(), logging.INFO)

    # Create logs directory if it doesn't exist
    log_path = Path(config.LOG_FILE)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Configure logging to both file and console
    logging.basicConfig(
        level=log_level,
        format=log_format,
        handlers=[
            logging.FileHandler(config.LOG_FILE),
            logging.StreamHandler(sys.stdout)
        ]
    )

    logger = logging.getLogger(__name__)
    logger.info("="*80)
    logger.info("Naukri.com Auto Apply Bot Started")
    if config.TRIAL_MODE:
        logger.info("MODE: TRIAL (Learning) - Manual applications required")
    else:
        logger.info("MODE: AUTO - Automated applications enabled")
    logger.info("="*80)
    return logger


def validate_config():
    """Validate configuration before running"""
    errors = []

    # Check credentials
    if config.NAUKRI_EMAIL == "your_email@example.com":
        errors.append("Naukri email not configured in naukri_config.py")

    if config.NAUKRI_PASSWORD == "your_password":
        errors.append("Naukri password not configured in naukri_config.py")

    # Check resume path
    if config.RESUME_PATH == "/path/to/your/resume.pdf":
        errors.append("Resume path not configured in naukri_config.py")
    elif not Path(config.RESUME_PATH).exists():
        errors.append(f"Resume file not found at: {config.RESUME_PATH}")

    # Check keywords
    if not config.SEARCH_KEYWORDS:
        errors.append("No search keywords configured")

    # Check personal info for auto mode
    if not config.TRIAL_MODE and hasattr(config, 'PERSONAL_INFO'):
        if config.PERSONAL_INFO['full_name'] == "Your Full Name":
            errors.append("Personal information not configured (required for auto mode)")

    return errors


def print_welcome_message(logger):
    """Print welcome message and instructions"""
    logger.info("\n" + "="*80)
    logger.info("NAUKRI.COM JOB APPLICATION BOT")
    logger.info("="*80)

    if config.TRIAL_MODE:
        logger.info("\n🎓 TRIAL MODE ACTIVE")
        logger.info("-" * 80)
        logger.info("In this mode, the bot will:")
        logger.info("  1. Search for jobs based on your keywords")
        logger.info("  2. Filter jobs based on your criteria")
        logger.info("  3. Open job applications for you")
        logger.info("  4. WAIT for you to manually fill the forms")
        logger.info("  5. LEARN from your answers for future automation")
        logger.info("")
        logger.info(f"Target: {config.TRIAL_APPLICATIONS} trial applications")
        logger.info("-" * 80)
    else:
        logger.info("\n🤖 AUTO MODE ACTIVE")
        logger.info("-" * 80)
        logger.info("The bot will automatically:")
        logger.info("  1. Search for jobs")
        logger.info("  2. Filter based on criteria")
        logger.info("  3. Fill application forms using learned answers")
        logger.info("  4. Submit applications (if AUTO_SUBMIT=True)")
        logger.info("")
        logger.info(f"Max applications: {config.MAX_APPLICATIONS_PER_RUN}")
        logger.info("-" * 80)

    logger.info("")


def run_bot():
    """Main bot execution function"""
    logger = setup_logging()

    # Print welcome message
    print_welcome_message(logger)

    # Validate configuration
    logger.info("Validating configuration...")
    config_errors = validate_config()
    if config_errors:
        logger.error("Configuration errors found:")
        for error in config_errors:
            logger.error(f"  ✗ {error}")
        logger.error("\nPlease update naukri_config.py and try again")
        return

    logger.info("✓ Configuration validated successfully\n")

    # Initialize database
    logger.info("Initializing database...")
    # Use separate database for Naukri jobs
    naukri_db_file = config.DATABASE_FILE.replace("applied_jobs.db", "naukri_applied_jobs.db")
    db = JobDatabase(naukri_db_file)

    # Print current stats
    stats = db.get_application_stats(days=7)
    logger.info(f"Applications in last 7 days: {stats['total']} (Successful: {stats['successful']}, Failed: {stats['failed']})\n")

    # Initialize questionnaire manager
    logger.info("Initializing questionnaire learning system...")
    questionnaire_mgr = QuestionnaireManager(config.QUESTIONNAIRE_DB_FILE)
    q_stats = questionnaire_mgr.get_statistics()
    logger.info(f"Learned question patterns: {q_stats['total_patterns']}\n")

    # Initialize scraper
    logger.info("Setting up browser...")
    scraper = NaukriScraper(config)
    if not scraper.setup_driver():
        logger.error("Failed to setup WebDriver")
        return

    # Login to Naukri
    if not scraper.login():
        logger.error("Failed to login to Naukri.com")
        scraper.close()
        return

    # Initialize auto-apply handler
    auto_apply = NaukriAutoApply(scraper.driver, scraper.wait, config, questionnaire_mgr)

    # Track applications in this session
    applications_count = 0
    successful_applications = 0
    failed_applications = 0
    skipped_applications = 0

    # Set limit based on mode
    max_applications = config.TRIAL_APPLICATIONS if config.TRIAL_MODE else config.MAX_APPLICATIONS_PER_RUN

    try:
        # Iterate through search keywords
        for keyword in config.SEARCH_KEYWORDS:
            logger.info(f"\n{'='*80}")
            logger.info(f"🔍 Searching for jobs with keyword: '{keyword}'")
            logger.info(f"{'='*80}\n")

            # Search for jobs
            if not scraper.search_jobs(keyword):
                logger.warning(f"Failed to search for keyword: {keyword}")
                continue

            # Get job cards
            job_cards = scraper.get_job_cards()
            logger.info(f"Found {len(job_cards)} job listings\n")

            # Process each job
            for idx, job_card in enumerate(job_cards):
                # Check if we've reached the application limit
                if applications_count >= max_applications:
                    logger.info(f"\n✓ Reached application limit ({max_applications})")
                    break

                try:
                    logger.info(f"\n--- Processing job {idx + 1}/{len(job_cards)} ---")

                    # Extract job details
                    job_details = scraper.extract_job_details(job_card)

                    if not job_details or not job_details.get('job_id'):
                        logger.warning("Could not extract job details, skipping...")
                        continue

                    logger.info(f"📋 Job: {job_details['title']}")
                    logger.info(f"🏢 Company: {job_details['company']}")
                    logger.info(f"📍 Location: {job_details['location']}")
                    logger.info(f"💼 Experience: {job_details['experience']}")
                    logger.info(f"💰 Salary: {job_details['salary']}")

                    # Check if already applied
                    if db.has_applied(job_details['job_id']):
                        logger.info("⏭️  Already applied to this job, skipping...")
                        continue

                    # Check company filter
                    if config.AVOID_DUPLICATE_COMPANIES and db.has_applied_to_company(job_details['company']):
                        logger.info("⏭️  Already applied to this company, skipping...")
                        continue

                    # Check keywords
                    passes_filter, matched_keywords = scraper.check_keywords(job_details)
                    if not passes_filter:
                        logger.info("⏭️  Job filtered out by exclude keywords")
                        continue

                    if matched_keywords:
                        logger.info(f"✨ Matched keywords: {', '.join(matched_keywords)}")

                    # Click on job to open details
                    logger.info("\n🖱️  Opening job details...")
                    if not scraper.click_job_card(job_details['card_element']):
                        logger.warning("Could not open job details, skipping...")
                        continue

                    # Apply to job
                    logger.info("🚀 Starting application process...\n")
                    application_result = auto_apply.apply_to_job()

                    # Process result
                    if application_result == True:
                        # Application successful
                        logger.info("✅ Application submitted successfully!")
                        db.add_application(
                            job_details['job_id'],
                            job_details['title'],
                            job_details['company'],
                            job_details['location'],
                            job_details['url'],
                            keywords_matched=', '.join(matched_keywords),
                            status='applied'
                        )
                        applications_count += 1
                        successful_applications += 1

                    elif application_result == "needs_manual":
                        # Application prepared but needs review
                        logger.info("⚠️  Application prepared but requires manual review")
                        db.add_application(
                            job_details['job_id'],
                            job_details['title'],
                            job_details['company'],
                            job_details['location'],
                            job_details['url'],
                            keywords_matched=', '.join(matched_keywords),
                            status='pending_review'
                        )
                        applications_count += 1

                    elif application_result == "skipped":
                        # User chose not to submit in trial mode
                        logger.info("⏭️  Application skipped by user")
                        skipped_applications += 1

                    else:
                        # Application failed
                        logger.warning("❌ Application failed")
                        db.add_application(
                            job_details['job_id'],
                            job_details['title'],
                            job_details['company'],
                            job_details['location'],
                            job_details['url'],
                            keywords_matched=', '.join(matched_keywords),
                            status='failed'
                        )
                        failed_applications += 1

                    # Close job details tab and return to search results
                    scraper.close_current_tab()

                    # Delay between applications
                    if applications_count < max_applications:
                        logger.info(f"\n⏳ Waiting {config.DELAY_BETWEEN_APPLICATIONS} seconds before next application...\n")
                        time.sleep(config.DELAY_BETWEEN_APPLICATIONS)

                except KeyboardInterrupt:
                    raise  # Re-raise to be caught by outer try-except

                except Exception as e:
                    logger.error(f"❌ Error processing job: {e}", exc_info=True)
                    # Try to close any open tabs
                    scraper.close_current_tab()
                    continue

            # Check if we've reached the limit
            if applications_count >= max_applications:
                break

    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Bot stopped by user (Ctrl+C)")

    except Exception as e:
        logger.error(f"❌ Unexpected error in main loop: {e}", exc_info=True)

    finally:
        # Close browser
        logger.info("\n🔒 Closing browser...")
        scraper.close()

        # Print summary
        logger.info("\n" + "="*80)
        logger.info("📊 SESSION SUMMARY")
        logger.info("="*80)
        logger.info(f"Total applications attempted: {applications_count}")
        logger.info(f"✅ Successful applications: {successful_applications}")
        logger.info(f"❌ Failed applications: {failed_applications}")
        logger.info(f"⏭️  Skipped applications: {skipped_applications}")
        logger.info(f"⚠️  Pending review: {applications_count - successful_applications - failed_applications - skipped_applications}")
        logger.info("="*80)

        # Print questionnaire learning stats
        if config.TRIAL_MODE:
            logger.info("\n📚 LEARNING SUMMARY")
            logger.info("="*80)
            q_stats = questionnaire_mgr.get_statistics()
            logger.info(f"Total learned patterns: {q_stats['total_patterns']}")
            logger.info(f"Questions by type: {q_stats['by_type']}")
            logger.info("\nMost common questions:")
            for i, item in enumerate(q_stats['most_common'][:5], 1):
                logger.info(f"  {i}. {item['question'][:70]}... (seen {item['count']} times)")
            logger.info("="*80)
            logger.info(f"\n💡 Tip: After {config.TRIAL_APPLICATIONS} trial runs, set TRIAL_MODE=False in config to enable auto-apply")

        # Print overall stats
        overall_stats = db.get_application_stats(days=30)
        logger.info("\n📈 OVERALL STATS (Last 30 days):")
        logger.info(f"Total applications: {overall_stats['total']}")
        logger.info(f"✅ Successful: {overall_stats['successful']}")
        logger.info(f"❌ Failed: {overall_stats['failed']}")
        logger.info("="*80 + "\n")


if __name__ == "__main__":
    run_bot()
