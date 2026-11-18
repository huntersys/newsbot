
from pathlib import Path

from videogenerator.models import Scene, VisualType
from videogenerator.visual_provider import VisualProvider


provider = VisualProvider(
    output_dir="output/visuals_test"
)

scene = Scene(
    scene_id="robot_test_001",
    start_time=0.0,
    duration=10.0,
    narration="Humanoid robots are learning to interact with humans.",
    visual_type=VisualType.IMAGE,
    visual_prompt="Humanoid robot working in a robotics research laboratory",
)

asset = provider.provide(scene)

print("Scene:", asset.scene_id)
print("Image:", asset.file_path)
print("Exists:", Path(asset.file_path).exists())
print("Source:", asset.source_url)
print("License:", asset.license)
print("Attribution:", asset.attribution)
print("Metadata:", asset.metadata)
