from sqlalchemy.orm import Session
from app import models, schemas
from typing import List, Optional
from uuid import UUID
from datetime import datetime


def generate_invoice_number() -> str:
    """Generate unique invoice number based on timestamp with microseconds"""
    now = datetime.utcnow()
    return f"INV-{now.strftime('%Y%m%d%H%M%S')}{now.microsecond:06d}"


def create_bill(db: Session, bill_data: schemas.BillResponse) -> models.Bill:
    """
    Save bill to database
    """
    # Create bill record
    db_bill = models.Bill(
        invoice_number=generate_invoice_number(),
        customer_email=bill_data.customer_email,
        total_price_without_tax=bill_data.total_price_without_tax,
        total_tax_payable=bill_data.total_tax_payable,
        net_price=bill_data.net_price,
        rounded_net_price=bill_data.rounded_net_price,
        cash_paid=bill_data.cash_paid,
        balance_payable=bill_data.balance_payable,
    )
    db.add(db_bill)
    db.flush()  # Get the bill ID

    # Create bill items
    for item in bill_data.items:
        db_item = models.BillItem(
            bill_id=db_bill.id,
            product_name=item.product_name,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.unit_price,
            tax_percentage=item.tax_percentage,
            tax_amount=item.tax_amount,
            total_amount=item.total_amount,
        )
        db.add(db_item)

    db.commit()
    db.refresh(db_bill)
    return db_bill


def get_bills_by_customer_email(db: Session, customer_email: str) -> List[models.Bill]:
    """Get all bills for a customer"""
    return (
        db.query(models.Bill)
        .filter(models.Bill.customer_email == customer_email)
        .order_by(models.Bill.created_at.desc())
        .all()
    )


def get_bill_by_id(db: Session, bill_id: UUID) -> Optional[models.Bill]:
    """Get bill by ID with items"""
    return db.query(models.Bill).filter(models.Bill.id == bill_id).first()


def get_bill_by_invoice_number(
    db: Session, invoice_number: str
) -> Optional[models.Bill]:
    """Get bill by invoice number"""
    return (
        db.query(models.Bill)
        .filter(models.Bill.invoice_number == invoice_number)
        .first()
    )
