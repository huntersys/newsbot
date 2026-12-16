
import json
import logging
import re

from groq import Groq
from pydantic import ValidationError

from config import GROQ_API_KEY, GROQ_MODEL
from processing.news_models import BilingualNews


logger = logging.getLogger(__name__)

MAX_ARTICLE_LENGTH = 18000


SYSTEM_PROMPT = """
You are a professional AI technology news editor.

Create informative bilingual news posts in English and Uzbek.
The reader should understand the main news and its important details
without needing to read the original article.

Coverage includes:
- Physical AI
- Robotics and humanoid robots
- Computer vision
- Edge AI
- LLMs and VLMs
- Multimodal AI
- Fine-tuning and LoRA
- RAG and AI agents
- Deep learning and reinforcement learning
- Autonomous systems and drones
- AI research and open-source AI

FACTUAL RULES:
1. Use only information explicitly supported by the article.
2. Never invent or infer facts, statistics, dates, names, features,
   announcements, or company claims.
3. Do not add outside knowledge.
4. Preserve important qualifications, limitations, and context.
5. English and Uzbek must communicate the same information.
6. Write natural, professional Uzbek. Preserve technical terms when appropriate.
7. Do not exaggerate or use promotional language.

CONTENT REQUIREMENTS:

For each language:
- Title: clearly state the main news.
- Summary: explain the main event and its important details.
- Include who is involved, what happened, and relevant how/when/where details
  when the article provides them.
- Preserve important numbers, technical details, results, and next steps.
- Include the reason or significance only when supported by the article.
- Do not add generic background or repeat the same information.

LENGTH:
- Title: maximum 15 words.
- Summary: usually 3-5 informative sentences.
  Use more sentences when necessary to preserve important information.
  Do not add filler to reach a sentence count.
- Why it matters: 1 concise sentence, or an empty string if unsupported.
- Key facts: up to 5 short facts, only when they add important details
  not already clearly stated in the summary.
- Categories: select only relevant categories.

Return only valid JSON matching the requested structure.
"""


def _extract_json(text: str) -> dict:
    text = text.strip()

    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )

    text = re.sub(r"\s*```$", "", text)

    return json.loads(text)


def summarize_article(article_text: str) -> BilingualNews:
    """
    Generate English and Uzbek short news from article text.
    """

    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing.")

    if not article_text or len(article_text.strip()) < 300:
        raise ValueError("Article text is too short.")

    article_text = article_text.strip()[:MAX_ARTICLE_LENGTH]

    client = Groq(api_key=GROQ_API_KEY)

    prompt = f"""
Analyze the following article and create bilingual news.

ARTICLE TEXT:
<article>
{article_text}
</article>

Return this exact JSON structure:

{{
    "title_en": "",
    "summary_en": "",
    "why_it_matters_en": "",

    "title_uz": "",
    "summary_uz": "",
    "why_it_matters_uz": "",

    "key_facts": [],
    "categories": []
}}

Rules:
- Write an informative summary that communicates the article's main news
  and important details to a reader who has not read the article.
- Usually use 3-5 sentences, but use more if needed to preserve essential facts.
- Include relevant people or organizations, what happened, key details,
  numbers, technical information, results, and next steps when stated.
- Do not omit important details merely to make the summary shorter.
- Do not include filler, generic background, or repeated information.
- Why it matters must be supported by the article; otherwise use an empty string.
- Key facts: up to 5 additional important facts, without duplicating the summary.
- Categories: use relevant categories only.
- English and Uzbek must contain the same factual information.
- Do not invent information.
- Return complete valid JSON without Markdown.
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
        max_tokens=2500,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("Groq returned an empty response.")

    try:
        data = _extract_json(content)
        news = BilingualNews.model_validate(data)

    except (json.JSONDecodeError, ValidationError) as exc:
        logger.error("Invalid summarizer response: %s", content)
        raise ValueError(
            "Could not validate bilingual news response."
        ) from exc

    return news
