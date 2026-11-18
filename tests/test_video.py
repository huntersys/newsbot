
from pathlib import Path

from videogenerator.models import (
    ScriptSegment,
    VideoLanguage,
    VideoScript,
)
from videogenerator.orchestrator import VideoOrchestrator


def main() -> None:
    script = VideoScript(
        article_id=999,
        language=VideoLanguage.ENGLISH,
        title="AI News Explainer - Test",
        description="A short test of the AI News video pipeline.",
        segments=[
            ScriptSegment(
                segment_id="segment_001",
                narration=(
                    "Welcome to AI News Explainer. "
                    "Today, we are testing our automated video pipeline."
                ),
                estimated_duration=10.0,
                visual_description=(
                    "A realistic humanoid robot working "
                    "inside a modern robotics laboratory."
                ),
            ),
            ScriptSegment(
                segment_id="segment_002",
                narration=(
                    "Our system combines narration, visuals, "
                    "and subtitles into one video."
                ),
                estimated_duration=10.0,
                visual_description=(
                    "chart showing the AI video production pipeline "
                    "with narration, visual assets, rendering and subtitles."
                ),
            ),
        ],
    )

    orchestrator = VideoOrchestrator()

    output_path = orchestrator.create_video(
        script=script,
        output_path="output/test_ai_news.mp4",
    )

    print(f"Video created successfully: {output_path}")


if __name__ == "__main__":
    main()
