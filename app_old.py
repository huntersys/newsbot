from collectors.rss import collect_rss_news
from processing.deduplicate import filter_new_articles

from storage.sqlite import (
    initialize_database,
    save_article,
    get_article_count,
)

from telegram.formatter import format_article
from telegram.bot import send_message

from processing.filter import filter_relevant_articles
from processing.llm_classifier import classify_article


def main():

    print("=" * 60)
    print("🤖 AI NEWS BOT")
    print("=" * 60)

    # =========================
    # 1. Database
    # =========================

    initialize_database()

    print("✅ Database ready")

    # =========================
    # 2. Collect news
    # =========================

    print("\n🔎 News scanning...")

    articles = collect_rss_news()

    print(f"📰 Collected: {len(articles)}")

    # =========================
    # 3. Deduplicate
    # =========================

    new_articles = filter_new_articles(articles)

    print(f"🆕 New articles: {len(new_articles)}")
    

    new_articles = filter_relevant_articles(new_articles)

    print(f"🎯 Relevant articles: {len(new_articles)}")

    # =========================
      # 4. LLM Classifier
    # =========================

    llm_relevant_articles = []

    print("\n🧠 LLM relevance analysis...")

    for article in new_articles:

        result = classify_article(article)

        score = result.get("score", 0)
        relevant = result.get("relevant", False)

        print(
            f"[{score}/100] "
            f"{article.title}"
        )

        if relevant and score >= 70:

            article.llm_score = score
            article.llm_categories = result.get(
                "categories",
                []
            )
            article.llm_reason = result.get(
                "reason",
                ""
            )

            llm_relevant_articles.append(article)

        print(
            f"\n🎯 LLM Relevant: "
            f"{len(llm_relevant_articles)}"
    )




    # =========================
    # 4. Process new articles
    # =========================

    for article in llm_relevant_articles:

        print(f"\n📰 {article.title}")

        # Format Telegram message
        message = format_article(article)

        # Send to Telegram
        success = send_message(message)

        if success:

            # Save only after successful Telegram post
            save_article(article)

            print("✅ Posted to Telegram")

        else:

            print("❌ Telegram post failed")

    # =========================
    # 5. Statistics
    # =========================

    total = get_article_count()

    print("\n" + "=" * 60)
    print(f"📊 Total stored articles: {total}")
    print("=" * 60)


if __name__ == "__main__":
    main()