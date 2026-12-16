import sqlite3
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from database import get_connection, init_db

app = FastAPI(
    title="Skincare Products API",
    description="FastAPI service backed by SQLite for skincare product records.",
    version="1.0.0",
)


class ProductCreate(BaseModel):
    product_name: str = Field(..., min_length=1, max_length=255)
    product_type: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., ge=0)
    ingredients: str = Field(..., min_length=1)


class ProductRecord(ProductCreate):
    id: int


@app.on_event("startup")
def on_startup() -> None:
    init_db(seed_limit=6)


@app.post("/products", response_model=ProductRecord, status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO skincare_products (product_name, product_type, price, ingredients)
            VALUES (?, ?, ?, ?)
            """,
            (
                product.product_name.strip(),
                product.product_type.strip(),
                round(product.price, 2),
                product.ingredients.strip(),
            ),
        )
        conn.commit()
        new_id = cursor.lastrowid
        cursor.execute("SELECT * FROM skincare_products WHERE id = ?", (new_id,))
        row = cursor.fetchone()
        conn.close()
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to fetch created product.",
            )
        return dict(row)
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error while inserting product: {exc}",
        ) from exc


@app.get("/products", response_model=list[ProductRecord])
def get_products():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM skincare_products ORDER BY id ASC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error while fetching products: {exc}",
        ) from exc
