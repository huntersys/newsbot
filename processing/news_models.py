
from pydantic import BaseModel, Field


class BilingualNews(BaseModel):
    title_en: str
    summary_en: str
    why_it_matters_en: str

    title_uz: str
    summary_uz: str
    why_it_matters_uz: str

    key_facts: list[str] = Field(default_factory=list)
    categories: list[str] = Field(default_factory=list)
