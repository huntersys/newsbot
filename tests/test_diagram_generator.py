
from pathlib import Path

from PIL import Image

from videogenerator.diagram_generator import DiagramGenerator


def main():
    generator = DiagramGenerator()

    output_dir = Path("output/diagram_test")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Test 1: AI video workflow
    workflow_prompt = (
        "Workflow: "
        "News Research -> "
        "Script Generation -> "
        "Voice Generation -> "
        "Visual Generation -> "
        "Video Rendering -> "
        "YouTube Publishing"
    )

    workflow_path = generator.generate(
        prompt=workflow_prompt,
        output_path=output_dir / "ai_video_workflow.png",
        title="AI VIDEO PRODUCTION WORKFLOW",
    )

    # Test 2: Robotics architecture
    robotics_prompt = (
        "Components: "
        "Camera, "
        "Perception, "
        "Planning, "
        "Motion Control"
    )

    robotics_path = generator.generate(
        prompt=robotics_prompt,
        output_path=output_dir / "robotics_architecture.png",
        title="ROBOTICS SYSTEM ARCHITECTURE",
    )

    # Test 3: Missing structure
    missing_path = generator.generate(
        prompt="A modern humanoid robot in a laboratory.",
        output_path=output_dir / "missing_structure.png",
    )

    for path in [
        workflow_path,
        robotics_path,
        missing_path,
    ]:
        image = Image.open(path)

        print(
            f"Created: {path} | "
            f"Exists: {Path(path).exists()} | "
            f"Size: {image.size} | "
            f"Bytes: {Path(path).stat().st_size}"
        )


if __name__ == "__main__":
    main()
