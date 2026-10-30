from database import Article


def format_article(article: Article) -> str:
    message = (
        f"🤖 <b>AI News</b>\n\n"
        f"<b>{article.title}</b>\n\n"
        f"📰 Manba: {article.source}\n"
    )

    if article.published:
        message += f"🕒 {article.published}\n"

    message += (
        f"\n🔗 "
        f'<a href="{article.url}">Maqolani o‘qish</a>'
    )

    return message