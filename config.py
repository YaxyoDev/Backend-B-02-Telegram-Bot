import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROUP_ID = int(os.getenv("GROUP_ID"))

# Majburiy kanallar (2-3 ta). Bot shu kanallarda ADMIN bo'lishi shart!
CHANNELS = [
    {"id": -1002584458433, "title": "Laliga Matches", "url": "https://t.me/my_laliga"},
    {"id": -1003732204136, "title": "Yaxyo Dev's Portfolio", "url": "https://t.me/yaxyodev"},
]

