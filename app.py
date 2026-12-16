
from typing import Any

from collectors.rss import collect_rss_news

from database import Article
from processing.deduplicate import filter_new_articles, deduplicate_similar_articles
from processing.filter import (
    filter_relevant_articles,
    calculate_relevance_score,
    is_recent_news
)
from processing.llm_classifier import classify_article
from processing.article_extractor import extract_article
from processing.summarize import summarize_article


from storage.sqlite import (
    initialize_database,
    save_article,
    get_article_count,
)
from telegram.news_card import create_news_card
from telegram.formatter import format_article_en, format_article_uz
from telegram.bot import send_message, send_photo
from processing.article_extractor import extract_article, extract_article_image, get_original_url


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
        if is_recent_news(article, days=15)  # !!TODO: Change to 7 days "TODO"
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

    relevant_articles: list[tuple[Article, dict[str, Any]]] = []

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

            relevant_articles.append((article, result))
            

            print("✅ ACCEPTED")

        else:

            print("⏭️ SKIPPED")


    # ========================================================
    # 7. Similar News Deduplication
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
    # 8. Select Top News
    # ========================================================

    TOP_NEWS_LIMIT = 10

    relevant_articles = sorted(
        relevant_articles,
        
        key=lambda item: item[1].get("score",0),
        reverse=True,
    )

    relevant_articles = relevant_articles[:TOP_NEWS_LIMIT]
    
    print(
        f"🏆 Top news selected: "
        f"{len(relevant_articles)}"
    )




    # ========================================================
    # 9. Final Results
    # ========================================================

    print("\n" + "=" * 60)

    print(
        f"🎯 LLM Relevant: "
        f"{len(relevant_articles)}"
    )

    print("=" * 60)

    
    # ========================================================
    # 10. Extract, Summarize and Publish to Telegram
    # ========================================================

    for article, result in relevant_articles:

        print(f"\n📤 Processing: {article.title}")

        # ----------------------------------------------------
        # Extract full article text
        # ----------------------------------------------------

        print("📄 Extracting article text...")

        try:
            print(f"Article URL: {article.url}")
            article_text = extract_article(article)

        except Exception as e:
            print(f"❌ Extraction error: {e}")
            continue

        if not article_text:
            print("⏭️ Article extraction failed. Skipping.")
            continue                                              # TODO: Should we continue to next article instead of breaking? change to "continue"

        print(f"✅ Extracted: {len(article_text)} characters")

        # ----------------------------------------------------
        # Generate bilingual news
        # ----------------------------------------------------

        print("🧠 Generating English + Uzbek news...")

        try:
            news = summarize_article(article_text)

        except Exception as e:
            print(f"❌ Summarization error: {e}")
            continue

        print("✅ Bilingual summary generated")

        # # ----------------------------------------------------
        # # Format Telegram message
        # # ----------------------------------------------------

        # try:
        #     message = format_article(
        #         article,
        #         news,
        #     )

        # except Exception as e:
        #     print(f"❌ Formatting error: {e}")
        #     continue

        
        # ----------------------------------------------------
        # Publish separate English and Uzbek Telegram posts
        # ----------------------------------------------------

        print("📨 Sending English and Uzbek posts to Telegram...")

            # Create and publish separate English and Uzbek news cards
        try:
            message_en = format_article_en(article, news)
            message_uz = format_article_uz(article, news)

            card_en = create_news_card(
                article=article,
                news=news,
                language="en",
                output_path="storage/news_cards/news_en.png",
            )

            card_uz = create_news_card(
                article=article,
                news=news,
                language="uz",
                output_path="storage/news_cards/news_uz.png",
            )

        except Exception as e:
            print(f"❌ Post preparation error: {e}")
            continue

        # English post
        image_en_sent = send_photo(card_en)
        if not image_en_sent:
            print("⚠️ English card image failed")

        success_en = send_message(message_en)

        if success_en:
            print("✅ English post sent")
        else:
            print("❌ English post failed")

        # Uzbek post
        image_uz_sent = send_photo(card_uz)
        if not image_uz_sent:
            print("⚠️ Uzbek card image failed")

        success_uz = send_message(message_uz)

        if success_uz:
            print("✅ Uzbek post sent")
        else:
            print("❌ Uzbek post failed")

        if success_en and success_uz:
            save_article(article)
            print("✅ Article marked as published")
        else:
            print("⚠️ Article not marked as published: one or both text posts failed")

    # ========================================================
    # 11. Statistics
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
