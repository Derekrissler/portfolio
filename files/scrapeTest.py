import requests
from bs4 import BeautifulSoup
import re


def extract_names(url):
    response = requests.get(url)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    names = set()

    for a in soup.find_all("a"):
        href = a.get("href", "")
        text = a.get_text(strip=True)

        if not text or "mailto:" in href:
            continue

        # Simple heuristic
        if re.match(r"^[A-Z][a-z]+(?: [A-Z][a-z]+){1,3}$", text):
            names.add(text)

    return sorted(names)



if __name__ == "__main__":
    url = "https://ohiobobcats.com/sports/football/coaches"

    names = extract_names(url)
    print(f"Extracted {len(names)} candidates")

    final_names = []

    for name in names:
        print(name)
