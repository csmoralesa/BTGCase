from fastapi import APIRouter

from app.domains.books.routes import router as books_router
from app.domains.loans.routes import router as loans_router
from app.domains.notifications.routes import router as notifications_router
from app.domains.observability.routes import router as observability_router
from app.domains.reports.pdf import build_simple_pdf
from app.domains.reports.routes import router as reports_router
from app.domains.reservations.routes import router as reservations_router
from app.domains.shared.schemas import build_meta
from app.domains.users.routes import router as users_router


router = APIRouter()
router.include_router(observability_router)
router.include_router(users_router)
router.include_router(books_router)
router.include_router(loans_router)
router.include_router(reservations_router)
router.include_router(notifications_router)
router.include_router(reports_router)


def _build_simple_pdf(lines: list[str]) -> bytes:
    return build_simple_pdf(lines)


__all__ = ["_build_simple_pdf", "build_meta", "router"]
