"""Configuration management for Suno AI EDM Generator."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
PROJECT_ROOT = Path(__file__).parent.parent

# Get directory paths from environment or use defaults
tracks_dir = os.getenv("TRACKS_DIR", "tracks")
metadata_dir = os.getenv("METADATA_DIR", "metadata")

# Convert to Path objects and make absolute if relative
tracks_path = Path(tracks_dir)
metadata_path = Path(metadata_dir)

TRACKS_DIR = tracks_path if tracks_path.is_absolute() else PROJECT_ROOT / tracks_dir
METADATA_DIR = metadata_path if metadata_path.is_absolute() else PROJECT_ROOT / metadata_dir

# Ensure directories exist
TRACKS_DIR.mkdir(parents=True, exist_ok=True)
METADATA_DIR.mkdir(parents=True, exist_ok=True)

# Suno AI credentials
SUNO_EMAIL = os.getenv("SUNO_EMAIL")
SUNO_PASSWORD = os.getenv("SUNO_PASSWORD")

# Suno AI URLs
SUNO_BASE_URL = "https://suno.com"
SUNO_LOGIN_URL = f"{SUNO_BASE_URL}/api/auth/login"
SUNO_CREATE_URL = f"{SUNO_BASE_URL}/api/generate"
SUNO_SONGS_URL = f"{SUNO_BASE_URL}/api/songs"

# Generation settings
DEFAULT_BPM = int(os.getenv("DEFAULT_BPM", "128"))
DEFAULT_GENRE = os.getenv("DEFAULT_GENRE", "progressive house")
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
REQUEST_DELAY = int(os.getenv("REQUEST_DELAY", "5"))  # seconds between requests

# Browser settings
HEADLESS = os.getenv("HEADLESS", "False").lower() == "true"
BROWSER_TIMEOUT = 30000  # 30 seconds

# Validation
if not SUNO_EMAIL or not SUNO_PASSWORD:
    raise ValueError(
        "SUNO_EMAIL and SUNO_PASSWORD must be set in .env file. "
        "Copy .env.example to .env and fill in your credentials."
    )

