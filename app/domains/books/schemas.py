from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domains.shared.schemas import PaginationMeta


class BookCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=120)
    isbn: str = Field(min_length=3, max_length=32)
    published_year: int | None = Field(default=None, ge=0, le=2100)
    total_copies: int = Field(default=1, ge=1, le=1000)

    @field_validator("title", "author", "isbn")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class BookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    author: str
    isbn: str
    published_year: int | None
    total_copies: int


class BooksPageResponse(BaseModel):
    items: list[BookResponse]
    meta: PaginationMeta


class BookAvailabilityResponse(BaseModel):
    book_id: str
    total_copies: int
    available_copies: int
    available: bool
