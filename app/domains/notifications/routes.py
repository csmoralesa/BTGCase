from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.domains.notifications.schemas import NotificationResponse
from app.domains.notifications.services import NotificationService
from app.domains.users.entities import User
from app.presentation.dependencies import get_current_user, get_notification_service


router = APIRouter()


@router.get(
    "/notifications/due-soon",
    response_model=list[NotificationResponse],
    tags=["Notifications"],
)
def list_due_notifications(
    days: Annotated[int, Query(ge=0, le=30)] = 3,
    current_user: User = Depends(get_current_user),
    notification_service: NotificationService = Depends(get_notification_service),
) -> list[NotificationResponse]:
    _ = current_user
    return notification_service.due_notifications(days=days)
