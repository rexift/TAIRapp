import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
MODEL_AI = "gemini-2.0-flash"

DATA_DIR = "data"
DOWNLOAD_DIR = "downloads"
MAX_FILE_SIZE = 25 * 1024 * 1024

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

COLOR_MC = 0x3CB371
COLOR_ERROR = 0xE74C3C
COLOR_INFO = 0x3498DB
COLOR_GOLD = 0xF1C40F
COLOR_PINK = 0xFF73FA
COLOR_GREEN = 0x00FF7F