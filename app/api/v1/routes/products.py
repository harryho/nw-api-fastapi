from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import ManagerUser, get_db_session
from app.schemas.pagination import Paginated, PaginationMeta
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate
from app.services import product as product_service

router = APIRouter()


@router.get("/", response_model=Paginated[ProductRead], summary="List products")
async def list_products(
    limit: int = Query(20, le=100, ge=1),
    offset: int = Query(0, ge=0),
    name: str | None = Query(default=None, description="Filter by product name"),
    category_id: int | None = Query(default=None),
    supplier_id: int | None = Query(default=None),
    discontinued: bool | None = Query(default=None),
    session: AsyncSession = Depends(get_db_session),
) -> Paginated[ProductRead]:
    items, total = await product_service.list_products(
        session=session,
        limit=limit,
        offset=offset,
        name=name,
        category_id=category_id,
        supplier_id=supplier_id,
        discontinued=discontinued,
    )
    payload = [ProductRead.model_validate(item) for item in items]
    return Paginated(data=payload, meta=PaginationMeta(total=total, limit=limit, offset=offset))


@router.get("/{product_id}", response_model=ProductRead, summary="Get product")
async def get_product(product_id: int, session: AsyncSession = Depends(get_db_session)) -> ProductRead:
    product = await product_service.get_product(session, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return ProductRead.model_validate(product)


@router.post("/", response_model=ProductRead, status_code=status.HTTP_201_CREATED, summary="Create product")
async def create_product(
    payload: ProductCreate,
    _manager: ManagerUser,
    session: AsyncSession = Depends(get_db_session),
) -> ProductRead:
    product = await product_service.create_product(session, payload)
    return ProductRead.model_validate(product)


@router.put("/{product_id}", response_model=ProductRead, summary="Update product")
async def update_product(
    product_id: int,
    payload: ProductUpdate,
    _manager: ManagerUser,
    session: AsyncSession = Depends(get_db_session),
) -> ProductRead:
    product = await product_service.get_product(session, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    product = await product_service.update_product(session, product, payload)
    return ProductRead.model_validate(product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete product")
async def delete_product(
    product_id: int,
    _manager: ManagerUser,
    session: AsyncSession = Depends(get_db_session),
) -> None:
    product = await product_service.get_product(session, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    await product_service.delete_product(session, product)
