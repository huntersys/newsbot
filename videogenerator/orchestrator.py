
import shutil
import subprocess
from pathlib import Path

from videogenerator.models import VideoScript
from videogenerator.scene_planner import build_scene_plan
from videogenerator.subtitles import generate_srt
from videogenerator.tts import EdgeTTSProvider
from videogenerator.renderer import render_video


class VideoOrchestrator:
    """
    Coordinates the video generation pipeline:
    script -> scene plan -> TTS -> subtitles -> renderer.
    """

    def __init__(self) -> None:
        self.tts_provider = EdgeTTSProvider()

    def create_video(
        self,
        script: VideoScript,
        output_path: str,
    ) -> str:
        if not script.segments:
            raise ValueError("Video script contains no segments.")

        output_file = Path(output_path).resolve()
        output_file.parent.mkdir(parents=True, exist_ok=True)

        work_dir = output_file.parent / f"{output_file.stem}_assets"
        work_dir.mkdir(parents=True, exist_ok=True)

        # 1. Convert script segments into a scene plan.
        scene_plan = build_scene_plan(script)

        if not scene_plan.scenes:
            raise ValueError("Scene plan contains no scenes.")

        # 2. Generate one TTS audio file per scene.
        audio_paths: list[Path] = []

        for scene in scene_plan.scenes:
            if not scene.narration.strip():
                continue

            audio_path = work_dir / f"{scene.scene_id}.mp3"

            self.tts_provider.generate(
                text=scene.narration,
                language=scene_plan.language,
                output_path=audio_path,
            )

            if not audio_path.exists() or audio_path.stat().st_size == 0:
                raise RuntimeError(
                    f"TTS audio was not generated: {audio_path}"
                )

            audio_paths.append(audio_path)

        if not audio_paths:
            raise ValueError("No narration audio was generated.")

        # 3. Merge scene audio files into one voice-over track.
        voiceover_path = work_dir / "voiceover.mp3"
        self._merge_audio(audio_paths, voiceover_path)

        # 4. Generate subtitles from the scene plan.
        subtitle_path = work_dir / "subtitles.srt"

        generate_srt(
            scene_plan=scene_plan,
            output_path=str(subtitle_path),
        )

        # 5. Render video with voice-over and subtitles.
        render_video(
            scene_plan=scene_plan,
            output_path=str(output_file),
            audio_path=str(voiceover_path),
            subtitle_path=str(subtitle_path),
        )

        if not output_file.exists() or output_file.stat().st_size == 0:
            raise RuntimeError("Final video was not generated.")

        return str(output_file)

    @staticmethod
    def _merge_audio(
        audio_paths: list[Path],
        output_path: Path,
    ) -> None:
        ffmpeg_path = shutil.which("ffmpeg")

        if ffmpeg_path is None:
            raise RuntimeError(
                "FFmpeg was not found. Install it with: "
                "sudo apt install ffmpeg"
            )

        concat_file = output_path.parent / "audio_concat.txt"

        with concat_file.open("w", encoding="utf-8") as file:
            for audio_path in audio_paths:
                escaped_path = audio_path.resolve().as_posix().replace(
                    "'", "'\\''"
                )
                file.write(f"file '{escaped_path}'\n")

        command = [
            ffmpeg_path,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-vn",
            "-c:a", "libmp3lame",
            "-q:a", "2",
            str(output_path),
        ]

        subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
        )

