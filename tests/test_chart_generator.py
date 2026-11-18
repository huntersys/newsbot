
from pathlib import Path

from videogenerator.chart_generator import ChartGenerator


def main():
    generator = ChartGenerator()

    output_dir = Path("output/chart_test")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Test 1: Explicit data
    generator.generate(
        prompt=(
            "AI technology adoption: "
            "Robotics: 25, "
            "Computer Vision: 40, "
            "Edge AI: 35"
        ),
        output_path=output_dir / "chart_with_data.png",
        title="AI TECHNOLOGY ADOPTION",
    )

    # Test 2: No numerical data
    generator.generate(
        prompt=(
            "Chart showing the AI video production "
            "pipeline with narration, visuals and subtitles."
        ),
        output_path=output_dir / "chart_without_data.png",
    )

    for file in output_dir.glob("*.png"):
        print(
            f"Created: {file} | "
            f"Exists: {file.exists()} | "
            f"Size: {file.stat().st_size}"
        )


if __name__ == "__main__":
    main()
