# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

Project overview
- Purpose: Backend API to track warehouse products and stock.
- Stack: FastAPI, SQLite, SQLAlchemy, Pydantic.
- Key behaviors: Product CRUD; stock adjustments via dedicated endpoints; prevent negative stock with HTTP 400 on invalid operations; low_stock_threshold field with low-stock listing endpoint.

Workflow and commands
- Environment
  - Use the local virtual environment.
    - PowerShell (Windows):
      ```powershell path=null start=null
      .\.venv\Scripts\Activate.ps1
      ```
    - Bash (WSL/macOS/Linux):
      ```bash path=null start=null
      source .venv/bin/activate
      ```
  - Install runtime dependencies:
    ```bash path=null start=null
    pip install -r requirements.txt
    ```

- Run the API locally (auto-reload on code changes):
  ```bash path=null start=null
  uvicorn app.main:app --reload --port 8000
  ```

Testing and linting
- Python tests (pytest):
  - Install dev deps (already in requirements.txt):
    ```powershell path=null start=null
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    ```
  - Run all tests:
    ```bash path=null start=null
    pytest -q
    ```
  - Run a single test:
    ```bash path=null start=null
    pytest -q tests/test_stock.py::test_decrease_stock_insufficient
    ```
- Linting: none configured yet. If you add ruff/flake8/black, document commands here.

JavaScript tooling
- Install Node deps (for JS client and Jest tests):
  ```bash path=null start=null
  npm install
  ```
- Run the JS client script against a running API:
  ```bash path=null start=null
  npm run client
  ```
- Run JS tests (ensure the FastAPI server is running):
  ```bash path=null start=null
  npm test --silent
  ```
- Run a single JS test by name:
  ```bash path=null start=null
  npx jest tests-js/inventory.test.js -t "decrease more than available"
  ```

Architecture overview (based on repo docs)
- Web/API layer (FastAPI)
  - Application entrypoint referenced as app.main:app.
- Endpoints expose:
    - Product CRUD
    - POST /products/{id}/increase_stock
    - POST /products/{id}/decrease_stock (returns 400 when insufficient stock)
    - GET /products/low_stock (where stock_quantity < low_stock_threshold)
- Data and domain
  - Persistence: SQLite via SQLAlchemy.
  - Entities: Product(name, description, stock_quantity, low_stock_threshold).
  - Business rules:
    - stock_quantity never below zero (validated at schema, service, and DB levels)
    - low-stock list defined as stock_quantity < low_stock_threshold
- Models and schemas
  - Pydantic models for request/response payloads surrounding product fields and stock adjustment amount.

Source of truth from README
- Activate venv, install deps, and run with uvicorn as shown above.
- Example requests (create/list/adjust stock) are documented in README.md; consult it when exercising endpoints.
