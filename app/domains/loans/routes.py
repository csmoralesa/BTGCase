from fastapi import APIRouter, Depends, Query, status

from app.application.exceptions import (
    ActiveLoanLimitExceededError,
    BookNotFoundError,
    BookUnavailableError,
    LoanAlreadyReturnedError,
    LoanNotFoundError,
    LoanRenewalLimitExceededError,
    UserNotFoundError,
)
from app.domains.loans.entities import LoanStatus
from app.domains.loans.schemas import (
    LoanCreateRequest,
    LoanResponse,
    LoanReturnRequest,
    LoansPageResponse,
)
from app.domains.loans.services import LoanService
from app.domains.shared.http_errors import conflict, not_found
from app.domains.shared.query_params import PageQuery, SizeQuery
from app.domains.shared.schemas import build_meta
from app.domains.users.entities import User
from app.presentation.dependencies import get_current_user, get_loan_service


router = APIRouter()


@router.get("/loans", response_model=LoansPageResponse, tags=["Loans"])
def list_loans(
    page: PageQuery = 1,
    size: SizeQuery = 20,
    status_filter: LoanStatus | None = Query(default=None, alias="status"),
    overdue: bool = False,
    current_user: User = Depends(get_current_user),
    loan_service: LoanService = Depends(get_loan_service),
) -> LoansPageResponse:
    _ = current_user
    loans, total = loan_service.list_loans(
        status=status_filter,
        overdue=overdue,
        page=page,
        size=size,
    )
    return LoansPageResponse(items=loans, meta=build_meta(page, size, total))


@router.post(
    "/loans",
    response_model=LoanResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Loans"],
)
def create_loan(
    request: LoanCreateRequest,
    current_user: User = Depends(get_current_user),
    loan_service: LoanService = Depends(get_loan_service),
) -> LoanResponse:
    _ = current_user
    try:
        return loan_service.create_loan(
            user_id=request.user_id,
            book_id=request.book_id,
            borrowed_at=request.borrowed_at,
        )
    except UserNotFoundError as exc:
        raise not_found("User not found") from exc
    except BookNotFoundError as exc:
        raise not_found("Book not found") from exc
    except ActiveLoanLimitExceededError as exc:
        raise conflict("User active loan limit exceeded") from exc
    except BookUnavailableError as exc:
        raise conflict("Book unavailable for loan") from exc


@router.post(
    "/loans/{loan_id}/return",
    response_model=LoanResponse,
    tags=["Loans"],
)
def return_loan(
    loan_id: str,
    request: LoanReturnRequest,
    current_user: User = Depends(get_current_user),
    loan_service: LoanService = Depends(get_loan_service),
) -> LoanResponse:
    _ = current_user
    try:
        return loan_service.return_loan(
            loan_id=loan_id,
            returned_at=request.returned_at,
        )
    except LoanNotFoundError as exc:
        raise not_found("Loan not found") from exc
    except LoanAlreadyReturnedError as exc:
        raise conflict("Loan already returned") from exc


@router.post(
    "/loans/{loan_id}/renew",
    response_model=LoanResponse,
    tags=["Loans"],
)
def renew_loan(
    loan_id: str,
    current_user: User = Depends(get_current_user),
    loan_service: LoanService = Depends(get_loan_service),
) -> LoanResponse:
    _ = current_user
    try:
        return loan_service.renew_loan(loan_id)
    except LoanNotFoundError as exc:
        raise not_found("Loan not found") from exc
    except LoanAlreadyReturnedError as exc:
        raise conflict("Loan already returned") from exc
    except LoanRenewalLimitExceededError as exc:
        raise conflict("Loan renewal limit exceeded") from exc
