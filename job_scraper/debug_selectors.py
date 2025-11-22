"""
Debug script to identify correct CSS selectors on LinkedIn
"""
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import config
import os
import stat

# Setup driver
options = webdriver.ChromeOptions()
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--start-maximized')

# Get ChromeDriver path
driver_path = ChromeDriverManager().install()

# Fix path if needed
if 'THIRD_PARTY_NOTICES' in driver_path or not driver_path.endswith('chromedriver'):
    driver_dir = os.path.dirname(driver_path)
    if 'chromedriver-mac-arm64' in os.listdir(driver_dir):
        driver_dir = os.path.join(driver_dir, 'chromedriver-mac-arm64')
    for file in os.listdir(driver_dir):
        if file == 'chromedriver':
            driver_path = os.path.join(driver_dir, file)
            break

# Ensure executable
if os.path.exists(driver_path):
    os.chmod(driver_path, os.stat(driver_path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

service = Service(driver_path)
driver = webdriver.Chrome(service=service, options=options)

try:
    # Login
    print("Opening LinkedIn login...")
    driver.get("https://www.linkedin.com/login")
    time.sleep(3)

    email_field = driver.find_element(By.ID, "username")
    email_field.send_keys(config.LINKEDIN_EMAIL)
    time.sleep(1)

    password_field = driver.find_element(By.ID, "password")
    password_field.send_keys(config.LINKEDIN_PASSWORD)
    time.sleep(1)

    login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    login_button.click()

    print("Waiting for login...")
    time.sleep(10)

    # Navigate to jobs search
    print("\nNavigating to jobs page...")
    search_url = "https://www.linkedin.com/jobs/search/?keywords=Data%20Analyst&location=India&f_AL=true"
    driver.get(search_url)
    time.sleep(5)

    print("\n" + "="*80)
    print("DEBUGGING PAGE STRUCTURE")
    print("="*80)

    # Save page source for inspection
    with open('job_scraper/page_source.html', 'w', encoding='utf-8') as f:
        f.write(driver.page_source)
    print("\n✓ Saved page source to: job_scraper/page_source.html")

    # Try to find job container elements
    print("\n" + "-"*80)
    print("Looking for job listing containers...")
    print("-"*80)

    selectors_to_try = [
        "ul.jobs-search-results__list",
        "div.jobs-search-results-list",
        "ul.scaffold-layout__list-container",
        "div.scaffold-layout__list",
        "ul[class*='jobs-search']",
        "div[class*='jobs-search-results']",
        "ul[class*='scaffold-layout']",
        "div.jobs-search__results-list",
        "ul.jobs-search__results-list",
        "div[data-job-id]",
        "li[data-occludable-job-id]",
    ]

    for selector in selectors_to_try:
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                print(f"✓ FOUND {len(elements)} elements with: {selector}")
            else:
                print(f"✗ No elements found with: {selector}")
        except Exception as e:
            print(f"✗ Error with {selector}: {e}")

    # Try to find individual job cards
    print("\n" + "-"*80)
    print("Looking for individual job cards...")
    print("-"*80)

    job_card_selectors = [
        "li.jobs-search-results__list-item",
        "div.job-card-container",
        "div.jobs-search-results__list-item",
        "li[class*='job']",
        "div.scaffold-layout__list-item",
        "li.scaffold-layout__list-item",
        "div[class*='job-card']",
        "li[class*='artdeco-list']",
        "div.artdeco-list__item",
    ]

    for selector in job_card_selectors:
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                print(f"✓ FOUND {len(elements)} job cards with: {selector}")
                # Try to get details from first card
                if len(elements) > 0:
                    first_card = elements[0]
                    print(f"  First card HTML snippet: {first_card.get_attribute('outerHTML')[:200]}...")
            else:
                print(f"✗ No job cards found with: {selector}")
        except Exception as e:
            print(f"✗ Error with {selector}: {e}")

    # Look for Easy Apply button
    print("\n" + "-"*80)
    print("Looking for Easy Apply button...")
    print("-"*80)

    easy_apply_selectors = [
        "button.jobs-apply-button",
        "button[aria-label*='Easy Apply']",
        "button[class*='jobs-apply']",
        "button[class*='easy-apply']",
        "div.jobs-apply-button",
    ]

    for selector in easy_apply_selectors:
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                print(f"✓ FOUND {len(elements)} Easy Apply buttons with: {selector}")
            else:
                print(f"✗ No Easy Apply buttons with: {selector}")
        except Exception as e:
            print(f"✗ Error with {selector}: {e}")

    print("\n" + "="*80)
    print("INSPECTION COMPLETE")
    print("="*80)
    print("\nCheck job_scraper/page_source.html for full page HTML")
    print("\nPress Ctrl+C to exit (browser will stay open for 60 seconds)...")
    time.sleep(60)

except KeyboardInterrupt:
    print("\n\nStopped by user")
except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()
    time.sleep(30)
finally:
    driver.quit()
    print("\nBrowser closed")
