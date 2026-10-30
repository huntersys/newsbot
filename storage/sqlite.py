import sqlite3
from typing import Optional

from database import Article


DB_PATH = "news.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE,
            source TEXT,
            published TEXT,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def article_exists(url: str) -> bool:
    conn = get_connection()

    cursor = conn.execute(
        "SELECT 1 FROM articles WHERE url = ? LIMIT 1",
        (url,)
    )

    exists = cursor.fetchone() is not None

    conn.close()

    return exists


def save_article(article: Article):
    conn = get_connection()

    conn.execute(
        """
        INSERT OR IGNORE INTO articles
        (title, url, source, published, description)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            article.title,
            article.url,
            article.source,
            article.published,
            article.description,
        )
    )

    conn.commit()
    conn.close()


def get_article_count() -> int:
    conn = get_connection()

    cursor = conn.execute(
        "SELECT COUNT(*) FROM articles"
    )

    count = cursor.fetchone()[0]

    conn.close()

    return count