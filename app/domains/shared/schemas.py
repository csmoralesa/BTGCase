from pydantic import BaseModel


class PaginationMeta(BaseModel):
    page: int
    size: int
    total: int


def build_meta(page: int, size: int, total: int) -> PaginationMeta:
    return PaginationMeta(page=page, size=size, total=total)
