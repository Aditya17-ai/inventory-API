# Inventory Management System API

A backend API to track products in a warehouse.

## Tech Stack
- FastAPI
- SQLite + SQLAlchemy

## Features
- Product CRUD (name, description, stock_quantity)
- Inventory logic: stock cannot go below zero
- Increase/decrease stock endpoints with proper 400 errors on invalid operations

## Setup

1) Create and use the virtual environment
- PowerShell (Windows):
```
.\.venv\Scripts\Activate.ps1
```
- CMD (Windows):
```
.\.venv\Scripts\activate.bat
```
- Bash (WSL/macOS/Linux):
```
source .venv/bin/activate
```

2) Install dependencies
```
pip install -r requirements.txt
```

3) Run the server
```
uvicorn app.main:app --reload --port 8000
```

## Example requests

- Create product
```
curl -X POST http://localhost:8000/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Widget","description":"A useful widget","stock_quantity":5}'
```

- List products
```
curl http://localhost:8000/products
```

- Increase stock by 3
```
curl -X POST http://localhost:8000/products/1/increase_stock \
  -H "Content-Type: application/json" \
  -d '{"amount":3}'
```

- Decrease stock by 2 (returns 400 if insufficient)
```
curl -X POST http://localhost:8000/products/1/decrease_stock \
  -H "Content-Type: application/json" \
  -d '{"amount":2}'
```