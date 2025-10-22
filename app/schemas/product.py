from decimal import Decimal

from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    product_name: str = Field(..., max_length=40)
    supplier_id: int | None = None
    category_id: int | None = None
    quantity_per_unit: str | None = Field(default=None, max_length=20)
    unit_price: Decimal | None = Field(default=None, ge=0)
    units_in_stock: int | None = Field(default=None, ge=0)
    units_on_order: int | None = Field(default=None, ge=0)
    reorder_level: int | None = Field(default=None, ge=0)
    discontinued: bool = False


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    product_name: str | None = Field(default=None, max_length=40)
    supplier_id: int | None = None
    category_id: int | None = None
    quantity_per_unit: str | None = Field(default=None, max_length=20)
    unit_price: Decimal | None = Field(default=None, ge=0)
    units_in_stock: int | None = Field(default=None, ge=0)
    units_on_order: int | None = Field(default=None, ge=0)
    reorder_level: int | None = Field(default=None, ge=0)
    discontinued: bool | None = None


class ProductRead(ProductBase):
    id: int

    class Config:
        from_attributes = True
