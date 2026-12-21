# Online Shopping Product Database API

Data Science practical assignment — Kathmandu University (Department of Artificial Intelligence).

A simple 3-tier project where a Python / Jupyter client communicates with a SQLite database **only** through a FastAPI server using HTTP requests and JSON.

## Architecture
`client_analysis.ipynb` (`requests`, `pandas`, `matplotlib`) ⇄ `api_server.py` (FastAPI) ⇄ `online_shop.db` (SQLite: `categories` 1—N `products`)

## Entity-Relationship (ER) Diagram

### Chen Notation
![Online Shopping Product Database ER Diagram (Chen Notation)](er_diagram.png)

### Schema Definition (Mermaid ER)
```mermaid
erDiagram
    CATEGORIES ||--o{ PRODUCTS : "has"

    CATEGORIES {
        int id PK
        text name
    }

    PRODUCTS {
        int id PK
        text sku
        text name
        text brand
        int category_id FK
        real price
        int stock
        real rating "nullable"
    }
```

## Project Files
- `database.py` — Creates the SQLite tables and seeds 4 categories and 12 sample products
- `api_server.py` — FastAPI server with CRUD, filtering, search, sorting, and stats endpoints
- `client_analysis.ipynb` — Python client sending POST/GET/PUT/DELETE requests, analyzing with Pandas, and plotting charts
- `online_shop.db` — Persistent SQLite database file
- `er_diagram.png` — Chen-notation ER diagram for the SQLite schema
- `requirements.txt` — Required Python packages

## API Endpoints
| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | Health check and total product count |
| GET | `/categories` | List all product categories |
| GET | `/products` | List products (`?category=`, `?search=`, `?sort_by=`, `?order=`) |
| GET | `/products/{id}` | Get one product by ID |
| POST | `/products` | Validate JSON and save a new product |
| PUT | `/products/{id}` | Update fields of an existing product |
| DELETE | `/products/{id}` | Delete a product by ID |
| GET | `/stats` | SQL inventory summary metrics |

## How to Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn api_server:app --port 8001
```
Open `http://127.0.0.1:8001/docs` for Swagger UI, then open `client_analysis.ipynb`, select the `.venv` kernel, and click **Run All**.
