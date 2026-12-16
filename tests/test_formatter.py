
from database import Article
from processing.news_models import BilingualNews
from telegram.formatter import format_article


article = Article(
    title="New humanoid robot announced",
    url="https://example.com/robot-news",
    source="Example News",
    published="2026-11-19",
)

news = BilingualNews(
    title_en="New Humanoid Robot Announced",
    summary_en=(
        "A new humanoid robot has been introduced. "
        "The platform supports robotics development."
    ),
    why_it_matters_en=(
        "It could support progress in humanoid robotics."
    ),
    title_uz="Yangi humanoid robot taqdim etildi",
    summary_uz=(
        "Yangi humanoid robot taqdim etildi. "
        "Platforma robototexnika rivojiga xizmat qiladi."
    ),
    why_it_matters_uz=(
        "Bu humanoid robotlar rivojiga yordam berishi mumkin."
    ),
    categories=["ROBOTICS", "HUMANOID", "PHYSICAL_AI"],
)

message = format_article(article, news)

print(message)

assert "ENGLISH" in message
assert "O‘ZBEKCHA" in message
assert "Why it matters" in message
assert "Nima uchun muhim?" in message
assert "#Robotics" in message
assert "https://example.com/robot-news" in message

print("\nFormatter test PASSED")
