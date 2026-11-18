
from videogenerator.models import (
    ScriptSegment,
    VideoLanguage,
    VideoScript,
)
from videogenerator.scene_planner import build_scene_plan
from videogenerator.subtitles import generate_srt

script = VideoScript(
    article_id=1,
    language=VideoLanguage.ENGLISH,
    title="AI News Test",
    description="Subtitle test",
    segments=[
        ScriptSegment(
            segment_id="segment_1",
            narration="Artificial intelligence is changing the world.",
            estimated_duration=5,
            visual_description="A futuristic AI image",
        ),
        ScriptSegment(
            segment_id="segment_2",
            narration="AI models are becoming more powerful.",
            estimated_duration=5,
            visual_description="A chart showing AI growth statistics",
        ),
    ],
)

scene_plan = build_scene_plan(script)

output = generate_srt(
    scene_plan,
    "output/test_video.srt",
)

print("Subtitle file created:", output)

with open(output, encoding="utf-8") as file:
    print(file.read())
