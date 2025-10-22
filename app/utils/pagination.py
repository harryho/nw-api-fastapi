from typing import Any, Generic, Iterable, TypeVar

from fastapi import Query
from fastapi_pagination import LimitOffsetPage
from fastapi_pagination.bases import AbstractParams
from fastapi_pagination.limit_offset import LimitOffsetParams

T = TypeVar("T")


def pagination_params(limit: int = Query(20, le=100, ge=1), offset: int = Query(0, ge=0)) -> AbstractParams:
    return LimitOffsetParams(limit=limit, offset=offset)


class PaginatedResponse(LimitOffsetPage[T], Generic[T]):
    pass


def to_paginated(items: Iterable[Any], total: int, params: LimitOffsetParams) -> LimitOffsetPage[Any]:
    return LimitOffsetPage(items=list(items), total=total, limit=params.limit, offset=params.offset)
