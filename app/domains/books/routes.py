from fastapi import APIRouter, Depends, status

from app.application.exceptions import BookIsbnAlreadyExistsError, BookNotFoundError
from app.domains.books.schemas import (
    BookAvailabilityResponse,
    BookCreateRequest,
    BookResponse,
    BooksPageResponse,
)
from app.domains.books.services import BookService
from app.domains.shared.http_errors import conflict, not_found
from app.domains.shared.query_params import PageQuery, SizeQuery
from app.domains.shared.schemas import build_meta
from app.domains.users.entities import User
from app.presentation.dependencies import get_book_service, get_current_user


router = APIRouter()


@router.get("/books", response_model=BooksPageResponse, tags=["Books"])
def list_books(
    page: PageQuery = 1,
    size: SizeQuery = 20,
    current_user: User = Depends(get_current_user),
    book_service: BookService = Depends(get_book_service),
) -> BooksPageResponse:
    _ = current_user
    books, total = book_service.list_books(page=page, size=size)
    return BooksPageResponse(items=books, meta=build_meta(page, size, total))


@router.get("/books/{book_id}", response_model=BookResponse, tags=["Books"])
def get_book(
    book_id: str,
    current_user: User = Depends(get_current_user),
    book_service: BookService = Depends(get_book_service),
) -> BookResponse:
    _ = current_user
    try:
        return book_service.get_book(book_id)
    except BookNotFoundError as exc:
        raise not_found("Book not found") from exc


@router.post(
    "/books",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Books"],
)
def create_book(
    request: BookCreateRequest,
    current_user: User = Depends(get_current_user),
    book_service: BookService = Depends(get_book_service),
) -> BookResponse:
    _ = current_user
    try:
        return book_service.create_book(
            title=request.title,
            author=request.author,
            isbn=request.isbn,
            published_year=request.published_year,
            total_copies=request.total_copies,
        )
    except BookIsbnAlreadyExistsError as exc:
        raise conflict("Book ISBN already exists") from exc


@router.get(
    "/books/{book_id}/availability",
    response_model=BookAvailabilityResponse,
    tags=["Books"],
)
def check_book_availability(
    book_id: str,
    current_user: User = Depends(get_current_user),
    book_service: BookService = Depends(get_book_service),
) -> BookAvailabilityResponse:
    _ = current_user
    try:
        book, available_copies, available = book_service.check_availability(book_id)
    except BookNotFoundError as exc:
        raise not_found("Book not found") from exc

    return BookAvailabilityResponse(
        book_id=book.id,
        total_copies=book.total_copies,
        available_copies=available_copies,
        available=available,
    )
