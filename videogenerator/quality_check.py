
import json
import shutil
import subprocess
from pathlib import Path
from typing import Optional

from videogenerator.models import ScenePlan


def get_media_info(file_path: str | Path) -> dict:
    """
    Read media metadata using FFprobe.
    """

    ffprobe_path = shutil.which("ffprobe")

    if ffprobe_path is None:
        raise RuntimeError(
            "FFprobe was not found. Install FFmpeg with: "
            "sudo apt install ffmpeg"
        )

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Media file not found: {path}")

    command = [
        ffprobe_path,
        "-v", "error",
        "-show_entries",
        "format=duration,size:stream=codec_type,codec_name,width,height",
        "-of", "json",
        str(path),
    ]

    result = subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
    )

    return json.loads(result.stdout)


def check_video(
    video_path: str | Path,
    subtitle_path: Optional[str | Path] = None,
    scene_plan: Optional[ScenePlan] = None,
    min_duration: Optional[float] = None,
    max_duration: Optional[float] = None,
) -> dict:
    """
    Perform automated quality checks on a rendered video.

    Returns:
        {
            "passed": bool,
            "checks": dict,
            "errors": list[str],
            "warnings": list[str],
            "duration": float,
        }
    """

    errors: list[str] = []
    warnings: list[str] = []
    checks: dict[str, bool] = {}

    video_file = Path(video_path)

    # 1. Check that the output file exists.
    checks["file_exists"] = video_file.exists()

    if not video_file.exists():
        return {
            "passed": False,
            "checks": checks,
            "errors": [f"Video file does not exist: {video_file}"],
            "warnings": warnings,
            "duration": 0.0,
        }

    # 2. Check file size.
    checks["file_not_empty"] = video_file.stat().st_size > 0

    if not checks["file_not_empty"]:
        errors.append("Video file is empty.")

    # 3. Read metadata.
    try:
        media_info = get_media_info(video_file)
    except Exception as exc:
        return {
            "passed": False,
            "checks": checks,
            "errors": errors + [f"FFprobe failed: {exc}"],
            "warnings": warnings,
            "duration": 0.0,
        }

    streams = media_info.get("streams", [])
    format_info = media_info.get("format", {})

    duration = float(format_info.get("duration", 0.0))

    video_streams = [
        stream for stream in streams
        if stream.get("codec_type") == "video"
    ]

    audio_streams = [
        stream for stream in streams
        if stream.get("codec_type") == "audio"
    ]

    # 4. Check video stream.
    checks["video_stream_exists"] = len(video_streams) > 0

    if not checks["video_stream_exists"]:
        errors.append("No video stream found.")

    # 5. Check audio stream.
    checks["audio_stream_exists"] = len(audio_streams) > 0

    if not checks["audio_stream_exists"]:
        errors.append("No audio stream found.")

    # 6. Check duration.
    checks["duration_valid"] = duration > 0

    if not checks["duration_valid"]:
        errors.append("Video duration is invalid.")

    if min_duration is not None and duration < min_duration:
        errors.append(
            f"Video is too short: {duration:.2f}s "
            f"(minimum: {min_duration:.2f}s)."
        )

    if max_duration is not None and duration > max_duration:
        errors.append(
            f"Video is too long: {duration:.2f}s "
            f"(maximum: {max_duration:.2f}s)."
        )

    # 7. Check subtitle file, if supplied.
    if subtitle_path is not None:
        subtitle_file = Path(subtitle_path)

        checks["subtitle_exists"] = subtitle_file.exists()

        if not subtitle_file.exists():
            errors.append(
                f"Subtitle file not found: {subtitle_file}"
            )
        elif subtitle_file.stat().st_size == 0:
            checks["subtitle_not_empty"] = False
            errors.append("Subtitle file is empty.")
        else:
            checks["subtitle_not_empty"] = True

    # 8. Compare duration with the planned scenes.
    if scene_plan is not None:
        planned_duration = scene_plan.total_duration

        checks["scene_plan_exists"] = planned_duration > 0

        if planned_duration <= 0:
            errors.append("Scene plan duration is invalid.")
        else:
            difference = abs(duration - planned_duration)

            checks["duration_matches_scene_plan"] = difference <= 2.0

            if difference > 2.0:
                warnings.append(
                    "Rendered duration differs from scene plan: "
                    f"video={duration:.2f}s, "
                    f"plan={planned_duration:.2f}s."
                )

    # 9. Final result.
    return {
        "passed": len(errors) == 0,
        "checks": checks,
        "errors": errors,
        "warnings": warnings,
        "duration": duration,
    }
