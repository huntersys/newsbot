
# from database import Article
# from storage.sqlite import article_exists
# from difflib import SequenceMatcher
# import re


# def filter_new_articles(articles: list[Article]) -> list[Article]:
#     """
#     Return only articles that have not been stored previously.
#     """

#     new_articles = []

#     for article in articles:

#         if article_exists(article.url):
#             continue

#         new_articles.append(article)

#     return new_articles




# def normalize_title(title: str) -> str:
#     """
#     Normalize title before similarity comparison.
#     """

    
#     title = title.lower()

#     # Remove source name after " - "
#     if " - " in title:
#         title = title.rsplit(
#             " - ",
#             1
#         )[0]

#     # Keep only letters, numbers and spaces
#     title = re.sub(
#         r"[^a-z0-9\s]",
#         " ",
#         title
#     )

#     # Remove extra spaces
#     title = re.sub(
#         r"\s+",
#         " ",
#         title
#     ).strip()

#     return title


# def calculate_title_similarity(
#     title1: str,
#     title2: str,
#     ) -> float:
#     """
#     Compare two article titles.
#     """

#     title1 = normalize_title(title1)
#     title2 = normalize_title(title2)

#     return SequenceMatcher(
#         None,
#         title1,
#         title2,
#     ).ratio()


# def deduplicate_similar_articles(
#     relevant_articles,
#     similarity_threshold=0.65,
#     ):
#     """
#     Remove articles covering the same or very similar news event.

#     ```
#     Keeps the article with the higher LLM score.
#     """

#     unique_articles = []

#     # Sort highest score first
#     sorted_articles = sorted(
#         relevant_articles,
#         key=lambda item: item[1].get(
#             "score",
#             0,
#         ),
#         reverse=True,
#     )

#     for article, result in sorted_articles:

#         is_duplicate = False

#         for existing_article, existing_result in unique_articles:

#             similarity = calculate_title_similarity(
#                 article.title,
#                 existing_article.title,
#             )

#             if similarity >= similarity_threshold:

#                 print(
#                     f"🧹 Similar news skipped "
#                     f"({similarity:.2f})"
#                 )

#                 print(
#                     f"   ❌ {article.title}"
#                 )

#                 print(
#                     f"   ✅ {existing_article.title}"
#                 )

#                 is_duplicate = True

#                 break

#         if not is_duplicate:

#             unique_articles.append(
#                 (
#                     article,
#                     result,
#                 )
#             )

#     return unique_articles




from typing import Any
from database import Article
from storage.sqlite import article_exists
from difflib import SequenceMatcher
import re


def filter_new_articles(
    articles: list[Article],
) -> list[Article]:
    """
    Return only articles that have not been stored previously.
    """

    new_articles: list[Article] = []

    for article in articles:

        if article_exists(article.url):
            continue

        new_articles.append(article)

    return new_articles


def normalize_title(title: str) -> str:
    """
    Normalize title before similarity comparison.
    """

    title = title.lower()

    # Remove source name after " - "
    if " - " in title:
        title = title.rsplit(" - ", 1)[0]

    # Keep only letters, numbers and spaces
    title = re.sub(r"[^a-z0-9\s]", " ", title, flags=re.UNICODE)

    # Remove extra spaces
    title = re.sub(r"\s+", " ", title).strip()

    return title


def calculate_title_similarity(
    title1: str,
    title2: str,
) -> float:
    """
    Compare two article titles.
    """

    title1 = normalize_title(title1)
    title2 = normalize_title(title2)

    return SequenceMatcher(
        None,
        title1,
        title2,
    ).ratio()


def deduplicate_similar_articles(
    relevant_articles: list[tuple[Article, dict[str, Any]]],
    similarity_threshold: float = 0.65,
) -> list[tuple[Article, dict[str, Any]]]:
    """
    Remove articles covering the same or very similar news event.

    Keeps the article with the higher LLM score.
    """

    unique_articles: list[tuple[Article, dict[str, Any]]] = []

    # Sort highest score first
    sorted_articles = sorted(
        relevant_articles,
        key=lambda item: item[1].get("score", 0),
        reverse=True,
    )

    for article, result in sorted_articles:

        is_duplicate = False

        for existing_article, existing_result in unique_articles:

            similarity = calculate_title_similarity(
                article.title,
                existing_article.title,
            )

            if similarity >= similarity_threshold:

                print(
                    f"🧹 Similar news skipped "
                    f"({similarity:.2f})"
                )

                print(f"   ❌ {article.title}")
                print(f"   ✅ {existing_article.title}")

                is_duplicate = True
                break

        if not is_duplicate:
            unique_articles.append((article, result))

    return unique_articles
