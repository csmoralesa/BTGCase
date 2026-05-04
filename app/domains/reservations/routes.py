from fastapi import APIRouter, Depends, Query, status

from app.application.exceptions import (
    BookNotFoundError,
    ReservationAlreadyClosedError,
    ReservationAlreadyExistsError,
    ReservationNotFoundError,
    UserNotFoundError,
)
from app.domains.reservations.entities import ReservationStatus
from app.domains.reservations.schemas import (
    ReservationCreateRequest,
    ReservationResponse,
    ReservationsPageResponse,
)
from app.domains.reservations.services import ReservationService
from app.domains.shared.http_errors import conflict, not_found
from app.domains.shared.query_params import PageQuery, SizeQuery
from app.domains.shared.schemas import build_meta
from app.domains.users.entities import User
from app.presentation.dependencies import get_current_user, get_reservation_service


router = APIRouter()


@router.get(
    "/reservations",
    response_model=ReservationsPageResponse,
    tags=["Reservations"],
)
def list_reservations(
    page: PageQuery = 1,
    size: SizeQuery = 20,
    status_filter: ReservationStatus | None = Query(default=None, alias="status"),
    current_user: User = Depends(get_current_user),
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> ReservationsPageResponse:
    _ = current_user
    reservations, total = reservation_service.list_reservations(
        status=status_filter,
        page=page,
        size=size,
    )
    return ReservationsPageResponse(
        items=reservations,
        meta=build_meta(page, size, total),
    )


@router.post(
    "/reservations",
    response_model=ReservationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Reservations"],
)
def create_reservation(
    request: ReservationCreateRequest,
    current_user: User = Depends(get_current_user),
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> ReservationResponse:
    _ = current_user
    try:
        return reservation_service.create_reservation(
            user_id=request.user_id,
            book_id=request.book_id,
            reserved_at=request.reserved_at,
        )
    except UserNotFoundError as exc:
        raise not_found("User not found") from exc
    except BookNotFoundError as exc:
        raise not_found("Book not found") from exc
    except ReservationAlreadyExistsError as exc:
        raise conflict("Active reservation already exists") from exc


@router.post(
    "/reservations/{reservation_id}/cancel",
    response_model=ReservationResponse,
    tags=["Reservations"],
)
def cancel_reservation(
    reservation_id: str,
    current_user: User = Depends(get_current_user),
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> ReservationResponse:
    _ = current_user
    try:
        return reservation_service.cancel_reservation(reservation_id)
    except ReservationNotFoundError as exc:
        raise not_found("Reservation not found") from exc
    except ReservationAlreadyClosedError as exc:
        raise conflict("Reservation already closed") from exc
