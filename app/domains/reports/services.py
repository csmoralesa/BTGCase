from app.domains.books.repositories import BookRepository
from app.domains.loans.repositories import LoanRepository
from app.domains.users.repositories import UserRepository


class ReportService:
    def __init__(
        self,
        user_repository: UserRepository,
        book_repository: BookRepository,
        loan_repository: LoanRepository,
    ) -> None:
        self.user_repository = user_repository
        self.book_repository = book_repository
        self.loan_repository = loan_repository

    def loans_rows(self) -> list[dict]:
        rows = []
        for loan in self.loan_repository.list():
            user = self.user_repository.get_by_id(loan.user_id)
            book = self.book_repository.get_by_id(loan.book_id)
            rows.append(
                {
                    "loan_id": loan.id,
                    "user_email": user.email if user is not None else "",
                    "book_title": book.title if book is not None else "",
                    "borrowed_at": loan.borrowed_at.isoformat(),
                    "due_at": loan.due_at.isoformat(),
                    "returned_at": loan.returned_at.isoformat()
                    if loan.returned_at is not None
                    else "",
                    "fine_amount": f"{loan.fine_amount:.2f}",
                    "status": loan.status.value,
                    "renewals_count": str(loan.renewals_count),
                }
            )
        return rows
