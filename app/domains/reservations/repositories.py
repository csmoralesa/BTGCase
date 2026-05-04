from __future__ import annotations

from abc import ABC, abstractmethod

from app.domains.reservations.entities import Reservation, ReservationStatus


class ReservationRepository(ABC):
    @abstractmethod
    def list(self) -> list[Reservation]:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, reservation_id: str) -> Reservation | None:
        raise NotImplementedError

    @abstractmethod
    def create(self, reservation: Reservation) -> Reservation:
        raise NotImplementedError

    @abstractmethod
    def update(self, reservation: Reservation) -> Reservation:
        raise NotImplementedError

    @abstractmethod
    def list_by_user(self, user_id: str) -> list[Reservation]:
        raise NotImplementedError

    @abstractmethod
    def list_by_book(self, book_id: str) -> list[Reservation]:
        raise NotImplementedError

    @abstractmethod
    def list_by_status(self, status: ReservationStatus) -> list[Reservation]:
        raise NotImplementedError
