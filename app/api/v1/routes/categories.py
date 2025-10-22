from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CurrentUser, ManagerUser, get_db_session
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from app.schemas.pagination import Paginated, PaginationMeta
from app.services import category as category_service

router = APIRouter()


@router.get("/", response_model=Paginated[CategoryRead], summary="List categories")
async def list_categories(
    _viewer: CurrentUser,
    limit: int = Query(20, le=100, ge=1),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_db_session),
) -> Paginated[CategoryRead]:
    items, total = await category_service.list_categories(session, limit, offset)
    payload = [CategoryRead.model_validate(item) for item in items]
    return Paginated(data=payload, meta=PaginationMeta(total=total, limit=limit, offset=offset))


@router.get("/{category_id}", response_model=CategoryRead, summary="Get category")
async def get_category(
    category_id: int,
    _viewer: CurrentUser,
    session: AsyncSession = Depends(get_db_session),
) -> CategoryRead:
    category = await category_service.get_category(session, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return CategoryRead.model_validate(category)


@router.post("/", response_model=CategoryRead, status_code=status.HTTP_201_CREATED, summary="Create category")
async def create_category(
    payload: CategoryCreate,
    _manager: ManagerUser,
    session: AsyncSession = Depends(get_db_session),
) -> CategoryRead:
    category = await category_service.create_category(session, payload)
    return CategoryRead.model_validate(category)


@router.put("/{category_id}", response_model=CategoryRead, summary="Update category")
async def update_category(
    category_id: int,
    payload: CategoryUpdate,
    _manager: ManagerUser,
    session: AsyncSession = Depends(get_db_session),
) -> CategoryRead:
    category = await category_service.get_category(session, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    category = await category_service.update_category(session, category, payload)
    return CategoryRead.model_validate(category)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete category")
async def delete_category(
    category_id: int,
    _manager: ManagerUser,
    session: AsyncSession = Depends(get_db_session),
) -> None:
    category = await category_service.get_category(session, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    await category_service.delete_category(session, category)
