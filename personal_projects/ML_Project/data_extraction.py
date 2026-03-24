from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By 
import time

chrome_options = Options()
# chrome_options.add_argument("--headless") 
chrome_options.add_argument("--no-sandbox") 
chrome_options.add_argument("--disable-dev-shm-usage") 

driver = webdriver.Chrome(service=Service(), options=chrome_options) 
driver.get("https://www.w3schools.com/")

try:
    results = driver.find_elements(By.XPATH, "//div[@class='w3-col l6 w3-center']") 

    for index, result in enumerate(results):
        links = result.find_elements(By.TAG_NAME, 'a')        
        for link in links:
            href = link.get_attribute('href')
            print(f"Found link: {href}")
            driver.execute_script(f"window.open('{href}', '_blank');")
            driver.switch_to.window(driver.window_handles[-1])         
            height = driver.execute_script("return document.body.scrollHeight")
            print("height-:", height)
            driver.set_window_size(1920, height)
            time.sleep(1)            
            screenshot_filename = f"screenshot_{index + 1}_{links.index(link) + 1}.png"
            driver.save_screenshot(screenshot_filename)
            print(f"Screenshot saved as {screenshot_filename}")
            driver.close()
            driver.switch_to.window(driver.window_handles[0])

finally:
    driver.quit()
