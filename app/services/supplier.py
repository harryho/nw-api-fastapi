from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.supplier import Supplier
from app.schemas.supplier import SupplierCreate, SupplierUpdate


async def list_suppliers(session: AsyncSession, limit: int, offset: int, country: str | None = None) -> tuple[list[Supplier], int]:
    query = select(Supplier)
    count_query = select(func.count(Supplier.id))
    if country:
        query = query.where(Supplier.country == country)
        count_query = count_query.where(Supplier.country == country)
    total = (await session.execute(count_query)).scalar_one()
    result = await session.execute(query.order_by(Supplier.company_name).offset(offset).limit(limit))
    return list(result.scalars().unique()), total


async def get_supplier(session: AsyncSession, supplier_id: int) -> Supplier | None:
    return await session.get(Supplier, supplier_id)


async def create_supplier(session: AsyncSession, data: SupplierCreate) -> Supplier:
    supplier = Supplier(**data.model_dump())
    session.add(supplier)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise ValueError("Supplier already exists") from exc
    await session.refresh(supplier)
    return supplier


async def update_supplier(session: AsyncSession, supplier: Supplier, data: SupplierUpdate) -> Supplier:
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(supplier, key, value)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise ValueError("Supplier update failed") from exc
    await session.refresh(supplier)
    return supplier


async def delete_supplier(session: AsyncSession, supplier: Supplier) -> None:
    await session.delete(supplier)
    await session.commit()
