import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / "credentials.env")

GMAIL_USER     = os.getenv("CARDLADDER_EMAIL")
GMAIL_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

if not GMAIL_USER or not GMAIL_PASSWORD:
    raise ValueError("CARDLADDER_EMAIL or GMAIL_APP_PASSWORD missing from credentials.env")

msg = EmailMessage()
msg["Subject"] = "eBay Search Alert"
msg["From"]    = GMAIL_USER
msg["To"]      = GMAIL_USER
msg.set_content("Test email from the eBay search project.")

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
    smtp.login(GMAIL_USER, GMAIL_PASSWORD)
    smtp.send_message(msg)
    print("Email sent successfully.")
