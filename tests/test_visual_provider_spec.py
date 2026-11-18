
from pathlib import Path

from videogenerator.models import (
    Scene,
    VisualDataPoint,
    VisualSpec,
    VisualType,
)
from videogenerator.visual_provider import VisualProvider


def main():
    provider = VisualProvider(
        output_dir="output/visual_spec_test"
    )

    # Test 1: Source-backed chart
    chart_scene = Scene(
        scene_id="chart_001",
        start_time=0,
        duration=15,
        narration="AI technology performance comparison.",
        visual_type=VisualType.CHART,
        visual_prompt="AI performance chart",
        visual_spec=VisualSpec(
            visual_type=VisualType.CHART,
            title="AI TECHNOLOGY COMPARISON",
            visual_prompt="AI performance comparison",
            data=[
                VisualDataPoint(
                    label="Robotics",
                    value=25,
                    source_id="source_001",
                ),
                VisualDataPoint(
                    label="Computer Vision",
                    value=40,
                    source_id="source_001",
                ),
            ],
            source_ids=["source_001"],
            data_sources=["https://example.com/report"],
        ),
    )

    chart_asset = provider.provide(chart_scene)

    assert Path(chart_asset.file_path).is_file()
    assert chart_asset.metadata["data_extracted"] is True
    assert len(chart_asset.metadata["data_points"]) == 2

    print("CHART TEST PASSED")
    print("Chart:", chart_asset.file_path)
    print("Metadata:", chart_asset.metadata)

    # Test 2: Structured robotics diagram
    diagram_scene = Scene(
        scene_id="diagram_001",
        start_time=15,
        duration=15,
        narration="The robot processes visual information.",
        visual_type=VisualType.DIAGRAM,
        visual_prompt="Robotics architecture",
        visual_spec=VisualSpec(
            visual_type=VisualType.DIAGRAM,
            title="ROBOTICS ARCHITECTURE",
            visual_prompt="Robot system architecture",
            components=[
                "Camera",
                "Perception",
                "Planning",
                "Motion Control",
            ],
            source_ids=["source_002"],
        ),
    )

    diagram_asset = provider.provide(diagram_scene)

    assert Path(diagram_asset.file_path).is_file()
    assert diagram_asset.metadata["placeholder"] is False
    assert diagram_asset.metadata["node_count"] == 4

    print("\nDIAGRAM TEST PASSED")
    print("Diagram:", diagram_asset.file_path)
    print("Metadata:", diagram_asset.metadata)

    print("\nALL VISUAL SPEC INTEGRATION TESTS PASSED")


if __name__ == "__main__":
    main()
