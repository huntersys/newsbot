
import re
from typing import Optional

from processing.news_models import BilingualNews


CATEGORY_HASHTAGS = {
    "PHYSICAL_AI": "#PhysicalAI",
    "ROBOTICS": "#Robotics",
    "HUMANOID": "#HumanoidRobots",
    "COMPUTER_VISION": "#ComputerVision",
    "EDGE_AI": "#EdgeAI",
    "LLM": "#LLM",
    "FINE_TUNING": "#FineTuning",
    "RAG": "#RAG",
    "VLM": "#VLM",
    "MULTIMODAL_AI": "#MultimodalAI",
    "AGENT_AI": "#AIAgents",
    "DEEP_LEARNING": "#DeepLearning",
    "AUTONOMOUS_SYSTEMS": "#AutonomousSystems",
    "DRONES": "#Drones",
    "AI_HARDWARE": "#AIHardware",
    "AI_INFRASTRUCTURE": "#AIInfrastructure",
    "RESEARCH": "#AIResearch",
    "OPEN_SOURCE": "#OpenSource",
}

DEFAULT_HASHTAGS = ["#AI", "#Technology", "#AINews"]


def generate_hashtags(
    news: BilingualNews,
    max_hashtags: int = 8,
) -> list[str]:
    """Generate concise, relevant Telegram hashtags."""

    hashtags = []
    seen = set()

    for category in news.categories:
        tag = CATEGORY_HASHTAGS.get(category.strip().upper())

        if tag and tag.lower() not in seen:
            hashtags.append(tag)
            seen.add(tag.lower())

    # Add general tags only when there are no category matches.
    if not hashtags:
        hashtags.extend(DEFAULT_HASHTAGS)

    return hashtags[:max_hashtags]


def format_hashtags(
    news: BilingualNews,
    max_hashtags: int = 8,
) -> str:
    """Return hashtags as a single Telegram-ready line."""

    return " ".join(generate_hashtags(news, max_hashtags))
