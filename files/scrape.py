import requests
from bs4 import BeautifulSoup

jumbledText = requests.get("https://soonersports.com/sports/football/coaches/1000")


if jumbledText.status_code == 200:
    soup = BeautifulSoup(jumbledText.text, 'html.parser')
    names = [
    span.get_text(strip=True)
    for span in soup.select(
        "span.s-text-paragraph-small-bold.text-theme-link-light.underline"
    )
    ]

    print(names)

else:
    print('Failed to fetch the web page.')