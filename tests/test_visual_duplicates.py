
from pathlib import Path

from videogenerator.models import Scene, VisualType
from videogenerator.visual_provider import VisualProvider


provider = VisualProvider(
    output_dir="output/visual_duplicate_test"
)

scenes = [
    Scene(
        scene_id=f"robot_scene_{i}",
        start_time=float(i * 10),
        duration=10.0,
        narration="Humanoid robots are advancing.",
        visual_type=VisualType.IMAGE,
        visual_prompt="Humanoid robot in robotics research laboratory",
    )
    for i in range(1, 4)
]

assets = provider.provide_all(scenes)

for asset in assets:
    print("\nScene:", asset.scene_id)
    print("Image:", asset.file_path)
    print("Exists:", Path(asset.file_path).exists())
    print("Source:", asset.source_url)
    print("License:", asset.license)
    print("Attribution:", asset.attribution)

    metadata_file = (
        Path(asset.file_path).parent / "attribution.json"
        if asset.file_path
        else None
    )

    print(
        "Attribution JSON:",
        metadata_file.exists() if metadata_file else False,
    )
