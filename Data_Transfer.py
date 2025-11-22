import pandas as pd
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import random
import logging

class MT5DemoAccountCreator:
    def __init__(self, excel_file_path):
        """
        Initialize the MT5 Demo Account Creator
        
        Args:
            excel_file_path (str): Path to the Excel file containing user data
        """
        # Configure logging
        logging.basicConfig(
            level=logging.INFO, 
            format='%(asctime)s - %(levelname)s: %(message)s',
            filename='mt5_account_creation.log'
        )
        self.logger = logging.getLogger(__name__)

        # Load user data from Excel
        try:
            self.user_data = pd.read_excel(excel_file_path)
            self.validate_user_data()
        except Exception as e:
            self.logger.error(f"Error loading Excel file: {e}")
            raise

    def validate_user_data(self):
        """
        Validate the required columns in the Excel sheet
        """
        required_columns = [
            'FirstName', 'LastName', 'Email', 
            'Phone', 'Country', 'Password'
        ]
        
        missing_columns = [col for col in required_columns if col not in self.user_data.columns]
        
        if missing_columns:
            error_msg = f"Missing columns in Excel: {', '.join(missing_columns)}"
            self.logger.error(error_msg)
            raise ValueError(error_msg)

    def generate_random_details(self, user_row):
        """
        Generate additional random details to supplement user data
        
        Args:
            user_row (pd.Series): A row of user data
        
        Returns:
            dict: Additional generated details
        """
        random_details = {
            'city': ['New York', 'London', 'Sydney', 'Toronto', 'Singapore'],
            'address': ['123 Main St', '456 Elm St', '789 Oak Ave'],
            'postal_code': ['10001', '90210', 'M5V 2T6', 'SW1A 1AA']
        }
        
        return {
            'city': random.choice(random_details['city']),
            'address': random.choice(random_details['address']),
            'postal_code': random.choice(random_details['postal_code'])
        }

    def setup_webdriver(self):
        """
        Setup Chrome WebDriver with options
        
        Returns:
            WebDriver: Configured Chrome WebDriver
        """
        chrome_options = webdriver.ChromeOptions()
        chrome_options.add_argument('--start-maximized')
        chrome_options.add_argument('--disable-extensions')
        
        # Optional: Run in headless mode
        # chrome_options.add_argument('--headless')
        
        return webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )

    def create_mt5_demo_account(self, user_row):
        """
        Create MT5 demo account for a single user
        
        Args:
            user_row (pd.Series): User data row
        """
        driver = self.setup_webdriver()
        
        try:
            # Navigate to MT5 demo account registration page
            driver.get("https://www.mt5.com/en/account/demo-account")
            
            # Wait for elements to load
            wait = WebDriverWait(driver, 10)
            
            # Fill registration form
            random_details = self.generate_random_details(user_row)
            
            # Example locators (replace with actual MT5 registration page locators)
            driver.find_element(By.ID, 'first_name').send_keys(user_row['FirstName'])
            driver.find_element(By.ID, 'last_name').send_keys(user_row['LastName'])
            driver.find_element(By.ID, 'email').send_keys(user_row['Email'])
            driver.find_element(By.ID, 'phone').send_keys(user_row['Phone'])
            driver.find_element(By.ID, 'country').send_keys(user_row['Country'])
            
            # Additional details
            driver.find_element(By.ID, 'city').send_keys(random_details['city'])
            driver.find_element(By.ID, 'address').send_keys(random_details['address'])
            driver.find_element(By.ID, 'postal_code').send_keys(random_details['postal_code'])
            
            # Set password
            driver.find_element(By.ID, 'password').send_keys(user_row['Password'])
            
            # Accept terms and submit
            driver.find_element(By.ID, 'terms_checkbox').click()
            driver.find_element(By.ID, 'submit_button').click()
            
            # Wait for confirmation
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.ID, 'account_created_message'))
            )
            
            self.logger.info(f"Demo account created for {user_row['Email']}")
            
        except Exception as e:
            self.logger.error(f"Error creating account for {user_row['Email']}: {e}")
        
        finally:
            driver.quit()

    def create_accounts(self):
        """
        Create demo accounts for all users in the Excel sheet
        """
        for index, row in self.user_data.iterrows():
            try:
                self.create_mt5_demo_account(row)
                time.sleep(random.uniform(2, 5))  # Random delay between accounts
            except Exception as e:
                self.logger.error(f"Failed to process row {index}: {e}")

def main():
    try:
        # Specify the path to your Excel file
        excel_path = 'user_data.xlsx'
        
        # Initialize and run the account creator
        mt5_creator = MT5DemoAccountCreator(excel_path)
        mt5_creator.create_accounts()
        
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
