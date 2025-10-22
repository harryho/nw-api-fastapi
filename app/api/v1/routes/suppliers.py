from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import ManagerUser, get_db_session
from app.schemas.pagination import Paginated, PaginationMeta
from app.schemas.supplier import SupplierCreate, SupplierRead, SupplierUpdate
from app.services import supplier as supplier_service

router = APIRouter()


@router.get("/", response_model=Paginated[SupplierRead], summary="List suppliers")
async def list_suppliers(
    limit: int = Query(20, le=100, ge=1),
    offset: int = Query(0, ge=0),
    country: str | None = Query(default=None),
    session: AsyncSession = Depends(get_db_session),
) -> Paginated[SupplierRead]:
    items, total = await supplier_service.list_suppliers(session, limit, offset, country)
    payload = [SupplierRead.model_validate(item) for item in items]
    return Paginated(data=payload, meta=PaginationMeta(total=total, limit=limit, offset=offset))


@router.get("/{supplier_id}", response_model=SupplierRead, summary="Get supplier")
async def get_supplier(supplier_id: int, session: AsyncSession = Depends(get_db_session)) -> SupplierRead:
    supplier = await supplier_service.get_supplier(session, supplier_id)
    if not supplier:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    return SupplierRead.model_validate(supplier)


@router.post("/", response_model=SupplierRead, status_code=status.HTTP_201_CREATED, summary="Create supplier")
async def create_supplier(
    payload: SupplierCreate,
    _manager: ManagerUser,
    session: AsyncSession = Depends(get_db_session),
) -> SupplierRead:
    supplier = await supplier_service.create_supplier(session, payload)
    return SupplierRead.model_validate(supplier)


@router.put("/{supplier_id}", response_model=SupplierRead, summary="Update supplier")
async def update_supplier(
    supplier_id: int,
    payload: SupplierUpdate,
    _manager: ManagerUser,
    session: AsyncSession = Depends(get_db_session),
) -> SupplierRead:
    supplier = await supplier_service.get_supplier(session, supplier_id)
    if not supplier:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    supplier = await supplier_service.update_supplier(session, supplier, payload)
    return SupplierRead.model_validate(supplier)


@router.delete("/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete supplier")
async def delete_supplier(
    supplier_id: int,
    _manager: ManagerUser,
    session: AsyncSession = Depends(get_db_session),
) -> None:
    supplier = await supplier_service.get_supplier(session, supplier_id)
    if not supplier:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    await supplier_service.delete_supplier(session, supplier)
