
from collectors.rss import collect_rss_news

from processing.deduplicate import filter_new_articles, deduplicate_similar_articles
from processing.filter import (
    filter_relevant_articles,
    calculate_relevance_score,
    is_recent_news
)
from processing.llm_classifier import classify_article


from storage.sqlite import (
    initialize_database,
    save_article,
    get_article_count,
)

from telegram.formatter import format_article
from telegram.bot import send_message


# ============================================================
# SETTINGS
# ============================================================

PRE_FILTER_SCORE = 40
LLM_MIN_SCORE = 70


def main():

    print("=" * 60)
    print("🤖 AI NEWS BOT")
    print("=" * 60)

    # ========================================================
    # 1. Database
    # ========================================================

    initialize_database()

    print("✅ Database ready")

    # ========================================================
    # 2. Collect RSS
    # ========================================================

    print("\n🔎 News scanning...")

    articles = collect_rss_news()

    print(f"📰 Collected: {len(articles)}")

    if not articles:
        print("⚠️ No articles found.")
        return


    # ========================================================
    # 3. Take Only weekly news
    # ========================================================

    articles = [
        article
        for article in articles
        if is_recent_news(article, days=7)
    ]

    print(
        f"📅 Recent 7 day news: "
        f"{len(articles)}"
    )



    # ========================================================
    # 4. Exact DATABASE Deduplication
    # ========================================================

    new_articles = filter_new_articles(articles)

    print(
        f"🆕 New articles: "
        f"{len(new_articles)}"
    )

    if not new_articles:
        print("\nℹ️ No new articles.")
        print(
            f"📊 Total stored articles: "
            f"{get_article_count()}"
        )
        return

    # ========================================================
    # 5. Domain Pre-filter
    # ========================================================

    candidates = filter_relevant_articles(
        new_articles,
        minimum_score=PRE_FILTER_SCORE,
    )

    print(
        f"🎯 Domain candidates: "
        f"{len(candidates)}"
    )

    if not candidates:
        print("\nℹ️ No domain candidates.")
        return

    # ========================================================
    # 6. LLM Relevance Classification
    # ========================================================

    print("\n🧠 LLM relevance analysis...")
    print("-" * 60)

    relevant_articles = []

    for index, article in enumerate(
        candidates,
        start=1,
    ):

        pre_score = calculate_relevance_score(
            article
        )

        print(
            f"\n[{index}/{len(candidates)}]"
        )

        print(
            f"Pre-score: "
            f"{pre_score}/100"
        )

        print(
            f"Title: "
            f"{article.title}"
        )

        try:

            result = classify_article(article)

        except Exception as e:

            print(
                f"❌ LLM error: {e}"
            )

            continue

        score = result.get(
            "score",
            0,
        )

        relevant = result.get(
            "relevant",
            False,
        )

        categories = result.get(
            "categories",
            [],
        )

        importance = result.get(
            "importance",
            "low",
        )

        reason = result.get(
            "reason",
            "",
        )

        print(
            f"LLM score: "
            f"{score}/100"
        )

        print(
            f"Relevant: "
            f"{relevant}"
        )

        print(
            f"Categories: "
            f"{categories}"
        )

        print(
            f"Importance: "
            f"{importance}"
        )

        print(
            f"Reason: "
            f"{reason}"
        )

        # ----------------------------------------------------
        # Final relevance decision
        # ----------------------------------------------------

        if relevant and score >= LLM_MIN_SCORE:

            relevant_articles.append(
                (
                    article,
                    result,
                )
            )

            print("✅ ACCEPTED")

        else:

            print("⏭️ SKIPPED")


    # ========================================================
    # 6. Similar News Deduplication
    # ========================================================

    print("\n🧹 Checking similar news...")

    before_deduplication = len(
        relevant_articles
    )

    relevant_articles = deduplicate_similar_articles(
        relevant_articles,
        similarity_threshold=0.65,
    )

    print(
        f"🧹 Before similarity deduplication: "
        f"{before_deduplication}"
    )

    print(
        f"📰 Unique news events: "
        f"{len(relevant_articles)}"
    )


    # ========================================================
    # 7. Select Top News
    # ========================================================

    TOP_NEWS_LIMIT = 10

    relevant_articles = sorted(
        relevant_articles,
        key=lambda item: item[1].get(
            "score",
            0,
        ),
        reverse=True,
    )

    relevant_articles = relevant_articles[
        :TOP_NEWS_LIMIT
    ]

    print(
        f"🏆 Top news selected: "
        f"{len(relevant_articles)}"
    )




    # ========================================================
    # 8. Final Results
    # ========================================================

    print("\n" + "=" * 60)

    print(
        f"🎯 LLM Relevant: "
        f"{len(relevant_articles)}"
    )

    print("=" * 60)

    # ========================================================
    # 9. Telegram
    # ========================================================

    for article, result in relevant_articles:

        print(
            f"\n📤 Posting: "
            f"{article.title}"
        )

        message = format_article(
            article
        )

        success = send_message(
            message
        )

        if success:

            save_article(article)

            print(
                "✅ Posted to Telegram"
            )

        else:

            print(
                "❌ Telegram post failed"
            )

    # ========================================================
    # 10. Statistics
    # ========================================================

    total = get_article_count()

    print("\n" + "=" * 60)

    print(
        f"📊 Total stored articles: "
        f"{total}"
    )

    print("=" * 60)


if __name__ == "__main__":
    main()
