import os
from dotenv import load_dotenv

load_dotenv()

APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
SMARTLEAD_API_KEY = os.getenv("SMARTLEAD_API_KEY", "")

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")
SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN", "")
SLACK_SIGNING_SECRET = os.getenv("SLACK_SIGNING_SECRET", "")
SLACK_CHANNEL_ID = os.getenv("SLACK_CHANNEL_ID", "")

CITY = os.getenv("CITY", "Chennai")
RADIUS_KM = int(os.getenv("RADIUS_KM", "50"))
BUSINESS_CATEGORIES = [
    c.strip()
    for c in os.getenv("BUSINESS_CATEGORIES", "salon,dentist,barbershop,spa,nail salon").split(",")
]

BOUNCE_RATE_THRESHOLD = float(os.getenv("BOUNCE_RATE_THRESHOLD", "5"))
MIN_REPLY_AFTER_SENDS = int(os.getenv("MIN_REPLY_AFTER_SENDS", "5000"))
CPL_THRESHOLD = float(os.getenv("CPL_THRESHOLD", "500"))

MONITOR_HOUR = int(os.getenv("MONITOR_HOUR", "19"))
MONITOR_MINUTE = int(os.getenv("MONITOR_MINUTE", "50"))

FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
DB_PATH = os.getenv("DB_PATH", "data/leads.db")

LEADS_PER_BATCH = 5000
CAMPAIGN_MIN_SCORE = 75
CAMPAIGN_MAX_REWRITES = 3
