from dataclasses import dataclass
from typing import Optional


@dataclass
class Article:
    title: str
    url: str
    source: str
    published: Optional[str] = None
    description: Optional[str] = None






#     Article(
#     title="NVIDIA announces new AI platform",
#     url="https://example.com/article",
#     source="Example News",
#     published="2026-08-15",
#     description="..."
# )