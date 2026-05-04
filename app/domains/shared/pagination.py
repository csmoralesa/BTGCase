from typing import TypeVar


T = TypeVar("T")


def paginate(items: list[T], page: int, size: int) -> tuple[list[T], int]:
    start = (page - 1) * size
    end = start + size
    return items[start:end], len(items)
