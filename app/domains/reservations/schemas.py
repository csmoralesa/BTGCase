from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from app.domains.reservations.entities import ReservationStatus
from app.domains.shared.schemas import PaginationMeta


class ReservationCreateRequest(BaseModel):
    user_id: str = Field(min_length=1)
    book_id: str = Field(min_length=1)
    reserved_at: date | None = None


class ReservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    book_id: str
    reserved_at: date
    status: ReservationStatus


class ReservationsPageResponse(BaseModel):
    items: list[ReservationResponse]
    meta: PaginationMeta
