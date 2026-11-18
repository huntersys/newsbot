
from videogenerator.models import (
    ScriptSegment,
    VideoLanguage,
    VideoScript,
    VisualDataPoint,
)
from videogenerator.scene_planner import build_scene_plan


def main():
    script = VideoScript(
        article_id=1001,
        language=VideoLanguage.ENGLISH,
        title="Humanoid Robotics Research",
        description="Testing structured visual planning",
        segments=[
            ScriptSegment(
                segment_id="segment_001",
                narration="The robot uses several processing stages.",
                estimated_duration=15,
                visual_description=(
                    "Workflow: Camera -> Perception -> "
                    "Planning -> Motion Control"
                ),
                visual_title="ROBOTICS SYSTEM ARCHITECTURE",
                visual_components=[
                    "Camera",
                    "Perception",
                    "Planning",
                    "Motion Control",
                ],
                source_ids=["source_001"],
            ),
            ScriptSegment(
                segment_id="segment_002",
                narration="The report provides performance figures.",
                estimated_duration=12,
                visual_description="Chart showing reported performance data",
                visual_title="REPORTED PERFORMANCE",
                visual_data=[
                    VisualDataPoint(
                        label="Model A",
                        value=85.5,
                        source_id="source_001",
                    ),
                    VisualDataPoint(
                        label="Model B",
                        value=91.2,
                        source_id="source_001",
                    ),
                ],
                source_ids=["source_001"],
                data_sources=[
                    "https://example.com/research-report"
                ],
            ),
        ],
    )

    plan = build_scene_plan(script)

    for scene in plan.scenes:
        spec = scene.visual_spec
        if spec is None:
            raise ValueError(
            f"VisualSpec missing for {scene.scene_id}"
        )

        print("\nSCENE:", scene.scene_id)
        print("TYPE:", scene.visual_type)
        print("TITLE:", spec.title)
        print("PROMPT:", spec.visual_prompt)
        print("COMPONENTS:", spec.components)
        print(
            "DATA:",
            [
                (item.label, item.value, item.source_id)
                for item in spec.data
            ],
        )
        print("SOURCE IDS:", spec.source_ids)
        print("DATA SOURCES:", spec.data_sources)

    assert plan.scenes[0].visual_spec is not None
    assert plan.scenes[1].visual_spec is not None

    assert len(plan.scenes[0].visual_spec.components) == 4
    assert len(plan.scenes[1].visual_spec.data) == 2

    print("\nVISUAL SPEC TEST PASSED")


if __name__ == "__main__":
    main()
