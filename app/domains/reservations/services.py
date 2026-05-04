from dataclasses import replace
from datetime import date
from uuid import uuid4

from app.application.exceptions import (
    BookNotFoundError,
    ReservationAlreadyClosedError,
    ReservationAlreadyExistsError,
    ReservationNotFoundError,
    UserNotFoundError,
)
from app.domains.books.repositories import BookRepository
from app.domains.reservations.entities import Reservation, ReservationStatus
from app.domains.reservations.repositories import ReservationRepository
from app.domains.shared.pagination import paginate
from app.domains.users.repositories import UserRepository


class ReservationService:
    def __init__(
        self,
        user_repository: UserRepository,
        book_repository: BookRepository,
        reservation_repository: ReservationRepository,
    ) -> None:
        self.user_repository = user_repository
        self.book_repository = book_repository
        self.reservation_repository = reservation_repository

    def list_reservations(
        self,
        status: ReservationStatus | None = None,
        page: int = 1,
        size: int = 20,
    ) -> tuple[list[Reservation], int]:
        reservations = (
            self.reservation_repository.list_by_status(status)
            if status is not None
            else self.reservation_repository.list()
        )
        return paginate(reservations, page, size)

    def create_reservation(
        self,
        user_id: str,
        book_id: str,
        reserved_at: date | None = None,
    ) -> Reservation:
        if self.user_repository.get_by_id(user_id) is None:
            raise UserNotFoundError
        if self.book_repository.get_by_id(book_id) is None:
            raise BookNotFoundError

        existing_active = [
            reservation
            for reservation in self.reservation_repository.list_by_book(book_id)
            if reservation.user_id == user_id
            and reservation.status == ReservationStatus.ACTIVE
        ]
        if existing_active:
            raise ReservationAlreadyExistsError

        reservation = Reservation(
            id=str(uuid4()),
            user_id=user_id,
            book_id=book_id,
            reserved_at=reserved_at or date.today(),
        )
        return self.reservation_repository.create(reservation)

    def cancel_reservation(self, reservation_id: str) -> Reservation:
        reservation = self.reservation_repository.get_by_id(reservation_id)
        if reservation is None:
            raise ReservationNotFoundError
        if reservation.status != ReservationStatus.ACTIVE:
            raise ReservationAlreadyClosedError
        canceled = replace(reservation, status=ReservationStatus.CANCELED)
        return self.reservation_repository.update(canceled)
