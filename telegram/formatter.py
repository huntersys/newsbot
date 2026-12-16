
from html import escape

from database import Article
from processing.news_models import BilingualNews
from processing.hashtags import format_hashtags

def format_article_en(article: Article, news: BilingualNews) -> str:
    title = escape(news.title_en)
    summary = escape(news.summary_en)
    why = escape(news.why_it_matters_en)
    source = escape(article.source)
    url = escape(article.url, quote=True)

    message = (
        "🤖 <b>AI NEWS</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🇬🇧 <b>ENGLISH</b>\n\n"
        f"<b>{title}</b>\n\n"
        f"{summary}\n\n"
        f"💡 <b>Why it matters:</b>\n"
        f"{why}\n\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"📰 <b>Source:</b> {source}\n"
    )

    if article.published:
        message += f"🕒 {escape(article.published)}\n"

    message += (
        f'\n🔗 <a href="{url}">Read original article</a>\n\n'
        f"{format_hashtags(news)}"
    )

    return message


def format_article_uz(article: Article, news: BilingualNews) -> str:
    title = escape(news.title_uz)
    summary = escape(news.summary_uz)
    why = escape(news.why_it_matters_uz)
    source = escape(article.source)
    url = escape(article.url, quote=True)

    message = (
        "🤖 <b>AI YANGILIKLARI</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🇺🇿 <b>O‘ZBEKCHA</b>\n\n"
        f"<b>{title}</b>\n\n"
        f"{summary}\n\n"
        f"💡 <b>Nima uchun muhim?</b>\n"
        f"{why}\n\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"📰 <b>Manba:</b> {source}\n"
    )

    if article.published:
        message += f"🕒 {escape(article.published)}\n"

    message += (
        f'\n🔗 <a href="{url}">Asl maqolani o‘qish</a>\n\n'
        f"{format_hashtags(news)}"
    )

    return message