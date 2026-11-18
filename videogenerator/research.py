
import logging
import re
from typing import Optional

import trafilatura
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup
from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL
from database import Article
from videogenerator.models import StoryBrief, NewsSource


logger = logging.getLogger(__name__)

MIN_ARTICLE_TEXT_LENGTH = 300
MAX_ARTICLE_TEXT_LENGTH = 18000


RESEARCH_SYSTEM_PROMPT = """
You are a professional technology news researcher.

Your domain includes:
- Physical AI and embodied AI
- Robotics and humanoid robots
- Computer vision and visual SLAM
- Edge AI and NVIDIA Jetson
- LLMs, VLMs and multimodal AI
- Fine-tuning, LoRA and QLoRA
- RAG and AI agents
- Deep learning and reinforcement learning
- Autonomous systems and drones
- AI research and infrastructure

Your task is to analyze the supplied article and produce
a factual research brief.

STRICT FACTUAL RULES:

1. Never invent facts, statistics, dates, quotations,
   technical specifications or company announcements.

2. Every numerical fact must be explicitly supported
   by the supplied article text.

3. Do not confuse predictions, targets and measured results.

4. Clearly identify uncertainty and missing information.

5. Do not treat unsupported statements as confirmed facts.

6. Use only the supplied article as the factual basis.
   Do not pretend to have independently verified claims.

7. Keep facts concise and technically accurate.

Return ONLY valid JSON with this structure:

{
  "topic": "main technical topic",
  "summary": "factual summary",
  "key_facts": [
    "fact 1",
    "fact 2"
  ],
  "uncertainty_notes": [
    "uncertainty or missing information"
  ]
}
"""


def extract_article_text(url: str) -> Optional[str]:
    """
    Download and extract the main article text.
    Returns None if extraction fails.
    """

    try:
        downloaded = trafilatura.fetch_url(url)

        if not downloaded:
            logger.warning("Could not download article: %s", url)
            return None

        text = trafilatura.extract(
            downloaded,
            include_comments=False,
            include_tables=True,
            favor_precision=True,
        )

        if not text:
            return None

        text = re.sub(r"\n{3,}", "\n\n", text).strip()

        if len(text) < MIN_ARTICLE_TEXT_LENGTH:
            logger.warning(
                "Extracted article text is too short: %s characters",
                len(text),
            )
            return None

        return text[:MAX_ARTICLE_TEXT_LENGTH]

    except Exception:
        logger.exception("Article extraction failed: %s", url)
        return None


def _parse_json_response(content: str) -> dict:
    """
    Parse JSON returned by the LLM.
    Handles optional Markdown code fences.
    """

    import json

    content = content.strip()

    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE,
    )

    content = re.sub(r"\s*```$", "", content)

    return json.loads(content)


class NewsResearcher:
    def __init__(self) -> None:
        if not GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is missing from the .env file."
            )

        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL

    def research(self, article: Article) -> StoryBrief:
        """
        Analyze one news article and return a StoryBrief.
        """

        article_text = extract_article_text(article.url)

        if article_text:
            content = article_text
            extraction_note = "Full article text extracted."
        else:
            content = article.description or ""

            if len(content.strip()) < 50:
                raise ValueError(
                    "Could not extract article text and "
                    "article description is insufficient."
                )

            extraction_note = (
                "Full article extraction failed. "
                "Research is based only on the available description."
            )

        prompt = f"""
Analyze this AI technology news article.

ARTICLE TITLE:
{article.title}

PUBLISHER:
{article.source}

PUBLICATION DATE:
{article.published or "Unknown"}

EXTRACTION STATUS:
{extraction_note}

ARTICLE CONTENT:
{content}

Return the required JSON structure.

Additional requirements:

- topic should identify the specific technical subject.
- summary should explain what happened and why it matters.
- key_facts should contain only explicit article-supported facts.
- uncertainty_notes should identify missing evidence,
  unclear claims and unavailable technical details.
- Do not invent numerical data.
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": RESEARCH_SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0,
            max_tokens=1800,
        )

        message = response.choices[0].message.content

        if not message:
            raise RuntimeError("Groq returned an empty response.")

        try:
            result = _parse_json_response(message)
        except Exception as exc:
            logger.error("Research JSON parsing failed: %s", message)
            raise ValueError(
                "Could not parse the research response as JSON."
            ) from exc

        return StoryBrief(
            article_id=getattr(article, "id", 0) or 0,
            title=article.title,
            topic=result.get("topic", "AI Technology"),
            summary=result.get("summary", ""),
            key_facts=result.get("key_facts", []),
            sources=[
                NewsSource(
                    title=article.title,
                    url=article.url,
                    publisher=article.source,
                )
            ],
            uncertainty_notes=[
                extraction_note,
                *result.get("uncertainty_notes", []),
            ],
        )
