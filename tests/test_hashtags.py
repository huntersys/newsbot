
from processing.news_models import BilingualNews
from processing.hashtags import generate_hashtags, format_hashtags


def test_generate_hashtags():
    news = BilingualNews(
        title_en="New humanoid robot announced",
        summary_en="A new robotics platform.",
        why_it_matters_en="It supports robotics development.",
        title_uz="Yangi humanoid robot taqdim etildi",
        summary_uz="Yangi robototexnika platformasi.",
        why_it_matters_uz="Robototexnika rivojiga yordam beradi.",
        categories=["ROBOTICS", "HUMANOID", "PHYSICAL_AI"],
    )

    tags = generate_hashtags(news)

    print("Hashtags:", tags)
    print("Formatted:", format_hashtags(news))

    assert "#Robotics" in tags
    assert "#HumanoidRobots" in tags
    assert len(tags) <= 8
    assert len(tags) == len(set(tags))


if __name__ == "__main__":
    test_generate_hashtags()
