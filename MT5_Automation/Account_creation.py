from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def create_mt5_demo_account(first_name, last_name, email, phone):
    # Set up Selenium WebDriver
    driver = webdriver.Chrome()
    
    # Open the MT5 demo account registration page
    driver.get("https://web.metatrader.app/terminal")
    
    # Wait for the page to load completely
    wait = WebDriverWait(driver, 10)
    demo_button = wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div/div[2]/div/div[2]/div/div[1]/div[1]/div[1]/label[2]/div/div[2]")))
    demo_button.click()
    
    # Wait for the form fields to be visible
    wait.until(EC.visibility_of_element_located((By.NAME, "firstname")))
    
    # Fill in the form fields
    driver.find_element(By.NAME, "firstName").send_keys(first_name)
    driver.find_element(By.NAME, "secondName").send_keys(last_name)
    driver.find_element(By.NAME, "email").send_keys(email)
    driver.find_element(By.NAME, "phone").send_keys(phone)
    
    
    
    # Select platform type
    #platform_field = driver.find_element(By.NAME, "platform")
    #platform_field.send_keys(platform)
    #platform_field.send_keys(Keys.RETURN)
    
    # Submit the form
    submit_button = wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div/div[2]/div/div[2]/div/div[1]/div[2]/div/div/form/div[1]/div[11]/label/span")))
    submit_button.click()
    
    # Wait for confirmation message
    try:
        confirmation_message = wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "success-message"))).text
        print("Account created successfully:", confirmation_message)
    except:
        print("Account creation might have failed.")
    
    driver.quit()

# Example usage
create_mt5_demo_account("John", "Doe", "john.doe@example.com", "+1234567890")