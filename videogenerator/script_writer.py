
import json
import logging
import re

from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL
from videogenerator.models import (
    StoryBrief,
    VideoScript,
    VideoLanguage,
    ScriptSegment,
    VisualDataPoint,
)


logger = logging.getLogger(__name__)

TARGET_DURATION_MINUTES = 6
TARGET_WORDS = {
    VideoLanguage.ENGLISH: (750, 950),
    VideoLanguage.UZBEK: (650, 850),
}


SCRIPT_SYSTEM_PROMPT = """
You are a professional AI technology YouTube scriptwriter.

You create engaging, technically accurate AI News Explainer videos.

Topics include:
- Physical AI
- Robotics and humanoid robots
- Computer vision
- Edge AI
- LLMs and VLMs
- Multimodal AI
- Fine-tuning and LoRA
- RAG and AI agents
- Deep learning
- Autonomous systems

Your script must be educational, engaging and technically precise.

STRICT FACTUAL RULES:

1. Use only facts supplied in the research brief.
2. Never invent statistics, dates, benchmarks or specifications.
3. Never present speculation as confirmed information.
4. Clearly distinguish confirmed facts from implications.
5. Do not invent quotations or statements from companies.
6. Do not add unsupported numerical chart data.
7. Do not create a source ID unless it exists in the research brief.
8. Avoid repetitive introductions and generic filler.

VIDEO STRUCTURE:

1. Hook
2. Background and context
3. What happened?
4. Technical explanation
5. Why it matters
6. Challenges and limitations
7. Conclusion

Return ONLY valid JSON.
"""


def _extract_json(content: str) -> dict:
    content = content.strip()

    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE,
    )

    content = re.sub(r"\s*```$", "", content)

    return json.loads(content)


class NewsScriptWriter:
    def __init__(self) -> None:
        if not GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is missing from the .env file."
            )

        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL

    def generate(
        self,
        brief: StoryBrief,
        language: VideoLanguage,
    ) -> VideoScript:
        """
        Generate a structured video script in the requested language.
        """

        min_words, max_words = TARGET_WORDS[language]

        sources = [
            {
                "source_id": f"source_{index:03d}",
                "title": source.title,
                "url": str(source.url),
                "publisher": source.publisher,
            }
            for index, source in enumerate(brief.sources, start=1)
        ]

        prompt = f"""
Create a YouTube AI News Explainer script.

LANGUAGE:
{"English" if language == VideoLanguage.ENGLISH else "Uzbek (Latin alphabet)"}

TARGET DURATION:
Approximately {TARGET_DURATION_MINUTES} minutes.

TARGET WORD COUNT:
{min_words}-{max_words} words.

RESEARCH BRIEF:

Title:
{brief.title}

Topic:
{brief.topic}

Summary:
{brief.summary}

Key facts:
{json.dumps(brief.key_facts, ensure_ascii=False, indent=2)}

Uncertainty notes:
{json.dumps(brief.uncertainty_notes, ensure_ascii=False, indent=2)}

Available sources:
{json.dumps(sources, ensure_ascii=False, indent=2)}

Return this JSON structure:

{{
  "title": "Video title",
  "description": "YouTube description",
  "segments": [
    {{
      "segment_id": "segment_001",
      "narration": "Narration text",
      "estimated_duration": 45,
      "visual_description": "Visual scene description",
      "visual_title": "Visual title",
      "visual_data": [
        {{
          "label": "Metric name",
          "value": 25,
          "source_id": "source_001"
        }}
      ],
      "visual_components": [
        "Camera",
        "Perception",
        "Planning",
        "Motion Control"
      ],
      "source_ids": ["source_001"],
      "data_sources": ["https://example.com/article"]
    }}
  ]
}}

IMPORTANT:

- Create approximately 8-12 meaningful segments.
- Each segment should have narration and a useful visual description.
- estimated_duration must be in seconds.
- visual_data must contain ONLY explicit numerical facts from the research brief.
- Every visual_data source_id must match an available source ID.
- If no verified numerical data exists, use an empty visual_data array.
- visual_components must contain only explicitly described workflow or architecture components.
- Do not invent components.
- source_ids must refer only to available source IDs.
- data_sources must contain only URLs from available sources.
- Do not create a chart merely to fill the video.
- Narration must be natural and suitable for voice-over.
- Avoid repeating the same information across segments.
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": SCRIPT_SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0.4,
            max_tokens=7000,
        )

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("Groq returned an empty script.")

        try:
            result = _extract_json(content)
        except Exception as exc:
            logger.error("Script JSON parsing failed: %s", content)
            raise ValueError(
                "Could not parse the generated script as JSON."
            ) from exc

        segments = []

        valid_source_ids = {
            source["source_id"] for source in sources
        }

        valid_source_urls = {
            source["url"] for source in sources
        }

        for item in result.get("segments", []):
            valid_data = []

            for point in item.get("visual_data", []):
                if point.get("source_id") not in valid_source_ids:
                    continue

                valid_data.append(
                    VisualDataPoint(
                        label=point["label"],
                        value=float(point["value"]),
                        source_id=point["source_id"],
                    )
                )

            source_ids = [
                source_id
                for source_id in item.get("source_ids", [])
                if source_id in valid_source_ids
            ]

            data_sources = [
                url
                for url in item.get("data_sources", [])
                if url in valid_source_urls
            ]

            segments.append(
                ScriptSegment(
                    segment_id=item["segment_id"],
                    narration=item["narration"],
                    estimated_duration=float(
                        item["estimated_duration"]
                    ),
                    visual_description=item["visual_description"],
                    visual_title=item.get("visual_title"),
                    visual_data=valid_data,
                    visual_components=item.get(
                        "visual_components", []
                    ),
                    source_ids=source_ids,
                    data_sources=data_sources,
                )
            )

        if not segments:
            raise ValueError(
                "The generated script contains no segments."
            )

        return VideoScript(
            article_id=brief.article_id,
            language=language,
            title=result["title"],
            description=result.get("description", ""),
            segments=segments,
        )
