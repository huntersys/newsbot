import os
from urllib.parse import urlencode
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import urlencode


KST = ZoneInfo("Asia/Seoul")


from dotenv import load_dotenv
load_dotenv()

print("config loaded")


# =========================
# Telegram
# =========================

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "openai/gpt-oss-120b"


## ============================================================
# News Domain
# ============================================================

NEWS_KEYWORDS = [
    "physical AI",
    "humanoid robot",
    "robotics",
    "robot manipulation",
    "robot navigation",
    "robot perception",
    "computer vision",
    "object detection",
    "visual SLAM",
    "vision language model",    
    "vision-language-action",
    "edge AI",
    "edge inference",
    "NVIDIA Jetson",
    "TensorRT",
    "LLM",
    "large language model",
    "fine tuning",
    "fine-tuning",
    "LoRA",
    "QLoRA",
    "RAG",
    "AI agent",
    "multimodal AI",
    "reinforcement learning",
    "autonomous robot",
    "autonomous drone",
]


RSS_QUERY = [
        # 🤖 Physical AI
        (
        '"physical AI" OR '
        '"embodied AI" OR '
        '"world model"'
        ),

        # 🤖 Robotics
        (
            '"humanoid robot" OR '
            'robotics OR '
            '"robot manipulation" OR '
            '"robot navigation" OR '
            '"robot perception"'
        ),

        # 👁️ Computer Vision
        (
            '"computer vision" OR '
            '"object detection" OR '
            '"visual SLAM" OR '
            'YOLO'
        ),

        # 🧠 Vision-Language / VLA
        (
            '"vision language model" OR '
            '"vision-language-action" OR '
            '"multimodal AI"'
        ),

        # ⚡ Edge AI
        (
            '"edge AI" OR '
            '"edge inference" OR '
            '"NVIDIA Jetson" OR '
            'TensorRT'
        ),

        # 🧠 LLM
        (
            'LLM OR '
            '"large language model" OR '
            '"foundation model"'
        ),

        # 🔧 Fine-tuning
        (
            '"fine tuning" OR '
            '"fine-tuning" OR '
            'LoRA OR '
            'QLoRA'
        ),

        # 📚 RAG / AI Agents
        (
            'RAG OR '
            '"retrieval augmented generation" OR '
            '"AI agent" OR '
            '"agentic AI"'
        ),

        # 🎓 AI Research
        (
            '"reinforcement learning" OR '
            '"deep learning" OR '
            '"machine learning"'
        ),

        # 🚁 Autonomous Systems
        (
            '"autonomous robot" OR '
            '"autonomous drone" OR '
            '"autonomous systems"'
        ),

        ]
# ============================================================
# Google News RSS
# ============================================================
def build_rss_url(rss_query, days_back: int = 7):

    today = datetime.now(KST).date()

    start_date = today - timedelta(
        days=days_back
    )

    end_date = today + timedelta(
        days=1
    )

 


    RSS_PARAMS = {
        "q": rss_query,
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
    }


    RSS_URL = (
        "https://news.google.com/rss/search?"
        + urlencode(RSS_PARAMS)
    )

    return RSS_URL


# ============================================================
# Scheduler
# ============================================================

SCAN_INTERVAL_MINUTES = 15