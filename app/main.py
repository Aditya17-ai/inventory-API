from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from . import schemas, crud

app = FastAPI(title="Inventory Management System API")


@app.on_event("startup")
def on_startup() -> None:
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)


# Product CRUD
@app.post("/products", response_model=schemas.ProductOut, status_code=201)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    return crud.create_product(db, product)


@app.get("/products", response_model=list[schemas.ProductOut])
def list_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.list_products(db, skip=skip, limit=limit)


@app.get("/products/low_stock", response_model=list[schemas.ProductOut])
def list_low_stock(db: Session = Depends(get_db)):
    return crud.list_low_stock(db)


@app.get("/products/{product_id}", response_model=schemas.ProductOut)
def read_product(product_id: int, db: Session = Depends(get_db)):
    return crud.get_product(db, product_id)


@app.put("/products/{product_id}", response_model=schemas.ProductOut)
def update_product(product_id: int, update: schemas.ProductUpdate, db: Session = Depends(get_db)):
    return crud.update_product(db, product_id, update)


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    crud.delete_product(db, product_id)
    return


# Stock management
@app.post("/products/{product_id}/increase_stock", response_model=schemas.ProductOut)
def increase_stock(product_id: int, change: schemas.StockChange, db: Session = Depends(get_db)):
    return crud.increase_stock(db, product_id, change.amount)


@app.post("/products/{product_id}/decrease_stock", response_model=schemas.ProductOut)
def decrease_stock(product_id: int, change: schemas.StockChange, db: Session = Depends(get_db)):
    return crud.decrease_stock(db, product_id, change.amount)
