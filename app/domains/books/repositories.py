from __future__ import annotations

from abc import ABC, abstractmethod

from app.domains.books.entities import Book


class BookRepository(ABC):
    @abstractmethod
    def list(self) -> list[Book]:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, book_id: str) -> Book | None:
        raise NotImplementedError

    @abstractmethod
    def get_by_isbn(self, isbn: str) -> Book | None:
        raise NotImplementedError

    @abstractmethod
    def create(self, book: Book) -> Book:
        raise NotImplementedError
