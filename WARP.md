# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

Project overview
- Purpose: Backend API to track warehouse products and stock.
- Stack: FastAPI, SQLite, SQLAlchemy, Pydantic.
- Key behaviors: Product CRUD; stock adjustments via dedicated endpoints; prevent negative stock with HTTP 400 on invalid operations.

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

Notes on build/lint/test
- No build system, linter configuration, or test framework is detected in the repository at this time.
  - If/when tests are added (for example with pytest) or a linter is introduced (e.g., ruff/flake8/black), update this file with the exact commands and any relevant config paths.

Architecture overview (based on repo docs)
- Web/API layer (FastAPI)
  - Application entrypoint referenced as app.main:app.
  - Endpoints expose:
    - Product CRUD
    - POST /products/{id}/increase_stock
    - POST /products/{id}/decrease_stock (returns 400 when insufficient stock)
- Data and domain
  - Persistence: SQLite via SQLAlchemy.
  - Likely entities: Product(name, description, stock_quantity).
  - Business rule: stock_quantity never below zero; adjustments validated atomically per request.
- Models and schemas
  - Pydantic models for request/response payloads surrounding product fields and stock adjustment amount.

Source of truth from README
- Activate venv, install deps, and run with uvicorn as shown above.
- Example requests (create/list/adjust stock) are documented in README.md; consult it when exercising endpoints.
