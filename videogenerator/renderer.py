
import shutil
import subprocess
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

from videogenerator.models import ScenePlan, VisualType
from videogenerator.visual_provider import VisualProvider


VIDEO_WIDTH = 1920
VIDEO_HEIGHT = 1080
FPS = 30


def get_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]

    for font_path in font_paths:
        if Path(font_path).exists():
            return ImageFont.truetype(font_path, size)

    return ImageFont.load_default()


def wrap_text(
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
    draw: ImageDraw.ImageDraw,
) -> list[str]:
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = f"{current_line} {word}".strip()
        text_width = draw.textbbox(
            (0, 0), test_line, font=font
        )[2]

        if text_width <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines


def create_scene_image(
    narration: str,
    visual_description: str,
    output_path: Path,
) -> None:
    """Create a fallback placeholder image."""

    image = Image.new(
        "RGB",
        (VIDEO_WIDTH, VIDEO_HEIGHT),
        color=(18, 35, 55),
    )

    draw = ImageDraw.Draw(image)

    title_font = get_font(48)
    narration_font = get_font(58)
    description_font = get_font(32)

    draw.text(
        (100, 90),
        "AI NEWS EXPLAINER",
        font=title_font,
        fill=(100, 210, 230),
    )

    description_lines = wrap_text(
        visual_description,
        description_font,
        VIDEO_WIDTH - 200,
        draw,
    )

    y_position = 220

    for line in description_lines[:4]:
        draw.text(
            (100, y_position),
            line,
            font=description_font,
            fill=(190, 205, 220),
        )
        y_position += 48

    narration_lines = wrap_text(
        narration,
        narration_font,
        VIDEO_WIDTH - 240,
        draw,
    )

    line_height = 80
    total_text_height = len(narration_lines) * line_height
    y_position = max(
        350,
        (VIDEO_HEIGHT - total_text_height) // 2,
    )

    for line in narration_lines:
        draw.text(
            (120, y_position),
            line,
            font=narration_font,
            fill=(255, 255, 255),
        )
        y_position += line_height

    image.save(output_path)




def add_attribution_overlay(
    input_path: Path,
    output_path: Path,
    attribution: str,
    license_name: str,
) -> None:
    """
    Add a small attribution footer to an image.
    Original image remains unchanged.
    """

    with Image.open(input_path) as source:
        image = source.convert("RGB")

    draw = ImageDraw.Draw(image)
    font = get_font(25)

    parts = []

    if attribution:
        parts.append(f"Image: {attribution}")

    if license_name:
        parts.append(f"License: {license_name}")

    parts.append("Source: Wikimedia Commons")

    text = " | ".join(parts)

    footer_height = 65
    y_position = image.height - footer_height

    # Semi-transparent dark footer.
    overlay = Image.new(
        "RGBA",
        image.size,
        (0, 0, 0, 0),
    )

    overlay_draw = ImageDraw.Draw(overlay)

    overlay_draw.rectangle(
        (0, y_position, image.width, image.height),
        fill=(0, 0, 0, 190),
    )

    image = Image.alpha_composite(
        image.convert("RGBA"),
        overlay,
    )

    draw = ImageDraw.Draw(image)

    draw.text(
        (35, y_position + 18),
        text[:180],
        font=font,
        fill=(255, 255, 255, 255),
    )

    image.convert("RGB").save(
        output_path,
        quality=92,
    )



def run_ffmpeg(command: list[str]) -> None:
    """Execute FFmpeg and show useful errors."""

    try:
        subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            "FFmpeg failed:\n"
            f"{error.stderr[-4000:]}"
        ) from error


