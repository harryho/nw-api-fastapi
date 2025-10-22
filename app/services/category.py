from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


async def list_categories(session: AsyncSession, limit: int, offset: int) -> tuple[list[Category], int]:
    total_result = await session.execute(select(func.count(Category.id)))
    total = total_result.scalar_one()
    result = await session.execute(select(Category).order_by(Category.name).offset(offset).limit(limit))
    return list(result.scalars().unique()), total


async def get_category(session: AsyncSession, category_id: int) -> Category | None:
    return await session.get(Category, category_id)


async def create_category(session: AsyncSession, data: CategoryCreate) -> Category:
    category = Category(**data.model_dump())
    session.add(category)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise ValueError("Category already exists") from exc
    await session.refresh(category)
    return category


async def update_category(session: AsyncSession, category: Category, data: CategoryUpdate) -> Category:
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(category, key, value)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise ValueError("Category update failed") from exc
    await session.refresh(category)
    return category


async def delete_category(session: AsyncSession, category: Category) -> None:
    await session.delete(category)
    await session.commit()
