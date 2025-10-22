from typing import Generic, Sequence, TypeVar

from pydantic import BaseModel
from pydantic.generics import GenericModel

T = TypeVar("T")


class PaginationMeta(BaseModel):
    total: int
    limit: int
    offset: int


class Paginated(GenericModel, Generic[T]):
    data: Sequence[T]
    meta: PaginationMeta
