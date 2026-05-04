from dataclasses import dataclass


@dataclass(frozen=True)
class Book:
    id: str
    title: str
    author: str
    isbn: str
    published_year: int | None = None
    total_copies: int = 1
