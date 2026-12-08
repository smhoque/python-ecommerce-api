
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException  # pyright: ignore[reportMissingImports]
from pydantic import BaseModel, Field

app = FastAPI(
    title="Production E-Commerce API",
    description="Cloud-native product management API",
    version="1.0.0"
)


class Product(BaseModel):
    id: int
    name: str = Field(min_length=2, max_length=100)
    price: float = Field(gt=0)


products = [
    Product(id=1, name="Laptop", price=1200),
    Product(id=2, name="Keyboard", price=80),
    Product(id=3, name="Monitor", price=350)
]


@app.get("/")
def home():
    return {
        "application": "E-Commerce API",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.get("/api/products")
def get_products():
    return {
        "count": len(products),
        "products": products
    }


@app.get("/api/products/{product_id}")
def get_product(product_id: int):
    for product in products:
        if product.id == product_id:
            return product

    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )
