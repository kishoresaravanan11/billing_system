from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict
from datetime import datetime
from uuid import UUID
from app.constants import (
    MIN_QUANTITY,
    MIN_STOCK,
    MIN_PRICE,
    MIN_TAX_PERCENTAGE,
    MAX_TAX_PERCENTAGE,
)


class ProductBase(BaseModel):
    product_id: str
    name: str
    available_stocks: int = Field(ge=MIN_STOCK)
    price: float = Field(gt=MIN_PRICE)
    tax_percentage: float = Field(ge=MIN_TAX_PERCENTAGE, le=MAX_TAX_PERCENTAGE)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    available_stocks: Optional[int] = Field(None, ge=MIN_STOCK)
    price: Optional[float] = Field(None, gt=MIN_PRICE)
    tax_percentage: Optional[float] = Field(
        None, ge=MIN_TAX_PERCENTAGE, le=MAX_TAX_PERCENTAGE
    )


class Product(ProductBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class ProductSearchParams(BaseModel):
    name: Optional[str] = Field(
        None, description="Filter by product name (partial match, case-insensitive)"
    )
    product_id: Optional[str] = Field(
        None, description="Filter by product ID (partial match, case-insensitive)"
    )
    sort_by: str = Field(
        "created_at",
        description="Field to sort by. Options: created_at, name, product_id, price, available_stocks",
    )
    sort_order: str = Field("desc", description="Sort order. Options: asc, desc")


class PaginatedProductResponse(BaseModel):
    count: int
    next_page: Optional[str] = None
    previous_page: Optional[str] = None
    results: List[Product]


class ProductOperationResponse(BaseModel):
    success: bool
    message: str


class HealthCheckResponse(BaseModel):
    status: str
    database: str


class BillHistoryItem(BaseModel):
    id: UUID
    invoice_number: str
    total_price_without_tax: float
    total_tax_payable: float
    net_price: float
    rounded_net_price: int
    cash_paid: float
    balance_payable: float
    created_at: datetime

    class Config:
        from_attributes = True


class BillItemDetail(BaseModel):
    product_name: str
    product_id: str
    quantity: int
    unit_price: float
    tax_percentage: float
    tax_amount: float
    total_amount: float

    class Config:
        from_attributes = True


class BillDetail(BaseModel):
    id: UUID
    invoice_number: str
    customer_email: str
    total_price_without_tax: float
    total_tax_payable: float
    net_price: float
    rounded_net_price: int
    cash_paid: float
    balance_payable: float
    created_at: datetime
    items: List[BillItemDetail]

    class Config:
        from_attributes = True


class BillingItemInput(BaseModel):
    product_id: str
    quantity: int = Field(ge=MIN_QUANTITY)


class DenominationInput(BaseModel):
    d500: int = Field(default=0, ge=MIN_STOCK)
    d100: int = Field(default=0, ge=MIN_STOCK)
    d50: int = Field(default=0, ge=MIN_STOCK)
    d20: int = Field(default=0, ge=MIN_STOCK)
    d10: int = Field(default=0, ge=MIN_STOCK)
    d5: int = Field(default=0, ge=MIN_STOCK)
    d2: int = Field(default=0, ge=MIN_STOCK)
    d1: int = Field(default=0, ge=MIN_STOCK)


class BillingInput(BaseModel):
    customer_email: EmailStr
    items: List[BillingItemInput]
    cash_paid: float = Field(gt=0, description="Total cash amount paid by customer")
    shop_denominations: DenominationInput = Field(
        description="Available denominations in shop for giving change"
    )


class BillItemResponse(BaseModel):
    product_name: str
    product_id: str
    quantity: int
    unit_price: float
    tax_percentage: float
    tax_amount: float
    total_amount: float


class BillResponse(BaseModel):
    invoice_number: Optional[str] = None
    customer_email: EmailStr
    items: List[BillItemResponse]
    total_price_without_tax: float
    total_tax_payable: float
    net_price: float
    rounded_net_price: int  # Rounded to nearest rupee (0.50+ rounds up)
    cash_paid: float
    balance_payable: float
    balance_denominations: Optional[Dict[str, int]]
    available_denominations: Dict[str, int]
