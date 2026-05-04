from uuid import uuid4

from app.application.exceptions import (
    InvalidCredentialsError,
    UserEmailAlreadyExistsError,
    UserNotFoundError,
)
from app.application.security import hash_password, verify_password
from app.domains.shared.pagination import paginate
from app.domains.users.entities import User
from app.domains.users.repositories import UserRepository


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    def list_users(self, page: int = 1, size: int = 20) -> tuple[list[User], int]:
        return paginate(self.repository.list(), page, size)

    def get_user(self, user_id: str) -> User:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError
        return user

    def create_user(
        self,
        name: str,
        email: str,
        password: str,
        active: bool = True,
    ) -> User:
        existing_user = self.repository.get_by_email(email)
        if existing_user is not None:
            raise UserEmailAlreadyExistsError

        user = User(
            id=str(uuid4()),
            name=name,
            email=email,
            password_hash=hash_password(password),
            active=active,
        )
        return self.repository.create(user)

    def update_user(
        self,
        user_id: str,
        name: str,
        email: str,
        password: str,
        active: bool,
    ) -> User:
        current_user = self.repository.get_by_id(user_id)
        if current_user is None:
            raise UserNotFoundError

        user_with_email = self.repository.get_by_email(email)
        if user_with_email is not None and user_with_email.id != user_id:
            raise UserEmailAlreadyExistsError

        updated_user = User(
            id=user_id,
            name=name,
            email=email,
            password_hash=hash_password(password),
            active=active,
        )
        return self.repository.update(updated_user)

    def delete_user(self, user_id: str) -> None:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError
        self.repository.delete(user_id)

    def authenticate_user(self, email: str, password: str) -> User:
        user = self.repository.get_by_email(email)
        if user is None:
            raise InvalidCredentialsError
        if not user.active:
            raise InvalidCredentialsError
        if not verify_password(password, user.password_hash):
            raise InvalidCredentialsError
        return user
