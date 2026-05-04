from dataclasses import replace
from datetime import date, timedelta
from uuid import uuid4

from app.application.exceptions import (
    ActiveLoanLimitExceededError,
    BookNotFoundError,
    BookUnavailableError,
    LoanAlreadyReturnedError,
    LoanNotFoundError,
    LoanRenewalLimitExceededError,
    UserNotFoundError,
)
from app.domains.books.repositories import BookRepository
from app.domains.loans.entities import Loan, LoanStatus
from app.domains.loans.repositories import LoanRepository
from app.domains.shared.pagination import paginate
from app.domains.users.repositories import UserRepository


DEFAULT_LOAN_DAYS = 14
FINE_PER_OVERDUE_DAY = 2.0
MAX_ACTIVE_LOANS_PER_USER = 3
MAX_RENEWALS_PER_LOAN = 2


class LoanService:
    def __init__(
        self,
        user_repository: UserRepository,
        book_repository: BookRepository,
        loan_repository: LoanRepository,
    ) -> None:
        self.user_repository = user_repository
        self.book_repository = book_repository
        self.loan_repository = loan_repository

    def list_loans(
        self,
        status: LoanStatus | None = None,
        overdue: bool = False,
        page: int = 1,
        size: int = 20,
        today: date | None = None,
    ) -> tuple[list[Loan], int]:
        loans = (
            self.loan_repository.list_by_status(status)
            if status is not None
            else self.loan_repository.list()
        )
        if overdue:
            reference_date = today or date.today()
            loans = [
                loan
                for loan in loans
                if loan.status == LoanStatus.ACTIVE and loan.due_at < reference_date
            ]
        return paginate(loans, page, size)

    def list_user_loans(
        self,
        user_id: str,
        page: int = 1,
        size: int = 20,
    ) -> tuple[list[Loan], int]:
        if self.user_repository.get_by_id(user_id) is None:
            raise UserNotFoundError
        return paginate(self.loan_repository.list_by_user(user_id), page, size)

    def create_loan(
        self,
        user_id: str,
        book_id: str,
        borrowed_at: date | None = None,
    ) -> Loan:
        if self.user_repository.get_by_id(user_id) is None:
            raise UserNotFoundError

        book = self.book_repository.get_by_id(book_id)
        if book is None:
            raise BookNotFoundError

        active_user_loans = [
            loan
            for loan in self.loan_repository.list_by_user(user_id)
            if loan.status == LoanStatus.ACTIVE
        ]
        if len(active_user_loans) >= MAX_ACTIVE_LOANS_PER_USER:
            raise ActiveLoanLimitExceededError

        active_book_loans = [
            loan
            for loan in self.loan_repository.list_by_book(book_id)
            if loan.status == LoanStatus.ACTIVE
        ]
        if len(active_book_loans) >= book.total_copies:
            raise BookUnavailableError

        start_date = borrowed_at or date.today()
        loan = Loan(
            id=str(uuid4()),
            user_id=user_id,
            book_id=book_id,
            borrowed_at=start_date,
            due_at=start_date + timedelta(days=DEFAULT_LOAN_DAYS),
        )
        return self.loan_repository.create(loan)

    def return_loan(self, loan_id: str, returned_at: date | None = None) -> Loan:
        loan = self.loan_repository.get_by_id(loan_id)
        if loan is None:
            raise LoanNotFoundError
        if loan.status == LoanStatus.RETURNED:
            raise LoanAlreadyReturnedError

        return_date = returned_at or date.today()
        overdue_days = max((return_date - loan.due_at).days, 0)
        fine_amount = overdue_days * FINE_PER_OVERDUE_DAY
        returned_loan = replace(
            loan,
            returned_at=return_date,
            fine_amount=fine_amount,
            status=LoanStatus.RETURNED,
        )
        return self.loan_repository.update(returned_loan)

    def renew_loan(self, loan_id: str) -> Loan:
        loan = self.loan_repository.get_by_id(loan_id)
        if loan is None:
            raise LoanNotFoundError
        if loan.status == LoanStatus.RETURNED:
            raise LoanAlreadyReturnedError
        if loan.renewals_count >= MAX_RENEWALS_PER_LOAN:
            raise LoanRenewalLimitExceededError

        renewed_loan = replace(
            loan,
            due_at=loan.due_at + timedelta(days=DEFAULT_LOAN_DAYS),
            renewals_count=loan.renewals_count + 1,
        )
        return self.loan_repository.update(renewed_loan)
