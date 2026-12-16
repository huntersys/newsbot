
from database import Article
from processing.article_extractor import extract_article


def test_article_extractor():
    article = Article(
        title="Real article title",
        url="https://news.google.com/stories/CAAqNggKIjBDQklTSGpvSmMzUnZjbmt0TXpZd1NoRUtEd2lEdjZpckVoRXpDdFpwc0xTOThpZ0FQAQ?ceid=US:en&oc=3",
        source="Google News",
        description="RSS description",
    )

    text = extract_article(article)

    assert text is not None, "Article extraction failed."
    assert len(text) >= 300

    print("Extraction successful!")
    print("Extracted characters:", len(text))
    print(text[:1000])
