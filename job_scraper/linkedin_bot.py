"""
Main LinkedIn Auto Apply Bot
Coordinates scraping and application processes
"""
import logging
import sys
import time
from pathlib import Path

# Import modules
import config
from database import JobDatabase
from linkedin_scraper import LinkedInScraper
from auto_apply import LinkedInAutoApply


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
    logger.info("LinkedIn Auto Apply Bot Started")
    logger.info("="*80)
    return logger


def validate_config():
    """Validate configuration before running"""
    errors = []

    # Check credentials
    if config.LINKEDIN_EMAIL == "your_email@example.com":
        errors.append("LinkedIn email not configured in config.py")

    if config.LINKEDIN_PASSWORD == "your_password":
        errors.append("LinkedIn password not configured in config.py")

    # Check resume path
    if config.RESUME_PATH == "/path/to/your/resume.pdf":
        errors.append("Resume path not configured in config.py")
    elif not Path(config.RESUME_PATH).exists():
        errors.append(f"Resume file not found at: {config.RESUME_PATH}")

    # Check keywords
    if not config.SEARCH_KEYWORDS:
        errors.append("No search keywords configured")

    return errors


def run_bot():
    """Main bot execution function"""
    logger = setup_logging()

    # Validate configuration
    logger.info("Validating configuration...")
    config_errors = validate_config()
    if config_errors:
        logger.error("Configuration errors found:")
        for error in config_errors:
            logger.error(f"  - {error}")
        logger.error("Please update config.py and try again")
        return

    logger.info("Configuration validated successfully")

    # Initialize database
    logger.info("Initializing database...")
    db = JobDatabase(config.DATABASE_FILE)

    # Print current stats
    stats = db.get_application_stats(days=7)
    logger.info(f"Applications in last 7 days: {stats['total']} (Successful: {stats['successful']}, Failed: {stats['failed']})")

    # Initialize scraper
    logger.info("Setting up browser...")
    scraper = LinkedInScraper(config)
    scraper.setup_driver()

    # Login to LinkedIn
    if not scraper.login():
        logger.error("Failed to login to LinkedIn")
        scraper.close()
        return

    # Initialize auto-apply handler
    auto_apply = LinkedInAutoApply(scraper.driver, scraper.wait, config)

    # Track applications in this session
    applications_count = 0
    successful_applications = 0
    failed_applications = 0

    try:
        # Iterate through search keywords
        for keyword in config.SEARCH_KEYWORDS:
            logger.info(f"\n{'='*80}")
            logger.info(f"Searching for jobs with keyword: '{keyword}'")
            logger.info(f"{'='*80}\n")

            # Search for jobs
            if not scraper.search_jobs(keyword):
                logger.warning(f"Failed to search for keyword: {keyword}")
                continue

            # Get job cards
            job_cards = scraper.get_job_cards()
            logger.info(f"Found {len(job_cards)} job listings")

            # Process each job
            for idx, job_card in enumerate(job_cards):
                # Check if we've reached the application limit
                if applications_count >= config.MAX_APPLICATIONS_PER_RUN:
                    logger.info(f"Reached maximum applications limit ({config.MAX_APPLICATIONS_PER_RUN})")
                    break

                try:
                    logger.info(f"\n--- Processing job {idx + 1}/{len(job_cards)} ---")

                    # Extract job details
                    job_details = scraper.extract_job_details(job_card)

                    if not job_details or not job_details.get('job_id'):
                        logger.warning("Could not extract job details, skipping...")
                        continue

                    logger.info(f"Job: {job_details['title']}")
                    logger.info(f"Company: {job_details['company']}")
                    logger.info(f"Location: {job_details['location']}")

                    # Check if already applied
                    if db.has_applied(job_details['job_id']):
                        logger.info("Already applied to this job, skipping...")
                        continue

                    # Check company filter
                    if config.APPLY_ONCE_AT_COMPANY and db.has_applied_to_company(job_details['company']):
                        logger.info("Already applied to this company, skipping...")
                        continue

                    # Check if Easy Apply is available
                    if config.EASY_APPLY_ONLY and not job_details.get('easy_apply', False):
                        logger.info("Not an Easy Apply job, skipping...")
                        continue

                    # Check keywords
                    passes_filter, matched_keywords = scraper.check_keywords(job_details)
                    if not passes_filter:
                        logger.info("Job filtered out by exclude keywords")
                        continue

                    if matched_keywords:
                        logger.info(f"Matched keywords: {', '.join(matched_keywords)}")

                    # Apply to job
                    logger.info("Attempting to apply...")
                    application_result = auto_apply.apply_to_job()

                    if application_result == True:
                        # Application successful
                        logger.info("✓ Application submitted successfully!")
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

                        # Delay between applications
                        logger.info(f"Waiting {config.DELAY_BETWEEN_APPLICATIONS} seconds before next application...")
                        time.sleep(config.DELAY_BETWEEN_APPLICATIONS)

                    elif application_result == "pending_review":
                        # Application prepared but not submitted
                        logger.info("⚠ Application prepared but requires manual review")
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

                    else:
                        # Application failed
                        logger.warning("✗ Application failed")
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

                except Exception as e:
                    logger.error(f"Error processing job: {e}", exc_info=True)
                    continue

            # Check if we've reached the limit
            if applications_count >= config.MAX_APPLICATIONS_PER_RUN:
                break

    except KeyboardInterrupt:
        logger.info("\n\nBot stopped by user (Ctrl+C)")

    except Exception as e:
        logger.error(f"Unexpected error in main loop: {e}", exc_info=True)

    finally:
        # Close browser
        logger.info("\nClosing browser...")
        scraper.close()

        # Print summary
        logger.info("\n" + "="*80)
        logger.info("SESSION SUMMARY")
        logger.info("="*80)
        logger.info(f"Total applications attempted: {applications_count}")
        logger.info(f"Successful applications: {successful_applications}")
        logger.info(f"Failed applications: {failed_applications}")
        logger.info(f"Pending review: {applications_count - successful_applications - failed_applications}")
        logger.info("="*80)

        # Print overall stats
        overall_stats = db.get_application_stats(days=30)
        logger.info("\nOVERALL STATS (Last 30 days):")
        logger.info(f"Total applications: {overall_stats['total']}")
        logger.info(f"Successful: {overall_stats['successful']}")
        logger.info(f"Failed: {overall_stats['failed']}")
        logger.info("="*80)


if __name__ == "__main__":
    run_bot()
