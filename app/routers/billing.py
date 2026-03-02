from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app import schemas
from app.database import get_db
from app.services import billing_service
from app.repositories import product_repository, bill_repository

# API endpoints blueprint
billing_blueprint = APIRouter(prefix="/api/billing", tags=["billing"])

# HTML views blueprint
billing_views_blueprint = APIRouter(tags=["billing-views"])

templates = Jinja2Templates(directory="app/templates")


@billing_views_blueprint.get("/", response_class=HTMLResponse)
async def billing_page(request: Request, db: Session = Depends(get_db)):
    """Render the billing page at root"""
    products = product_repository.get_all_products(db)
    return templates.TemplateResponse(
        "billing.html", {"request": request, "products": products}
    )


@billing_blueprint.post(
    "/process", response_model=schemas.BillResponse, status_code=status.HTTP_200_OK
)
async def process_billing(
    billing_data: schemas.BillingInput,
    db: Session = Depends(get_db),
):
    """Process billing, save to database, and return bill details"""
    try:
        bill = billing_service.process_billing(db, billing_data)
        return bill
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@billing_blueprint.get(
    "/history/{customer_email}",
    response_model=List[schemas.BillHistoryItem],
    status_code=status.HTTP_200_OK,
)
async def get_customer_purchase_history(
    customer_email: str,
    db: Session = Depends(get_db),
):
    """
    Get all previous purchases by customer email

    Returns a list of all bills for the specified customer
    """
    bills = bill_repository.get_bills_by_customer_email(db, customer_email)
    return [schemas.BillHistoryItem.model_validate(bill) for bill in bills]


@billing_blueprint.get(
    "/history/detail/{bill_id}",
    response_model=schemas.BillDetail,
    status_code=status.HTTP_200_OK,
)
async def get_bill_detail(
    bill_id: UUID,
    db: Session = Depends(get_db),
):
    """
    Get detailed information about a specific bill including all items purchased

    Returns bill details with list of items
    """
    bill = bill_repository.get_bill_by_id(db, bill_id)
    if not bill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Bill not found"
        )
    return schemas.BillDetail.model_validate(bill)
