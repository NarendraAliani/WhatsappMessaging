"""Selenium automation for WhatsApp Web messaging."""

from __future__ import annotations

import random
import re
import time
from dataclasses import dataclass
from typing import Optional
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

from utils.config import (
    BROWSER_CONFIG,
    CHROME_PROFILE_DIR,
    DEFAULT_DELAY_SECONDS,
    MAX_DELAY_SECONDS,
    MIN_DELAY_SECONDS,
    WHATSAPP_BASE_URL,
    WHATSAPP_SEND_URL,
)


PHONE_PATTERN = re.compile(r"^\+?[1-9]\d{7,14}$")


@dataclass
class SendResult:
    success: bool
    message: str
    phone: str


class WhatsAppBot:
    """Reusable session-based WhatsApp Web automation bot."""

    def __init__(self, logger):
        self.logger = logger
        self.driver: Optional[webdriver.Chrome] = None
        self.wait: Optional[WebDriverWait] = None

    @staticmethod
    def normalize_phone(phone: str) -> str:
        """Normalize phone number by stripping spaces and symbols."""
        cleaned = re.sub(r"[\s\-()]+", "", phone.strip())
        return cleaned

    def validate_phone(self, phone: str) -> bool:
        """Validate international phone format."""
        normalized = self.normalize_phone(phone)
        return bool(PHONE_PATTERN.match(normalized))

    def ensure_driver(self) -> None:
        """Start or reuse the browser driver with persistent profile."""
        if self.driver:
            return

        CHROME_PROFILE_DIR.mkdir(parents=True, exist_ok=True)

        options = Options()
        options.add_argument(f"--user-data-dir={CHROME_PROFILE_DIR}")
        options.add_argument("--profile-directory=Default")
        options.add_argument("--disable-notifications")
        options.add_argument("--start-maximized")
        if BROWSER_CONFIG.headless:
            options.add_argument("--headless=new")

        self.logger.info("Starting ChromeDriver and opening WhatsApp Web")
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        self.driver.set_page_load_timeout(BROWSER_CONFIG.page_load_timeout)
        self.wait = WebDriverWait(self.driver, BROWSER_CONFIG.element_wait_timeout)

    def wait_for_login(self) -> None:
        """Wait until user is logged in, prompting QR scan when required."""
        self.ensure_driver()
        assert self.driver and self.wait

        self.driver.get(WHATSAPP_BASE_URL)
        self.logger.info("Waiting for WhatsApp Web login confirmation")
        try:
            self.wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, "//div[@id='pane-side' or @aria-label='Chat list']")
                )
            )
            self.logger.info("WhatsApp Web login ready")
        except TimeoutException as exc:
            self.logger.error("Login timed out. Scan QR code and retry.")
            raise RuntimeError(
                "Login timeout. Opened WhatsApp Web, but no session found. "
                "Please scan the QR code in Chrome and try again."
            ) from exc

    def send_message(
        self,
        phone: str,
        message: str,
        *,
        delay_seconds: int = DEFAULT_DELAY_SECONDS,
    ) -> SendResult:
        """Send one message to a phone number."""
        normalized_phone = self.normalize_phone(phone)
        if not self.validate_phone(normalized_phone):
            return SendResult(False, "Invalid phone number format", normalized_phone)

        if not message.strip():
            return SendResult(False, "Message is empty", normalized_phone)

        try:
            self.wait_for_login()
            assert self.driver and self.wait
            encoded_text = quote_plus(message)
            url = WHATSAPP_SEND_URL.format(phone=normalized_phone.lstrip("+"), text=encoded_text)

            self.driver.get(url)
            self.logger.info("Opened chat URL for phone=%s", normalized_phone)

            input_box = self.wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, "//div[@contenteditable='true' and @role='textbox']")
                )
            )
            input_box.send_keys(Keys.ENTER)

            actual_delay = max(MIN_DELAY_SECONDS, min(MAX_DELAY_SECONDS, delay_seconds))
            jitter = random.uniform(0.1, 1.0)
            time.sleep(actual_delay + jitter)

            return SendResult(True, "Message sent", normalized_phone)
        except (TimeoutException, WebDriverException, RuntimeError) as exc:
            self.logger.exception("Message send failed for %s", normalized_phone)
            return SendResult(False, f"Send failed: {exc}", normalized_phone)

    def shutdown(self) -> None:
        """Close browser process safely."""
        if self.driver:
            self.logger.info("Closing ChromeDriver")
            self.driver.quit()
            self.driver = None
            self.wait = None
