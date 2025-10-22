"""Initial schema

Revision ID: 20241021_0001
Revises: 
Create Date: 2025-10-21 00:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20241021_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=40), nullable=False, unique=True),
        sa.Column("description", sa.String(length=200), nullable=True),
    )
    op.create_table(
        "suppliers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company_name", sa.String(length=40), nullable=False, unique=True),
        sa.Column("contact_name", sa.String(length=30), nullable=True),
        sa.Column("contact_title", sa.String(length=30), nullable=True),
        sa.Column("address", sa.String(length=60), nullable=True),
        sa.Column("city", sa.String(length=15), nullable=True),
        sa.Column("region", sa.String(length=15), nullable=True),
        sa.Column("postal_code", sa.String(length=10), nullable=True),
        sa.Column("country", sa.String(length=15), nullable=True),
        sa.Column("phone", sa.String(length=24), nullable=True),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False, unique=True),
        sa.Column("full_name", sa.String(length=255), nullable=True),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("roles", sa.ARRAY(sa.String()), nullable=False, server_default="{viewer}"),
    )
    op.create_table(
        "products",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("product_name", sa.String(length=40), nullable=False, unique=True),
        sa.Column("supplier_id", sa.Integer(), sa.ForeignKey("suppliers.id"), nullable=True),
        sa.Column("category_id", sa.Integer(), sa.ForeignKey("categories.id"), nullable=True),
        sa.Column("quantity_per_unit", sa.String(length=20), nullable=True),
        sa.Column("unit_price", sa.Numeric(10, 2), nullable=True),
        sa.Column("units_in_stock", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("units_on_order", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("reorder_level", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("discontinued", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_table("products")
    op.drop_table("users")
    op.drop_table("suppliers")
    op.drop_table("categories")
