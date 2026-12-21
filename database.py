import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "online_shop.db"


def get_conn():
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            brand TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            price REAL NOT NULL CHECK (price > 0),
            stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
            rating REAL CHECK (rating IS NULL OR (rating >= 0 AND rating <= 5)),
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );
    """)

    if conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO categories (name) VALUES (?)",
            [("Laptops",), ("Peripherals",), ("Audio",), ("Accessories",)],
        )

    if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
        sample = [
            ("LAP-001", "MacBook Air M2", "Apple", 1, 145000.0, 8, 4.9),
            ("LAP-002", "ThinkPad E14", "Lenovo", 1, 112000.0, 12, 4.6),
            ("LAP-003", "IdeaPad Slim 5", "Lenovo", 1, 88500.0, 15, 4.4),
            ("PER-001", "MX Master 3S Mouse", "Logitech", 2, 12500.0, 25, 4.8),
            ("PER-002", "Keychron K2 Keyboard", "Keychron", 2, 11800.0, 18, 4.7),
            ("PER-003", "HD Webcam C920", "Logitech", 2, 9200.0, 4, 4.5),
            ("AUD-001", "Sony WH-1000XM5", "Sony", 3, 46000.0, 7, 4.8),
            ("AUD-002", "Galaxy Buds FE", "Samsung", 3, 9500.0, 32, 4.3),
            ("AUD-003", "Blue Yeti Mic", "Logitech", 3, 16500.0, 0, 4.6),
            ("ACC-001", "7-in-1 USB-C Hub", "Anker", 4, 5400.0, 40, 4.5),
            ("ACC-002", "Aluminum Laptop Stand", "Ugreen", 4, 3200.0, 55, 4.4),
            ("ACC-003", "65W GaN Fast Charger", "Anker", 4, 4800.0, 28, None),
        ]
        conn.executemany(
            """INSERT INTO products
               (sku, name, brand, category_id, price, stock, rating)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            sample,
        )

    conn.commit()
    conn.close()