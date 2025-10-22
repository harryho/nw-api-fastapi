from fastapi import APIRouter

from app.api.v1.routes import auth, categories, products, suppliers

router = APIRouter()
router.include_router(auth.router, tags=["Auth"], prefix="/auth")
router.include_router(categories.router, tags=["Categories"], prefix="/categories")
router.include_router(products.router, tags=["Products"], prefix="/products")
router.include_router(suppliers.router, tags=["Suppliers"], prefix="/suppliers")
