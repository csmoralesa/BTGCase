from dataclasses import dataclass
from datetime import date
from enum import StrEnum


class ReservationStatus(StrEnum):
    ACTIVE = "active"
    CANCELED = "canceled"
    FULFILLED = "fulfilled"


@dataclass(frozen=True)
class Reservation:
    id: str
    user_id: str
    book_id: str
    reserved_at: date
    status: ReservationStatus = ReservationStatus.ACTIVE
