import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException


def main(name, count):
    

    if(count == 1):

        driver.get("https://www.instagram.com/accounts/login/?hl=en")

        # Your own Instagram "sessionid" cookie, from the environment: never put it in the code.
        driver.add_cookie({
        "name": "sessionid",
        "value": os.environ["INSTAGRAM_SESSIONID"],
        "domain": ".instagram.com",
        "path": "/"
        })

        driver.refresh()

        WebDriverWait(driver, 5).until(
            EC.presence_of_all_elements_located((By.PARTIAL_LINK_TEXT, "Search"))
        )
        searchButton = driver.find_element(By.PARTIAL_LINK_TEXT, "Search")
        searchButton.click()

        searchBox = driver.find_element(By.XPATH, "//input[@aria-label='Search input']")
        searchBox.send_keys(name)
        time.sleep(4)

    

        try:
            first_profile = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((
                    By.XPATH,
                    "(//a[@role='link' and .//img and starts-with(@href,'/')])[1]"
                ))
            )

            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", first_profile)
            driver.execute_script("arguments[0].click();", first_profile)

        except TimeoutException:
            print("First profile never appeared.")
    
  

    

if __name__ == "__main__":

    #Create driver
    options = Options()
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(15)

    
    main()

    

    input("Press ENTER to close the browser and exit...")
    driver.quit()  

    
