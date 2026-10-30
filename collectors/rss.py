import feedparser

from config import RSS_QUERY, build_rss_url
from database import Article


def collect_rss_news():

    articles = []

    for index, query in enumerate(
        RSS_QUERY,
        start=1
    ):

        print(
            f"\n🔎 RSS query "
            f"{index}/{len(RSS_QUERY)}"
        )

        try:

            rss_url = build_rss_url(
                query
            )

            feed = feedparser.parse(
                rss_url
            )

            print(
                f"📰 Found: "
                f"{len(feed.entries)}"
            )

            for entry in feed.entries:

                title = entry.get(
                    "title",
                    ""
                ).strip()

                url = entry.get(
                    "link",
                    ""
                ).strip()

                if not title or not url:
                    continue

                published = entry.get(
                    "published",
                    None
                )

                description = entry.get(
                    "summary",
                    None
                )

                article = Article(
                    title=title,
                    url=url,
                    source="Google News",
                    published=published,
                    description=description,
                )

                articles.append(article)

        except Exception as e:

            print(
                f"❌ Query {index} failed: {e}"
            )

    print(
        f"\n📦 Total collected: "
        f"{len(articles)}"
    )

    return articles