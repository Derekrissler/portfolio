import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import time
# from proxyChecker import valid_proxies


def processLinks(namesFromFront):
    print("test_processLinks() was called")

    
    # proxy = "196.15.155.209"
    # options = Options()
    # options.add_argument(f"--proxy-server={proxy}")

    # driver = webdriver.Chrome(options=options)
    # driver.get("https://www.google.com")
    # print(getLink("The Ohio State University", driver))


    proxy = "141.193.213.59"

    try:
        r = requests.get(
            "https://httpbin.org/ip",
            proxies={"http": proxy, "https": proxy},
            timeout=5
        )
        return r.text

    except requests.exceptions.ProxyError as e:
        print("Proxy failed:", e)
        return None

    except requests.exceptions.RequestException as e:
        print("Request error:", e)
        return None


    links = []

    for name in namesFromFront:
        print(name)
        # links.append(getLink(name))

    return links


def getLink(name, driver):

    # checkRobot(driver)

    search_box = driver.find_element(By.NAME, "q")
    search_box.clear()
    search_box.send_keys(name + " football staff")
    search_box.submit()
 
    # checkRobot(driver)

    return "Worked"

# def checkRobot(driver):
    
#     elements = driver.find_elements(
#         By.XPATH,
#         "//div[@class='recaptcha-checkbox-border']"
#     )

#     if elements:
#         elements[0].click()

   
     

# def getContacts():

#     jumbledText = requests.get("https://soonersports.com/sports/football/coaches/1000")
#     if jumbledText.status_code == 200:
#         soup = BeautifulSoup(jumbledText.text, 'html.parser')
#         names = [
#         span.get_text(strip=True)
#         for span in soup.select(
#             "span.s-text-paragraph-small-bold.text-theme-link-light.underline"
#         )
#         ]

#         print(names)

#     else:
#         print('Failed to fetch the web page.')

# def main():

#     # options = Options()
#     # options.add_argument()
#     driver = webdriver.Chrome()
#     driver.get("https://www.google.com")
#     print(getLink("The Ohio State University", driver))
    
# if __name__ == "__main__":
#     main()

#     input("Press ENTER to close the browser and exit...")
#     driver.quit()  
    
