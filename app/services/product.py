from sqlalchemy import and_, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


async def list_products(
    session: AsyncSession,
    limit: int,
    offset: int,
    name: str | None = None,
    category_id: int | None = None,
    supplier_id: int | None = None,
    discontinued: bool | None = None,
) -> tuple[list[Product], int]:
    conditions = []
    if name:
        conditions.append(Product.product_name.ilike(f"%{name}%"))
    if category_id:
        conditions.append(Product.category_id == category_id)
    if supplier_id:
        conditions.append(Product.supplier_id == supplier_id)
    if discontinued is not None:
        conditions.append(Product.discontinued == discontinued)
    clause = and_(*conditions) if conditions else True
    total_result = await session.execute(select(func.count(Product.id)).where(clause))
    total = total_result.scalar_one()
    result = await session.execute(
        select(Product).where(clause).order_by(Product.product_name).offset(offset).limit(limit)
    )
    return list(result.scalars().unique()), total


async def get_product(session: AsyncSession, product_id: int) -> Product | None:
    return await session.get(Product, product_id)


async def create_product(session: AsyncSession, data: ProductCreate) -> Product:
    product = Product(**data.model_dump())
    session.add(product)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise ValueError("Product already exists") from exc
    await session.refresh(product)
    return product


async def update_product(session: AsyncSession, product: Product, data: ProductUpdate) -> Product:
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(product, key, value)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise ValueError("Product update failed") from exc
    await session.refresh(product)
    return product


async def delete_product(session: AsyncSession, product: Product) -> None:
    await session.delete(product)
    await session.commit()
