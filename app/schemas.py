from pydantic import BaseModel, Field, NonNegativeInt, conint
from typing import Optional


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    stock_quantity: NonNegativeInt = 0
    low_stock_threshold: NonNegativeInt = 0


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    stock_quantity: Optional[NonNegativeInt] = None
    low_stock_threshold: Optional[NonNegativeInt] = None


class ProductOut(ProductBase):
    id: int

    class Config:
        from_attributes = True  # Pydantic v2 replacement for orm_mode


class StockChange(BaseModel):
    amount: conint(strict=True, gt=0)
