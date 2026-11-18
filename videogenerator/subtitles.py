
from pathlib import Path

from videogenerator.models import ScenePlan


def format_srt_timestamp(seconds: float) -> str:
    """
    Convert seconds into SRT timestamp format:
    HH:MM:SS,mmm
    """

    total_milliseconds = round(seconds * 1000)

    hours = total_milliseconds // 3_600_000
    total_milliseconds %= 3_600_000

    minutes = total_milliseconds // 60_000
    total_milliseconds %= 60_000

    whole_seconds = total_milliseconds // 1000
    milliseconds = total_milliseconds % 1000

    return (
        f"{hours:02d}:"
        f"{minutes:02d}:"
        f"{whole_seconds:02d},"
        f"{milliseconds:03d}"
    )


def generate_srt(
    scene_plan: ScenePlan,
    output_path: str,
) -> str:
    """
    Generate an SRT subtitle file from a scene plan.
    Each scene's narration is displayed for that scene's duration.
    """

    if not scene_plan.scenes:
        raise ValueError("Scene plan contains no scenes.")

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    subtitle_blocks: list[str] = []

    for index, scene in enumerate(scene_plan.scenes, start=1):
        start_time = scene.start_time
        end_time = scene.start_time + scene.duration

        narration = scene.narration.strip()

        if not narration:
            continue

        block = (
            f"{index}\n"
            f"{format_srt_timestamp(start_time)} --> "
            f"{format_srt_timestamp(end_time)}\n"
            f"{narration}\n"
        )

        subtitle_blocks.append(block)

    srt_content = "\n".join(subtitle_blocks)

    output_file.write_text(
        srt_content,
        encoding="utf-8",
    )

    return str(output_file.resolve())
