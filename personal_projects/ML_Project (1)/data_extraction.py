# from selenium import webdriver
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.chrome.options import Options
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# import time

# # Configure Chrome options
# chrome_options = Options()
# chrome_options.add_argument("--no-sandbox")
# chrome_options.add_argument("--disable-dev-shm-usage")
# chrome_options.binary_location = '/usr/bin/google-chrome-stable'  # Point to the correct binary

# # Initialize the Chrome driver
# driver = webdriver.Chrome(options=chrome_options)

# try:
#     # Navigate to the login page
#     driver.get("https://profile.w3schools.com/login")

#     # Selectors for username and password fields
#     username_selector = "input[autocomplete='username']"
#     password_selector = "input[autocomplete='current-password']"

#     # Wait for the username field to be present and enter the username
#     username_field = WebDriverWait(driver, 30).until(
#         EC.presence_of_element_located((By.CSS_SELECTOR, username_selector))
#     )
#     username_field.send_keys("harshitay180@gmail.com")

#     # Wait for the password field to be present and enter the password
#     password_field = WebDriverWait(driver, 30).until(
#         EC.presence_of_element_located((By.CSS_SELECTOR, password_selector))
#     )
#     password_field.send_keys("Harshitay.2003")
    
#     # Submit the password form
#     password_field.submit()

#     # Wait for a while to ensure login completes
#     time.sleep(5)

#     print("Login successful!")

# except Exception as e:
#     print(f"An error occurred: {e}")

# finally:
#     # Take a screenshot of the current state
#     driver.save_screenshot("login_screenshot.png")
#     driver.quit()

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By 
import time


chrome_options = Options()
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')
chrome_options.add_argument('--disable-gpu')
chrome_options.set_capability('goog:loggingPrefs', {'performance': 'ALL'}) 
driver = webdriver.Chrome(options=chrome_options)

driver.get("https://profile.w3schools.com/login")
time.sleep(10) 
username = driver.find_element(By.CSS_SELECTOR, "input[autocomplete='username']")
username.send_keys("harshitay180@gmail.com")

# submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
# submit_button.click()

time.sleep(2)
password= driver.find_element(By.CSS_SELECTOR, "input[autocomplete='current-password']")
password.send_keys("Harshitay.2003")

# submit_button1 = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
# submit_button1.click()
password.submit()
time.sleep(5)

# patient_button = driver.find_elements(By.XPATH, "//*[@id='main-ui-view']/div/div/div[1]/practice-card/div/div[2]/div[2]/a[2]") 
# patient_button[0].click()

time.sleep(20)

logs = driver.get_log('performance')

total_height = driver.execute_script("return document.body.scrollHeight")
        
driver.set_window_size(1920, total_height)

time.sleep(2)

screenshot_filename = f"homepage_screenshot_{id}.png"
driver.save_screenshot(screenshot_filename)
print(f"Screenshot saved as {screenshot_filename}")
    

driver.quit()