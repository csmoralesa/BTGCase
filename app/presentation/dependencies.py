from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.application.exceptions import UserNotFoundError
from app.application.security import InvalidTokenError, decode_access_token
from app.domains.shared.http_errors import unauthorized
from app.domains.books.services import BookService
from app.domains.loans.services import LoanService
from app.domains.notifications.services import NotificationService
from app.domains.reports.services import ReportService
from app.domains.reservations.services import ReservationService
from app.domains.users.entities import User
from app.domains.users.services import UserService
from app.infrastructure.book_repository import InMemoryBookRepository
from app.infrastructure.loan_repository import InMemoryLoanRepository
from app.infrastructure.reservation_repository import InMemoryReservationRepository
from app.infrastructure.user_repository import InMemoryUserRepository
from app.infrastructure.simple_cache import SimpleCache


user_repository = InMemoryUserRepository()
book_repository = InMemoryBookRepository()
loan_repository = InMemoryLoanRepository()
reservation_repository = InMemoryReservationRepository()
book_cache = SimpleCache(ttl_seconds=30)
bearer_scheme = HTTPBearer()


def get_user_service() -> UserService:
    return UserService(user_repository)


def get_book_service() -> BookService:
    return BookService(book_repository, loan_repository, book_cache)


def get_loan_service() -> LoanService:
    return LoanService(user_repository, book_repository, loan_repository)


def get_reservation_service() -> ReservationService:
    return ReservationService(user_repository, book_repository, reservation_repository)


def get_notification_service() -> NotificationService:
    return NotificationService(user_repository, book_repository, loan_repository)


def get_report_service() -> ReportService:
    return ReportService(user_repository, book_repository, loan_repository)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    user_service: UserService = Depends(get_user_service),
) -> User:
    unauthorized_exception = unauthorized("Invalid or expired token")

    try:
        payload = decode_access_token(credentials.credentials)
    except (InvalidTokenError, ValueError):
        raise unauthorized_exception

    user_id = payload.get("sub")
    if not isinstance(user_id, str):
        raise unauthorized_exception

    try:
        return user_service.get_user(user_id)
    except UserNotFoundError:
        raise unauthorized_exception
