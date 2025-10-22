from pydantic import BaseModel, Field


class SupplierBase(BaseModel):
    company_name: str = Field(..., max_length=40)
    contact_name: str | None = Field(default=None, max_length=30)
    contact_title: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=60)
    city: str | None = Field(default=None, max_length=15)
    region: str | None = Field(default=None, max_length=15)
    postal_code: str | None = Field(default=None, max_length=10)
    country: str | None = Field(default=None, max_length=15)
    phone: str | None = Field(default=None, max_length=24)


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(BaseModel):
    company_name: str | None = Field(default=None, max_length=40)
    contact_name: str | None = Field(default=None, max_length=30)
    contact_title: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=60)
    city: str | None = Field(default=None, max_length=15)
    region: str | None = Field(default=None, max_length=15)
    postal_code: str | None = Field(default=None, max_length=10)
    country: str | None = Field(default=None, max_length=15)
    phone: str | None = Field(default=None, max_length=24)


class SupplierRead(SupplierBase):
    id: int

    class Config:
        from_attributes = True
