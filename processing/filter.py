from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo

KST = ZoneInfo("Asia/Seoul")

from database import Article

# Bu 7 kun  oldingi published newslarni check qiladi

def is_recent_news(
    article: Article,
    days: int = 7,
) -> bool:

    if not article.published:
        return False

    try:
        published = parsedate_to_datetime(article.published)

        if published.tzinfo is None:
            published = published.replace(tzinfo=timezone.utc)

        published_kst = published.astimezone(KST)

        now = datetime.now(KST)

        cutoff = now - timedelta(days=days)

        return cutoff <= published_kst <= now

    except Exception as e:

        print(
            f"⚠️ Date parsing failed: "
            f"{article.published} | {e}"
        )

        return False



# ============================================================
# DOMAIN KEYWORDS
# ============================================================

STRONG_TERMS = {
    "physical ai": 30,
    "humanoid robot": 30,
    "humanoid robotics": 30,
    "robot manipulation": 30,
    "robot navigation": 25,
    "robot perception": 25,
    "vision-language-action": 30,
    "vision language action": 30,
    "vla model": 30,

    "computer vision": 25,
    "object detection": 25,
    "semantic segmentation": 25,
    "visual slam": 30,
    "3d vision": 25,

    "edge ai": 30,
    "edge inference": 25,
    "edge computing": 20,
    "nvidia jetson": 30,
    "jetson orin": 30,
    "jetson nano": 30,
    "tensorrt": 25,

    "fine-tuning": 25,
    "fine tuning": 25,
    "lora": 20,
    "qlora": 25,
    "peft": 20,
    "rlhf": 20,

    "retrieval augmented generation": 25,
    "rag": 15,

    "multimodal ai": 25,
    "vision language model": 30,
    "vision-language model": 30,

    "reinforcement learning": 20,
    "robot learning": 25,

    "autonomous robot": 25,
    "autonomous drone": 25,
    "drone autonomy": 25,
}


MEDIUM_TERMS = {
    "robotics": 15,
    "robot": 8,
    "humanoid": 15,
    "computer vision": 20,
    "artificial intelligence": 8,
    "machine learning": 8,
    "deep learning": 8,
    "large language model": 15,
    "llm": 10,
    "transformer": 10,
    "multimodal": 12,
    "autonomous": 10,
    "drone": 8,
    "gpu": 5,
    "npu": 10,
    "cuda": 10,
    "onnx": 10,
    "pytorch": 8,
    "transformers": 8,
    "yolo": 15,
    "object detection": 20,
}


# Terms that usually indicate news outside our target domain.
NEGATIVE_TERMS = {
    "stock market",
    "stock price",
    "shares rise",
    "shares fall",
    "quarterly earnings",
    "earnings report",
    "revenue",
    "financial results",
    "lawsuit",
    "celebrity",
    "movie",
    "gaming",
    "sports",
}


# ============================================================
# SCORING
# ============================================================

def calculate_relevance_score(article: Article) -> int:
    """
    Calculate a 0-100 domain relevance score.

    Title matches receive higher importance than description matches.
    """

    title = (article.title or "").lower()
    description = (article.description or "").lower()

    score = 0

    # --------------------------------------------------------
    # Strong terms
    # --------------------------------------------------------

    for term, points in STRONG_TERMS.items():

        if term in title:
            score += points

        elif term in description:
            score += points // 2

    # --------------------------------------------------------
    # Medium terms
    # --------------------------------------------------------

    for term, points in MEDIUM_TERMS.items():

        if term in title:
            score += points

        elif term in description:
            score += points // 2

    # --------------------------------------------------------
    # Negative signals
    # --------------------------------------------------------

    for term in NEGATIVE_TERMS:

        if term in title:
            score -= 25

        elif term in description:
            score -= 10

    # --------------------------------------------------------
    # Cap score
    # --------------------------------------------------------

    score = max(0, min(score, 100))

    return score


# ============================================================
# RELEVANCE
# ============================================================

def is_relevant(
    article: Article,
    minimum_score: int = 40,
) -> bool:

    score = calculate_relevance_score(article)

    return score >= minimum_score


def filter_relevant_articles(
    articles: list[Article],
    minimum_score: int = 40,
) -> list[Article]:

    relevant = []

    for article in articles:

        score = calculate_relevance_score(article)

        if score >= minimum_score:
            relevant.append(article)

    return relevant
