from typing import Literal
from pydantic import BaseModel, Field


class Source(BaseModel):
    url: str
    title: str
    supports: str = ""


class DownloadImage(BaseModel):
    url: str
    source_url: str


class ImageEntry(BaseModel):
    path: str
    role: Literal["oem", "actual", "label"]
    source_url: str | None = None
    original_path: str | None = None
    edited: bool = False
    edit_verified: bool = False
    caption: str = ""


class ListingDraft(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    description: str = Field(min_length=1)
    model: str = ""
    asking_price: float | None = Field(default=None, ge=0)
    currency: str = "ILS"
    condition: str | None = None
    confirmed_facts: list[str] = Field(default_factory=list)
    unresolved_questions: list[str] = Field(default_factory=list)
    sources: list[Source] = Field(default_factory=list)
    template_listing_url: str | None = None
    template_search_status: Literal['unverified', 'matched', 'no_match'] = 'unverified'
    identification_verified: bool = False
    facts_verified: bool = False
