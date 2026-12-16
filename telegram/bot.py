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


def send_photo(image: str) -> bool:
    """Send an image URL or a local image file to the Telegram channel."""

    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN .env faylda topilmadi")

    if not TELEGRAM_CHANNEL_ID:
        raise ValueError("TELEGRAM_CHANNEL_ID .env faylda topilmadi")

    if not image:
        return False

    url = (
        f"https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    )

    try:
        if image.startswith(("https://", "http://")):
            response = requests.post(
                url,
                data={"chat_id": TELEGRAM_CHANNEL_ID},
                json={"photo": image},
                timeout=30,
            )
        else:
            with open(image, "rb") as photo:
                response = requests.post(
                    url,
                    data={"chat_id": TELEGRAM_CHANNEL_ID},
                    files={"photo": photo},
                    timeout=30,
                )

        if response.ok:
            return True

        print("Telegram rasm yuborish xatosi:")
        print(response.text)
        return False

    except (OSError, requests.RequestException) as e:
        print(f"Telegram rasm yuborish xatosi: {e}")
        return False