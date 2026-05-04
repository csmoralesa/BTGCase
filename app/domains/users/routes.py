from fastapi import APIRouter, Depends, Response, status

from app.application.exceptions import (
    InvalidCredentialsError,
    UserEmailAlreadyExistsError,
    UserNotFoundError,
)
from app.application.security import create_access_token
from app.domains.loans.schemas import LoansPageResponse
from app.domains.loans.services import LoanService
from app.domains.shared.http_errors import conflict, not_found, unauthorized
from app.domains.shared.query_params import PageQuery, SizeQuery
from app.domains.shared.schemas import build_meta
from app.domains.users.entities import User
from app.domains.users.schemas import (
    TokenRequest,
    TokenResponse,
    UserCreateRequest,
    UserResponse,
    UsersPageResponse,
    UserUpdateRequest,
)
from app.domains.users.services import UserService
from app.presentation.dependencies import (
    get_current_user,
    get_loan_service,
    get_user_service,
)


router = APIRouter()


@router.post("/auth/token", response_model=TokenResponse, tags=["Auth"])
def create_token(
    request: TokenRequest,
    user_service: UserService = Depends(get_user_service),
) -> TokenResponse:
    try:
        user = user_service.authenticate_user(request.email, request.password)
    except InvalidCredentialsError as exc:
        raise unauthorized("Invalid email or password") from exc

    return TokenResponse(access_token=create_access_token(user.id))


@router.get("/users", response_model=UsersPageResponse, tags=["Users"])
def list_users(
    page: PageQuery = 1,
    size: SizeQuery = 20,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
) -> UsersPageResponse:
    _ = current_user
    users, total = user_service.list_users(page=page, size=size)
    return UsersPageResponse(items=users, meta=build_meta(page, size, total))


@router.get("/users/{user_id}", response_model=UserResponse, tags=["Users"])
def get_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    _ = current_user
    try:
        return user_service.get_user(user_id)
    except UserNotFoundError as exc:
        raise not_found("User not found") from exc


@router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Users"],
)
def create_user(
    request: UserCreateRequest,
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    try:
        return user_service.create_user(
            name=request.name,
            email=request.email,
            password=request.password,
            active=request.active,
        )
    except UserEmailAlreadyExistsError as exc:
        raise conflict("User email already exists") from exc


@router.put("/users/{user_id}", response_model=UserResponse, tags=["Users"])
def update_user(
    user_id: str,
    request: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    _ = current_user
    try:
        return user_service.update_user(
            user_id=user_id,
            name=request.name,
            email=request.email,
            password=request.password,
            active=request.active,
        )
    except UserNotFoundError as exc:
        raise not_found("User not found") from exc
    except UserEmailAlreadyExistsError as exc:
        raise conflict("User email already exists") from exc


@router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Users"],
)
def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
) -> Response:
    _ = current_user
    try:
        user_service.delete_user(user_id)
    except UserNotFoundError as exc:
        raise not_found("User not found") from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/users/{user_id}/loans",
    response_model=LoansPageResponse,
    tags=["Users", "Loans"],
)
def list_user_loans(
    user_id: str,
    page: PageQuery = 1,
    size: SizeQuery = 20,
    current_user: User = Depends(get_current_user),
    loan_service: LoanService = Depends(get_loan_service),
) -> LoansPageResponse:
    _ = current_user
    try:
        loans, total = loan_service.list_user_loans(user_id, page=page, size=size)
    except UserNotFoundError as exc:
        raise not_found("User not found") from exc
    return LoansPageResponse(items=loans, meta=build_meta(page, size, total))
