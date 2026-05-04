from uuid import uuid4

from app.application.exceptions import BookIsbnAlreadyExistsError, BookNotFoundError
from app.domains.books.entities import Book
from app.domains.books.repositories import BookRepository
from app.domains.loans.entities import LoanStatus
from app.domains.loans.repositories import LoanRepository
from app.domains.shared.pagination import paginate
from app.infrastructure.simple_cache import SimpleCache


class BookService:
    def __init__(
        self,
        book_repository: BookRepository,
        loan_repository: LoanRepository,
        cache: SimpleCache | None = None,
    ) -> None:
        self.book_repository = book_repository
        self.loan_repository = loan_repository
        self.cache = cache

    def list_books(self, page: int = 1, size: int = 20) -> tuple[list[Book], int]:
        cache_key = f"books:{page}:{size}"
        if self.cache is not None:
            cached = self.cache.get(cache_key)
            if cached is not None:
                return cached
        result = paginate(self.book_repository.list(), page, size)
        if self.cache is not None:
            self.cache.set(cache_key, result)
        return result

    def get_book(self, book_id: str) -> Book:
        cache_key = f"book:{book_id}"
        if self.cache is not None:
            cached = self.cache.get(cache_key)
            if cached is not None:
                return cached
        book = self.book_repository.get_by_id(book_id)
        if book is None:
            raise BookNotFoundError
        if self.cache is not None:
            self.cache.set(cache_key, book)
        return book

    def create_book(
        self,
        title: str,
        author: str,
        isbn: str,
        published_year: int | None,
        total_copies: int,
    ) -> Book:
        existing_book = self.book_repository.get_by_isbn(isbn)
        if existing_book is not None:
            raise BookIsbnAlreadyExistsError

        book = Book(
            id=str(uuid4()),
            title=title,
            author=author,
            isbn=isbn,
            published_year=published_year,
            total_copies=total_copies,
        )
        created_book = self.book_repository.create(book)
        if self.cache is not None:
            self.cache.clear()
        return created_book

    def check_availability(self, book_id: str) -> tuple[Book, int, bool]:
        book = self.get_book(book_id)
        active_loans = [
            loan
            for loan in self.loan_repository.list_by_book(book_id)
            if loan.status == LoanStatus.ACTIVE
        ]
        available_copies = book.total_copies - len(active_loans)
        return book, available_copies, available_copies > 0
