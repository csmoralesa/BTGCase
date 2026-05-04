from datetime import date

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    loan_id: str
    user_id: str
    user_email: str | None
    book_id: str
    book_title: str | None
    due_at: date
    message: str
