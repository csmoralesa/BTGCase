from datetime import date, timedelta

from app.domains.books.repositories import BookRepository
from app.domains.loans.entities import LoanStatus
from app.domains.loans.repositories import LoanRepository
from app.domains.users.repositories import UserRepository


class NotificationService:
    def __init__(
        self,
        user_repository: UserRepository,
        book_repository: BookRepository,
        loan_repository: LoanRepository,
    ) -> None:
        self.user_repository = user_repository
        self.book_repository = book_repository
        self.loan_repository = loan_repository

    def due_notifications(self, days: int = 3, today: date | None = None) -> list[dict]:
        reference_date = today or date.today()
        max_due_date = reference_date + timedelta(days=days)
        notifications = []
        for loan in self.loan_repository.list_by_status(LoanStatus.ACTIVE):
            if reference_date <= loan.due_at <= max_due_date:
                user = self.user_repository.get_by_id(loan.user_id)
                book = self.book_repository.get_by_id(loan.book_id)
                notifications.append(
                    {
                        "loan_id": loan.id,
                        "user_id": loan.user_id,
                        "user_email": user.email if user is not None else None,
                        "book_id": loan.book_id,
                        "book_title": book.title if book is not None else None,
                        "due_at": loan.due_at,
                        "message": "Loan is close to its due date",
                    }
                )
        return notifications
