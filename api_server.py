import sqlite3
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

import database as db


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="Online Shopping Product Database API", lifespan=lifespan)

ALLOWED_SORT = {"id": "p.id", "price": "p.price", "stock": "p.stock", "rating": "p.rating"}

BASE_SELECT = """
    SELECT p.id, p.sku, p.name, p.brand, p.category_id,
           c.name AS category_name, p.price, p.stock, p.rating
    FROM products p
    JOIN categories c ON p.category_id = c.id
"""


class ProductCreate(BaseModel):
    sku: str = Field(..., min_length=3)
    name: str = Field(..., min_length=2)
    brand: str = Field(..., min_length=1)
    category_id: int = Field(..., gt=0)
    price: float = Field(..., gt=0)
    stock: int = Field(0, ge=0)
    rating: float | None = Field(default=None, ge=0, le=5)


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2)
    brand: str | None = Field(default=None, min_length=1)
    price: float | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)
    rating: float | None = Field(default=None, ge=0, le=5)


@app.get("/")
def home():
    conn = db.get_conn()
    total = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    conn.close()
    return {"status": "running", "total_products": total, "docs": "/docs"}


@app.get("/categories")
def get_categories():
    conn = db.get_conn()
    rows = conn.execute("SELECT * FROM categories ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/products")
def get_products(
    category: str | None = None,
    search: str | None = None,
    sort_by: str = Query("id"),
    order: str = Query("asc"),
):
    if sort_by not in ALLOWED_SORT:
        raise HTTPException(status_code=400, detail="sort_by must be id, price, stock, or rating")
    sql = BASE_SELECT
    filters, params = [], []
    if category:
        filters.append("LOWER(c.name) = LOWER(?)")
        params.append(category)
    if search:
        filters.append("(p.name LIKE ? OR p.brand LIKE ? OR p.sku LIKE ?)")
        params.extend([f"%{search}%"] * 3)
    if filters:
        sql += " WHERE " + " AND ".join(filters)
    direction = "DESC" if order.lower() == "desc" else "ASC"
    sql += f" ORDER BY {ALLOWED_SORT[sort_by]} {direction}"

    conn = db.get_conn()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/products/{product_id}")
def get_product(product_id: int):
    conn = db.get_conn()
    row = conn.execute(f"{BASE_SELECT} WHERE p.id = ?", (product_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Product not found")
    return dict(row)


@app.post("/products", status_code=201)
def create_product(item: ProductCreate):
    conn = db.get_conn()
    try:
        cat = conn.execute("SELECT id FROM categories WHERE id = ?", (item.category_id,)).fetchone()
        if not cat:
            raise HTTPException(status_code=404, detail="category_id does not exist")
        cur = conn.execute(
            """INSERT INTO products (sku, name, brand, category_id, price, stock, rating)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (item.sku.strip().upper(), item.name.strip(), item.brand.strip(),
             item.category_id, item.price, item.stock, item.rating),
        )
        conn.commit()
        row = conn.execute(f"{BASE_SELECT} WHERE p.id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)
    except sqlite3.IntegrityError:
        conn.rollback()
        raise HTTPException(status_code=409, detail="SKU already exists")
    finally:
        conn.close()


@app.put("/products/{product_id}")
def update_product(product_id: int, item: ProductUpdate):
    updates = item.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided to update")
    conn = db.get_conn()
    if not conn.execute("SELECT id FROM products WHERE id = ?", (product_id,)).fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Product not found")
    sets = ", ".join(f"{k} = ?" for k in updates)
    conn.execute(f"UPDATE products SET {sets} WHERE id = ?", list(updates.values()) + [product_id])
    conn.commit()
    row = conn.execute(f"{BASE_SELECT} WHERE p.id = ?", (product_id,)).fetchone()
    conn.close()
    return dict(row)


@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    conn = db.get_conn()
    row = conn.execute(f"{BASE_SELECT} WHERE p.id = ?", (product_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Product not found")
    conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return {"message": "Deleted", "product": dict(row)}


@app.get("/stats")
def get_stats():
    conn = db.get_conn()
    row = conn.execute("""
        SELECT COUNT(*) AS total_products,
               SUM(stock) AS total_units,
               ROUND(SUM(price * stock), 2) AS total_value_npr,
               ROUND(AVG(price), 2) AS avg_price_npr
        FROM products
    """).fetchone()
    conn.close()
    return dict(row)