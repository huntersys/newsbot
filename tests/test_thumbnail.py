
from videogenerator.thumbnail import create_thumbnail


thumbnail_path = create_thumbnail(
    title="Humanoid Robots Are Changing the Future",
    output_path="output/thumbnail_test.jpg",
    category="PHYSICAL AI",
    source="AI News",
)

print("Thumbnail created:", thumbnail_path)
