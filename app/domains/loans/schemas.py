from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from app.domains.loans.entities import LoanStatus
from app.domains.shared.schemas import PaginationMeta


class LoanCreateRequest(BaseModel):
    user_id: str = Field(min_length=1)
    book_id: str = Field(min_length=1)
    borrowed_at: date | None = None


class LoanReturnRequest(BaseModel):
    returned_at: date | None = None


class LoanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    book_id: str
    borrowed_at: date
    due_at: date
    returned_at: date | None
    fine_amount: float
    status: LoanStatus
    renewals_count: int


class LoansPageResponse(BaseModel):
    items: list[LoanResponse]
    meta: PaginationMeta
