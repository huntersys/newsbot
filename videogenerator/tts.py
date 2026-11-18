
from pathlib import Path
import asyncio

import edge_tts

from videogenerator.models import VideoLanguage


class EdgeTTSProvider:
    """Online Microsoft Edge TTS provider."""

    VOICE_MAP = {
        VideoLanguage.UZBEK: "uz-UZ-SardorNeural",
        VideoLanguage.ENGLISH: "en-US-GuyNeural",
    }

    def generate(
        self,
        text: str,
        language: VideoLanguage,
        output_path: str | Path,
    ) -> Path:
        if not text or not text.strip():
            raise ValueError("Text cannot be empty.")

        if language not in self.VOICE_MAP:
            raise ValueError(f"Unsupported language: {language}")

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        voice = self.VOICE_MAP[language]

        asyncio.run(
            self._generate_audio(
                text=text.strip(),
                voice=voice,
                output_path=output_path,
            )
        )

        return output_path

    async def _generate_audio(
        self,
        text: str,
        voice: str,
        output_path: Path,
    ) -> None:
        communicate = edge_tts.Communicate(
            text=text,
            voice=voice,
        )

        await communicate.save(str(output_path))
