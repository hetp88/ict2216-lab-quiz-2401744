"""UI test: drive a real browser through the login form via Selenium."""
from selenium import webdriver
from selenium.webdriver.common.by import By

SELENIUM_URL = "http://localhost:4444/wd/hub"
BASE_URL = "https://localhost/"

options = webdriver.ChromeOptions()
options.add_argument("--ignore-certificate-errors")
options.set_capability("acceptInsecureCerts", True)

driver = webdriver.Remote(command_executor=SELENIUM_URL, options=options)
try:
    driver.get(BASE_URL)
    driver.find_element(By.NAME, "username").send_keys("uitest")
    driver.find_element(By.NAME, "password").send_keys("Zq7wNpX3vKtR")
    driver.find_element(By.TAG_NAME, "form").submit()
    assert "Welcome" in driver.page_source
    print("UI test passed.")
finally:
    driver.quit()
