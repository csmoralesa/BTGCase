from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domains.shared.schemas import PaginationMeta


class UserCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(
        min_length=8,
        max_length=128,
        json_schema_extra={"writeOnly": True},
    )
    active: bool = True

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized_email = value.strip().lower()
        if "@" not in normalized_email or "." not in normalized_email.split("@")[-1]:
            raise ValueError("Invalid email address")
        return normalized_email


class UserUpdateRequest(UserCreateRequest):
    pass


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: str
    active: bool


class UsersPageResponse(BaseModel):
    items: list[UserResponse]
    meta: PaginationMeta


class TokenRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return UserCreateRequest.validate_email(value)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
