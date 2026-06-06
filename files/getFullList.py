from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys


dOneNames = []

def getURLS(name):
    url = ""

    driver.get("https://www.google.com")

    searchBox = driver.find_element(By.NAME, "q")
    searchBox = driver.find_element(By.NAME, "q")
    searchBox.send_keys(name + " quarterback coach" + Keys.ENTER)

    return url

options = Options()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--window-size=1920,1080")


driver = webdriver.Chrome(options=options)
driver.implicitly_wait(15)

driver.get("https://www.ncsasports.org/division-1-colleges")

elements = driver.find_elements(By.CSS_SELECTOR, 'a[itemprop="sameAs"]')

for elelment in elements:
    dOneNames.append(elelment.text)

def sendNamesToFrontEnd():
    return  dOneNames



urls = {}

# for name in dOneNames:
    # print(name)
    # urls[name] = getURLS(name)


