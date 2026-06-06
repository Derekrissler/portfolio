"""
eBay card player batch search.
Loads all player names from card_players.json, searches each as
"{name} sports card" against the eBay Browse API, and saves the top 25
results per player as a tokenized JSON file in search_results/.

To switch environments, change ENV_FILE below:
  "credentials.env"  ->  production (real eBay listings)
  "sandbox.env"      ->  sandbox    (fake test data)
"""

import base64
import json
import os
import re
import sys
import time
import requests
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# ── Toggle this to switch environments ──────────────────────────────────────
ENV_FILE = "credentials.env"   # or "sandbox.env"
# ────────────────────────────────────────────────────────────────────────────

BASE_DIR     = Path(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR  = BASE_DIR / "search_results"
PLAYERS_FILE = BASE_DIR / "card_players.json"

load_dotenv(BASE_DIR / ENV_FILE)

CLIENT_ID     = os.getenv("EBAY_APP_ID")
CLIENT_SECRET = os.getenv("EBAY_CERT_ID")
API_BASE      = os.getenv("EBAY_API_BASE")

RESULTS_PER_PLAYER = 25


def tokenize(text: str) -> list:
    """Split a listing title into word and separator tokens.
    Uses the 'next word or separator' algorithm:
      - Each alphanumeric run is one token
      - Each individual non-whitespace, non-word character is one token
      - Whitespace is discarded (it is only a delimiter)
    Example:
      "Kobe Bryant #81 PSA/DNA 9.5 (Rookie)"
      -> ["Kobe", "Bryant", "#", "81", "PSA", "/", "DNA", "9", ".", "5", "(", "Rookie", ")"]
    """
    return re.findall(r'\w+|[^\w\s]', text)


def get_access_token() -> str:
    auth = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
    resp = requests.post(
        f"{API_BASE}/identity/v1/oauth2/token",
        headers={
            "Authorization": f"Basic {auth}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        data={
            "grant_type": "client_credentials",
            "scope": "https://api.ebay.com/oauth/api_scope",
        },
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def search_listings(token: str, query: str) -> list:
    resp = requests.get(
        f"{API_BASE}/buy/browse/v1/item_summary/search",
        headers={
            "Authorization": f"Bearer {token}",
            "X-EBAY-C-MARKETPLACE-ID": "EBAY_US",
        },
        params={"q": query, "limit": RESULTS_PER_PLAYER},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json().get("itemSummaries", [])


def main() -> None:
    env_label = "SANDBOX" if "sandbox" in ENV_FILE else "PRODUCTION"
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    print(f"=== eBay Card Player Search [{env_label}] ===\n")

    if not CLIENT_ID or not CLIENT_SECRET or not API_BASE:
        print(f"ERROR: Missing credentials in {ENV_FILE}")
        sys.exit(1)

    with open(PLAYERS_FILE) as f:
        players = json.load(f)
    print(f"Loaded {len(players)} players from {PLAYERS_FILE.name}\n")

    print("Fetching access token...", end=" ", flush=True)
    try:
        token = get_access_token()
        print("OK\n")
    except Exception as exc:
        print(f"FAILED -- {exc}")
        sys.exit(1)

    output = {}

    for i, player in enumerate(players, 1):
        query = f"{player} sports card"
        print(f"[{i:>3}/{len(players)}] {query}")
        try:
            items = search_listings(token, query)
            output[player] = [
                {
                    "tokens": tokenize(item.get("title", "")),
                    "price":  item.get("price", {}).get("value", ""),
                    "epid":   item.get("epid", ""),
                }
                for item in items
            ]
        except Exception as exc:
            print(f"          ERROR: {exc}")
            output[player] = []

        time.sleep(0.1)  # avoid hammering the API

    RESULTS_DIR.mkdir(exist_ok=True)
    out_path = RESULTS_DIR / f"card_search_{timestamp}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    total = sum(len(v) for v in output.values())
    print(f"\nDone. {total} results across {len(players)} players.")
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()
