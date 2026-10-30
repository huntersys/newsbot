import requests

from config import (
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHANNEL_ID,
)


def send_message(message: str) -> bool:

    if not TELEGRAM_BOT_TOKEN:
        raise ValueError(
            "TELEGRAM_BOT_TOKEN .env faylda topilmadi"
        )

    if not TELEGRAM_CHANNEL_ID:
        raise ValueError(
            "TELEGRAM_CHANNEL_ID .env faylda topilmadi"
        )

    url = (
        f"https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    response = requests.post(
        url,
        json={
            "chat_id": TELEGRAM_CHANNEL_ID,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": False,
        },
        timeout=15,
    )

    if response.ok:
        return True

    print("Telegram xatosi:")
    print(response.text)

    return False