import json
import re

from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL
from database import Article


CATEGORIES = [
    "PHYSICAL_AI",
    "ROBOTICS",
    "HUMANOID", 
    "COMPUTER_VISION",
    "EDGE_AI",
    "LLM",
    "FINE_TUNING",
    "RAG",
    "VLM",
    "MULTIMODAL_AI",
    "AGENT_AI",
    "DEEP_LEARNING",
    "AUTONOMOUS_SYSTEMS",
    "DRONES",
    "AI_HARDWARE",
    "AI_INFRASTRUCTURE",
    "RESEARCH",
    "OPEN_SOURCE",
]


SYSTEM_PROMPT = """
You are an expert AI technology news classifier.

Our news channel focuses on:

- Physical AI
- Robotics
- Humanoid robots
- Computer vision
- Edge AI
- NVIDIA Jetson
- AI hardware
- LLMs
- VLMs
- Multimodal AI
- Fine-tuning
- LoRA / QLoRA / PEFT
- RAG
- AI agents
- Deep learning
- Reinforcement learning
- Autonomous systems
- Drones
- AI research
- Open-source AI

IMPORTANT:

Do NOT consider an article relevant simply because it mentions
AI, NVIDIA, robotics, or technology.

The article must contain meaningful technical, research,
product, engineering, deployment, or business information
directly related to our target domain.

For example:

Relevant:
- New humanoid robot manipulation model
- New NVIDIA Jetson edge AI optimization
- New computer vision model
- New VLA model for robots
- New LLM fine-tuning method
- New LoRA technique
- New RAG architecture
- New AI agent framework

Not relevant:
- NVIDIA stock price
- NVIDIA quarterly earnings
- General technology news
- Celebrity AI news
- AI-generated entertainment
- Generic company announcements
- Politics involving AI
- General smartphone news

Return ONLY valid JSON.
"""


def extract_json(text: str) -> dict:

    text = text.strip()

    # Remove markdown code fences if present
    text = re.sub(
        r"^```json\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )

    text = re.sub(
        r"^```\s*",
        "",
        text,
    )

    text = re.sub(
        r"\s*```$",
        "",
        text,
    )

    return json.loads(text)


def classify_article(article: Article) -> dict:

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY .env faylda topilmadi."
        )

    client = Groq(api_key=GROQ_API_KEY)

    prompt = f"""
Analyze this news article.

TITLE:
{article.title}

SOURCE:
{article.source}

DESCRIPTION:
{article.description}

Return exactly this JSON structure:

{{
  "relevant": true,
  "score": 0,
  "categories": [],
  "importance": "low",
  "reason": ""
}}

Rules:

score:
0-39   = irrelevant
40-69  = somewhat relevant
70-84  = relevant
85-100 = highly relevant

importance:
"low"
"medium"
"high"

categories must contain only categories from:

{CATEGORIES}

The score must reflect actual relevance to our domain,
not simply the presence of keywords.
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0,
        max_tokens=500,
    )

    content = response.choices[0].message.content

    try:
        result = extract_json(content)
    except Exception as e:

        print("❌ JSON parsing error:")
        print(content)

        return {
            "relevant": False,
            "score": 0,
            "categories": [],
            "importance": "low",
            "reason": f"JSON parsing failed: {e}",
        }

    return result