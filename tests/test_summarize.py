
from processing.summarize import summarize_article


TEST_ARTICLE = """
NVIDIA announced a new robotics platform designed to help
developers build and train autonomous robots.

The platform provides simulation tools and software
for robotics development. Developers can use these tools
to test robot behavior in simulated environments.

The company said the platform supports robotics research
and development workflows.
"""


def test_bilingual_summary():

    news = summarize_article(TEST_ARTICLE)

    print("\n===== ENGLISH =====")
    print(news.title_en)
    print(news.summary_en)
    print(news.why_it_matters_en)

    print("\n===== UZBEK =====")
    print(news.title_uz)
    print(news.summary_uz)
    print(news.why_it_matters_uz)

    print("\n===== KEY FACTS =====")
    for fact in news.key_facts:
        print("-", fact)

    assert news.title_en
    assert news.title_uz
    assert news.summary_en
    assert news.summary_uz
    assert news.why_it_matters_en
    assert news.why_it_matters_uz

