# from selenium import webdriver
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.chrome.options import Options
# from selenium.webdriver.common.by import By 
# import time

# # Set up Chrome options for headless mode
# # chrome_options = Options()
# # chrome_options.add_argument("--headless")  # Enable headless mode
# # chrome_options.add_argument("--no-sandbox")  # Bypass OS security model (optional)
# # chrome_options.add_argument("--disable-dev-shm-usage")  # Overcome limited resource problems (optional)

# # Initialize the driver with the options
# driver = webdriver.Chrome()

# driver.get("https://profile.w3schools.com/login")
# username = driver.find_element(By.CSS_SELECTOR, "input[autocomplete='username']")
# username.send_keys("harshitay180@gmail.com")

# password = driver.find_element(By.CSS_SELECTOR, "input[autocomplete='current-password']")
# password.send_keys("Harshitay.2003")

# # Change to clicking the login button instead of submitting password
# # login_button = driver.find_element(By.XPATH, "//div[@class='CustomButton_button__V5-G+ LoginForm_login_button__B4Ksc CustomButton_primary__ZDr5g']")
# # login_button.click()
# password.submit()

# # Wait for the page to load
# time.sleep(5)

# # Take a screenshot of the homepage
# driver.save_screenshot("homepage_screenshot.png")

# # Close the driver after the task is done
# driver.quit()

from selenium import webdriver
# from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

chrome_options = Options()
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
# chrome_options.add_argument("--window-size=1920,1080")  
# chrome_options.binary_location = '/usr/bin/google-chrome'

driver = webdriver.Chrome(options=chrome_options)

driver.get("https://profile.w3schools.com/login")  

username_selector = "input[autocomplete='username']"
password_selector = "input[autocomplete='current-password']"

try:
    username_field = WebDriverWait(driver, 30).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, username_selector))
    )
    username_field.send_keys("harshitay180@gmail.com") 

    password_field = WebDriverWait(driver, 30).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, password_selector))
    )
    password_field.send_keys("Harshitay.2003")

    password_field.submit()
    time.sleep(5)


    print("Login successful!")
except Exception as e:
    print(f"An error occurred: {e}")

driver.save_screenshot("login_screenshot.png")

driver.quit()
