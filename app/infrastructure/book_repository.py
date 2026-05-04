from app.domains.books.entities import Book
from app.domains.books.repositories import BookRepository


class InMemoryBookRepository(BookRepository):
    def __init__(self) -> None:
        self._books: dict[str, Book] = {}

    def list(self) -> list[Book]:
        return list(self._books.values())

    def get_by_id(self, book_id: str) -> Book | None:
        return self._books.get(book_id)

    def get_by_isbn(self, isbn: str) -> Book | None:
        normalized_isbn = isbn.lower()
        return next(
            (
                book
                for book in self._books.values()
                if book.isbn.lower() == normalized_isbn
            ),
            None,
        )

    def create(self, book: Book) -> Book:
        self._books[book.id] = book
        return book

    def clear(self) -> None:
        self._books.clear()