def render_video(
    scene_plan: ScenePlan,
    output_path: str,
    audio_path: str,
    subtitle_path: str,
) -> str:
    """
    Render scenes using VisualProvider assets.

    Existing audio, subtitle and FFmpeg workflow is preserved.
    """

    ffmpeg_path = shutil.which("ffmpeg")

    if ffmpeg_path is None:
        raise RuntimeError(
            "FFmpeg not found. Install with: "
            "sudo apt install ffmpeg"
        )

    if not scene_plan.scenes:
        raise ValueError("Scene plan contains no scenes.")

    audio_file = Path(audio_path).resolve()
    subtitle_file = Path(subtitle_path).resolve()

    if not audio_file.is_file():
        raise FileNotFoundError(
            f"Audio file not found: {audio_file}"
        )

    if not subtitle_file.is_file():
        raise FileNotFoundError(
            f"Subtitle file not found: {subtitle_file}"
        )

    output_file = Path(output_path).resolve()
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        # Generate visual assets for scenes.
        visual_provider = VisualProvider(
            output_dir=str(temp_path / "visuals")
        )

        scene_video_paths = []
        attribution_records = []

        for index, scene in enumerate(
            scene_plan.scenes, start=1
        ):
            if scene.duration <= 0:
                raise ValueError(
                    f"Invalid duration in {scene.scene_id}"
                )

            image_path = temp_path / f"scene_{index:03d}.png"
            video_path = temp_path / f"scene_{index:03d}.mp4"

            # Ask VisualProvider for the scene visual.
            asset = visual_provider.provide(scene)

            #  debugging: print asset details
            print("\n========== VISUAL DEBUG ==========")
            print("Scene ID:", scene.scene_id)
            print("Scene visual type:", scene.visual_type)
            print("Asset visual type:", asset.visual_type)
            print("File:", asset.file_path)
            print("Source:", asset.source_url)
            print("License:", asset.license)
            print("Attribution:", asset.attribution)
            print("Metadata:", asset.metadata)
            print("==================================\n")

            # Collect source and license information.
            if asset.source_url or asset.attribution or asset.license:
                attribution_records.append({
                    "scene_id": scene.scene_id,
                    "visual_type":asset.visual_type.value,                           # str(asset.visual_type),
                    "source": asset.source_url,
                    "license": asset.license,
                    "attribution": asset.attribution,
                    "license_url": asset.metadata.get("license_url"),
                    "image_title": asset.metadata.get("image_title"),
    })

            # Current provider creates image assets.
            # AI_VIDEO is not connected yet.
            asset_path = (
                Path(asset.file_path)
                if asset.file_path
                else None
            )

            supported_image_types = {
                VisualType.IMAGE,
                VisualType.DIAGRAM,
                VisualType.CHART,
                VisualType.MOTION_GRAPHIC,
            }

            if (
                asset_path
                and asset_path.is_file()
                and asset.visual_type in supported_image_types
            ):
                scene_image = asset_path

                if asset.source_url or asset.attribution or asset.license:
                    attributed_image = (
                        temp_path / f"attributed_{index:03d}.jpg"
                    )

                    add_attribution_overlay(
                        input_path=scene_image,
                        output_path=attributed_image,
                        attribution=asset.attribution or "Unknown",
                        license_name=asset.license or "License not specified",
                    )

                    scene_image = attributed_image
            else:
                # Fallback for missing assets or AI_VIDEO.
                create_scene_image(
                    narration=scene.narration,
                    visual_description=scene.visual_prompt,
                    output_path=image_path,
                )
                scene_image = image_path

            # Render one scene as an MP4 clip.
            command = [
                ffmpeg_path,
                "-y",
                "-loop", "1",
                "-i", str(scene_image),
                "-t", str(scene.duration),
                "-r", str(FPS),
                "-vf",
                (
                    f"scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}:"
                    "force_original_aspect_ratio=increase,"
                    f"crop={VIDEO_WIDTH}:{VIDEO_HEIGHT},"
                    "format=yuv420p"
                ),
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "23",
                "-an",
                str(video_path),
            ]

            run_ffmpeg(command)
            scene_video_paths.append(video_path)

        # Create concat manifest.
        concat_file = temp_path / "concat.txt"

        with concat_file.open(
            "w", encoding="utf-8"
        ) as file:
            for video_path in scene_video_paths:
                file.write(
                    f"file '{video_path.as_posix()}'\n"
                )

        # Escape subtitle path for FFmpeg filter.
        subtitle_filter_path = (
            subtitle_file.as_posix()
            .replace("\\", "\\\\")
            .replace(":", "\\:")
            .replace("'", "\\'")
            .replace(",", "\\,")
            .replace("[", "\\[")
            .replace("]", "\\]")
        )

        # Combine video, voiceover and subtitles.
        concat_command = [
            ffmpeg_path,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-i", str(audio_file),
            "-vf", f"subtitles='{subtitle_filter_path}'",
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "23",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            "-movflags", "+faststart",
            str(output_file),
        ]

        run_ffmpeg(concat_command)

    if not output_file.is_file() or output_file.stat().st_size == 0:
        raise RuntimeError("Video output was not created correctly.")


    attribution_file = output_file.with_suffix(
    ".attributions.json"
)

    attribution_file.write_text(
        json.dumps(
            attribution_records,
            ensure_ascii=False,
            indent=4,
        ),
        encoding="utf-8",
    )

    print(
        "Attribution manifest:",
        attribution_file,
    )

    return str(output_file)
