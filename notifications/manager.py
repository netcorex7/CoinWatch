"""Notification provider manager."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

PROVIDER = (
    os.getenv("NOTIFICATION_PROVIDER") or "telegram"
).strip().lower()


def send_notification(text):
    """Send a notification using the configured provider."""

    if PROVIDER == "telegram":
        from .telegram import send_telegram
        return send_telegram(text)

    if PROVIDER == "bale":
        from .bale import send_bale
        return send_bale(text)

    print(
        f"[ERROR] Unsupported notification provider: {PROVIDER}. "
        "Choose 'telegram' or 'bale'."
    )
    return False
