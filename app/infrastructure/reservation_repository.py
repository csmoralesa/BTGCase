from __future__ import annotations

from app.domains.reservations.entities import Reservation, ReservationStatus
from app.domains.reservations.repositories import ReservationRepository


class InMemoryReservationRepository(ReservationRepository):
    def __init__(self) -> None:
        self._reservations: dict[str, Reservation] = {}

    def list(self) -> list[Reservation]:
        return list(self._reservations.values())

    def get_by_id(self, reservation_id: str) -> Reservation | None:
        return self._reservations.get(reservation_id)

    def create(self, reservation: Reservation) -> Reservation:
        self._reservations[reservation.id] = reservation
        return reservation

    def update(self, reservation: Reservation) -> Reservation:
        self._reservations[reservation.id] = reservation
        return reservation

    def list_by_user(self, user_id: str) -> list[Reservation]:
        return [
            reservation
            for reservation in self._reservations.values()
            if reservation.user_id == user_id
        ]

    def list_by_book(self, book_id: str) -> list[Reservation]:
        return [
            reservation
            for reservation in self._reservations.values()
            if reservation.book_id == book_id
        ]

    def list_by_status(self, status: ReservationStatus) -> list[Reservation]:
        return [
            reservation
            for reservation in self._reservations.values()
            if reservation.status == status
        ]

    def clear(self) -> None:
        self._reservations.clear()
