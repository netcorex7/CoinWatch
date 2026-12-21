"""Send notifications through Telegram Bot API."""

import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

TOKEN = (os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
CHAT_ID = (os.getenv("TELEGRAM_CHAT_ID") or "").strip()

API_URL = f"https://api.telegram.org/bot{TOKEN}"
MAX_LEN = 4000


def _mask(text):
    """Hide the bot token in error messages."""
    return str(text).replace(TOKEN, "***") if TOKEN else str(text)


def _chunks(text, size=MAX_LEN):
    """Split long messages on line boundaries."""
    buf = ""

    for line in text.splitlines(keepends=True):
        if len(buf) + len(line) > size:
            if buf:
                yield buf
            buf = ""

            while len(line) > size:
                yield line[:size]
                line = line[size:]

        buf += line

    if buf:
        yield buf


def send_telegram(text, retries=3):
    """Send a message. Returns True only if all parts are delivered."""

    if not TOKEN or not CHAT_ID:
        print("[WARN] TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID missing in .env")
        return False

    all_ok = True

    for part in _chunks(str(text)):
        for attempt in range(1, retries + 1):
            try:
                response = requests.post(
                    f"{API_URL}/sendMessage",
                    json={
                        "chat_id": CHAT_ID,
                        "text": part,
                    },
                    timeout=30,
                )

                result = response.json()

                if result.get("ok"):
                    break

                print(
                    "[WARN] Telegram API error: "
                    + _mask(result.get("description", "Unknown error"))
                )

            except (requests.RequestException, ValueError) as error:
                print(
                    f"[WARN] Telegram send failed "
                    f"({attempt}/{retries}): {_mask(error)}"
                )

            if attempt < retries:
                time.sleep(2 * attempt)

        else:
            all_ok = False

    return all_ok


if __name__ == "__main__":
    message = "CoinWatch: Telegram connection test"
    print(
        "[OK] sent" if send_telegram(message)
        else "[FAIL] not sent"
    )
