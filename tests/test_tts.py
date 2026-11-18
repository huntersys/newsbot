
from videogenerator.models import VideoLanguage
from videogenerator.tts import EdgeTTSProvider


tts = EdgeTTSProvider()

audio_path = tts.generate(
    text=(
        "Assalomu alaykum. Bugungi AI yangiliklarimizga xush kelibsiz. "
        "Sun'iy intellekt va robototexnika tez rivojlanmoqda."
    ),
    language=VideoLanguage.UZBEK,
    output_path="output/tts_uzbek.mp3",
)

print(f"Audio created: {audio_path}")
