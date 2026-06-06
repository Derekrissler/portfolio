import os
from dotenv import load_dotenv
from ebaysdk.trading import Connection as Trading

load_dotenv("credentials.env")

def get_trading_api():
    return Trading(
        domain="api.sandbox.ebay.com",
        config_file=None,
        siteid=0,
        appid=os.getenv("EBAY_APP_ID"),
        devid=os.getenv("EBAY_DEV_ID"),
        certid=os.getenv("EBAY_CERT_ID"),
        token=os.getenv("EBAY_USER_TOKEN")
    )
