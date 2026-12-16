import logging
from typing import Optional
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from googlenewsdecoder import gnewsdecoder
from newspaper import Article as NewspaperArticle
from newspaper import Config

from database import Article


logger = logging.getLogger(__name__)

MIN_TEXT_LENGTH = 300
MAX_TEXT_LENGTH = 18000
REQUEST_TIMEOUT = 10

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) "
    "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
)

BROWSER_CONFIG = Config()
BROWSER_CONFIG.browser_user_agent = USER_AGENT
BROWSER_CONFIG.request_timeout = REQUEST_TIMEOUT


def get_original_url(google_url: str) -> str:
    """Decode a Google News URL into its original publisher URL."""

    if not google_url:
        return ""

    try:
        decoded = gnewsdecoder(
            google_url,
            interval=1,
            timeout=REQUEST_TIMEOUT,
        )

        if decoded.get("success") and decoded.get("decoded_url"):
            return decoded["decoded_url"]

    except Exception as exc:
        logger.warning("Google News URL decode failed: %s", exc)

    # Keep the original URL if decoding fails.
    return google_url


def extract_article_text(
    url: str,
    fallback_summary: str = "",
) -> tuple[str, bool]:
    """
    Return (text, is_full_article).

    Extraction order:
    1. newspaper3k
    2. requests + BeautifulSoup
    3. RSS description fallback
    """

    if not url:
        clean_fallback = BeautifulSoup(
            fallback_summary or "",
            "html.parser",
        ).get_text(" ", strip=True)

        return clean_fallback[:MAX_TEXT_LENGTH], False

    # Primary attempt: newspaper3k
    try:
        article = NewspaperArticle(url, config=BROWSER_CONFIG)
        article.download()
        article.parse()

        text = (article.text or "").strip()

        if len(text) > 150:
            return text[:MAX_TEXT_LENGTH], True

    except Exception as exc:
        logger.warning("Newspaper extraction failed for %s: %s", url, exc)

    # Secondary attempt: requests + BeautifulSoup
    try:
        response = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")

            for element in soup(
                ["script", "style", "noscript", "nav", "footer", "header"]
            ):
                element.decompose()

            paragraphs = [
                p.get_text(" ", strip=True)
                for p in soup.find_all("p")
                if len(p.get_text(" ", strip=True)) > 40
            ]

            text = "\n".join(paragraphs).strip()

            if len(text) > 150:
                return text[:MAX_TEXT_LENGTH], True

    except Exception as exc:
        logger.warning("HTML extraction failed for %s: %s", url, exc)

    # Last resort: RSS description
    clean_fallback = BeautifulSoup(
        fallback_summary or "",
        "html.parser",
    ).get_text(" ", strip=True)

    return clean_fallback[:MAX_TEXT_LENGTH], False

def extract_article_image(url: str) -> Optional[str]:
    """Extract the article's main image URL using metadata and HTML fallbacks."""

    if not url:
        return None

    try:
        response = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # 1. Open Graph / Twitter metadata
        for selector in (
            'meta[property="og:image"]',
            'meta[name="twitter:image"]',
        ):
            tag = soup.select_one(selector)
            if tag:
                image_url = (tag.get("content") or "").strip()
                if image_url:
                    return urljoin(url, image_url)

        # 2. Common article image elements
        for selector in (
            "article img",
            "main img",
            "figure img",
        ):
            for img in soup.select(selector):
                image_url = (
                    img.get("src")
                    or img.get("data-src")
                    or img.get("data-lazy-src")
                    or ""
                ).strip()

                if image_url and not image_url.startswith("data:"):
                    return urljoin(url, image_url)

    except Exception as exc:
        logger.warning(
            "Article image extraction failed for %s: %s",
            url,
            exc,
        )

    return None

def extract_article(article: Article) -> Optional[str]:
    """
    Resolve an Article URL and extract its text.

    Returns extracted article text, RSS description fallback,
    or None if no text is available.
    """

    if not article.url:
        logger.warning("Article URL missing: %s", article.title)
        return None

    logger.info("Resolving article: %s", article.title)

    original_url = get_original_url(article.url)

    logger.info("Resolved article URL: %s", original_url)

    text, is_full_article = extract_article_text(
        original_url,
        fallback_summary=article.description or "",
    )

    if not text:
        logger.warning("No article text available: %s", article.title)
        return None

    if is_full_article:
        logger.info(
            "Full article extracted: %s (%s characters)",
            article.title,
            len(text),
        )
    else:
        logger.info(
            "Using RSS description fallback: %s (%s characters)",
            article.title,
            len(text),
        )

    return text