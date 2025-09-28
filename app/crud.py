from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from . import models, schemas


def get_product(db: Session, product_id: int) -> models.Product:
    product = db.get(models.Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def list_products(db: Session, skip: int = 0, limit: int = 100) -> list[models.Product]:
    return db.query(models.Product).offset(skip).limit(limit).all()


def list_low_stock(db: Session) -> list[models.Product]:
    return (
        db.query(models.Product)
        .filter(models.Product.stock_quantity < models.Product.low_stock_threshold)
        .all()
    )


def create_product(db: Session, data: schemas.ProductCreate) -> models.Product:
    if data.stock_quantity is not None and data.stock_quantity < 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="stock_quantity cannot be negative")
    if data.low_stock_threshold is not None and data.low_stock_threshold < 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="low_stock_threshold cannot be negative")
    product = models.Product(
        name=data.name,
        description=data.description,
        stock_quantity=data.stock_quantity or 0,
        low_stock_threshold=data.low_stock_threshold or 0,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product_id: int, update: schemas.ProductUpdate) -> models.Product:
    product = get_product(db, product_id)

    if update.name is not None:
        product.name = update.name
    if update.description is not None:
        product.description = update.description
    if update.stock_quantity is not None:
        if update.stock_quantity < 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="stock_quantity cannot be negative")
        product.stock_quantity = update.stock_quantity
    if update.low_stock_threshold is not None:
        if update.low_stock_threshold < 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="low_stock_threshold cannot be negative")
        product.low_stock_threshold = update.low_stock_threshold

    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> None:
    product = get_product(db, product_id)
    db.delete(product)
    db.commit()


def increase_stock(db: Session, product_id: int, amount: int) -> models.Product:
    product = get_product(db, product_id)
    product.stock_quantity = product.stock_quantity + amount
    db.commit()
    db.refresh(product)
    return product


def decrease_stock(db: Session, product_id: int, amount: int) -> models.Product:
    product = get_product(db, product_id)
    if amount > product.stock_quantity:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient stock")
    product.stock_quantity = product.stock_quantity - amount
    db.commit()
    db.refresh(product)
    return product
