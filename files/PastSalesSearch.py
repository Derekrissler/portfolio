"""
eBay past sales search using the Finding API (findCompletedItems).
Loads player names from card_players.json, searches each as
"{name} sports card" for completed/sold listings only,
and saves results to past_sales/.
"""

import json
import os
import re
import sys
import time
import requests
from datetime import datetime
from urllib.parse import quote
from pathlib import Path
from dotenv import load_dotenv

ENV_FILE = "credentials.env"

BASE_DIR     = Path(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR  = BASE_DIR / "past_sales"
PLAYERS_FILE = BASE_DIR / "card_players.json"

load_dotenv(BASE_DIR / ENV_FILE)

APP_ID = os.getenv("EBAY_APP_ID")

FINDING_API_URL    = "https://svcs.ebay.com/services/search/FindingService/v1"
RESULTS_PER_PLAYER = 25


def tokenize(text: str) -> list:
    return re.findall(r'\w+|[^\w\s]', text)


def search_completed_sales(query: str) -> list:
    qs = (
        f"OPERATION-NAME=findCompletedItems"
        f"&SERVICE-VERSION=1.0.0"
        f"&SECURITY-APPNAME={APP_ID}"
        f"&RESPONSE-DATA-FORMAT=JSON"
        f"&keywords={quote(query)}"
        f"&itemFilter(0).name=SoldItemsOnly"
        f"&itemFilter(0).value=true"
        f"&paginationInput.entriesPerPage={RESULTS_PER_PLAYER}"
    )
    resp = requests.get(f"{FINDING_API_URL}?{qs}", timeout=10)
    resp.raise_for_status()

    data   = resp.json()
    result = data.get("findCompletedItemsResponse", [{}])[0]
    search = result.get("searchResult", [{}])[0]
    items  = search.get("item", [])
    if not items:
        print(f"\n  [DEBUG] keys in response: {list(data.keys())}")
        print(f"  [DEBUG] searchResult: {search}")
    return items


def main() -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    print("=== eBay Past Sales Search [PRODUCTION] ===\n")

    if not APP_ID:
        print(f"ERROR: EBAY_APP_ID missing from {ENV_FILE}")
        sys.exit(1)

    with open(PLAYERS_FILE) as f:
        players = json.load(f)
    print(f"Loaded {len(players)} players from {PLAYERS_FILE.name}\n")

    output = {}

    for i, player in enumerate(players, 1):
        query = f"{player} sports card"
        print(f"[{i:>3}/{len(players)}] {query}")
        try:
            sales = search_completed_sales(query)
            output[player] = [
                {
                    "tokens": tokenize(sale.get("title", [""])[0]),
                    "price":  sale.get("sellingStatus", [{}])[0]
                                  .get("currentPrice", [{}])[0]
                                  .get("__value__", ""),
                }
                for sale in sales  
            ]
        except Exception as exc:
            print(f"          ERROR: {exc}")
            output[player] = []

        time.sleep(1.0)

    RESULTS_DIR.mkdir(exist_ok=True)
    out_path = RESULTS_DIR / f"past_sales_{timestamp}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    total = sum(len(v) for v in output.values())
    print(f"\nDone. {total} past sales across {len(players)} players.")
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()
