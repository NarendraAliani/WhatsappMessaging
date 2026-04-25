"""Application configuration for WhatsappMessaging."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

APP_NAME = "WhatsappMessaging"
APP_VERSION = "1.0.0"

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
CHROME_PROFILE_DIR = DATA_DIR / "chrome_profile"

WHATSAPP_BASE_URL = "https://web.whatsapp.com"
WHATSAPP_SEND_URL = "https://web.whatsapp.com/send?phone={phone}&text={text}"

# Limit to avoid spam-like behavior and accidental account restrictions.
DEFAULT_DELAY_SECONDS = 7
MIN_DELAY_SECONDS = 5
MAX_DELAY_SECONDS = 10
MAX_BULK_MESSAGES = 200


@dataclass(frozen=True)
class BrowserConfig:
    """Selenium browser options."""

    headless: bool = False
    page_load_timeout: int = 60
    element_wait_timeout: int = 25


BROWSER_CONFIG = BrowserConfig()
