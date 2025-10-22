import asyncio

from sqlalchemy import select

from app.db.session import get_session
from app.models.category import Category
from app.models.product import Product
from app.models.supplier import Supplier

SEED_CATEGORIES = [
    {"name": "Beverages", "description": "Soft drinks, coffees, teas"},
    {"name": "Condiments", "description": "Sweet and savory sauces"},
]

SEED_SUPPLIERS = [
    {"company_name": "Exotic Liquids", "country": "UK", "phone": "(171) 555-2222"},
    {"company_name": "New Orleans Cajun Delights", "country": "USA", "phone": "(100) 555-4822"},
]

SEED_PRODUCTS = [
    {
        "product_name": "Chai",
        "supplier_index": 0,
        "category_index": 0,
        "quantity_per_unit": "10 boxes x 20 bags",
        "unit_price": 18.00,
        "units_in_stock": 39,
    },
    {
        "product_name": "Louisiana Hot Spiced Okra",
        "supplier_index": 1,
        "category_index": 1,
        "quantity_per_unit": "24 - 8 oz jars",
        "unit_price": 17.00,
        "units_in_stock": 4,
    },
]


async def seed() -> None:
    async for session in get_session():
        existing_categories = await session.execute(select(Category))
        if existing_categories.scalars().first():
            return
        categories = [Category(**item) for item in SEED_CATEGORIES]
        suppliers = [Supplier(**item) for item in SEED_SUPPLIERS]
        session.add_all(categories + suppliers)
        await session.flush()
        products = []
        for item in SEED_PRODUCTS:
            products.append(
                Product(
                    product_name=item["product_name"],
                    supplier_id=suppliers[item["supplier_index"]].id,
                    category_id=categories[item["category_index"]].id,
                    quantity_per_unit=item.get("quantity_per_unit"),
                    unit_price=item.get("unit_price"),
                    units_in_stock=item.get("units_in_stock"),
                )
            )
        session.add_all(products)
        await session.commit()
        return


def run() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    run()
