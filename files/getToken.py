import requests
import base64
import os
from dotenv import load_dotenv

load_dotenv("credentials.env")

CLIENT_ID = os.getenv("EBAY_CLIENT_ID")
CLIENT_SECRET = os.getenv("EBAY_CLIENT_SECRET")

auth = base64.b64encode(
    f"{CLIENT_ID}:{CLIENT_SECRET}".encode()
).decode()

url = "https://api.sandbox.ebay.com/identity/v1/oauth2/token"

headers = {
    "Authorization": f"Basic {auth}",
    "Content-Type": "application/x-www-form-urlencoded",
}

data = {
    "grant_type": "client_credentials",
    "scope": "https://api.ebay.com/oauth/api_scope"
}

response = requests.post(url, headers=headers, data=data)
response.raise_for_status()

token = response.json()["access_token"]
# print("ACCESS TOKEN:\n", token)
