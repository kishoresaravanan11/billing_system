from sqlalchemy.orm import Session
from app import schemas, models
from app.repositories import (
    product_repository,
    bill_repository,
)
from app.services import email_service
from app.constants import DENOMINATIONS, DB_CENTS_MULTIPLIER
from typing import Dict, List
import math
import asyncio

# Error messages
ERROR_PRODUCT_NOT_FOUND = "Product with ID '{product_id}' not found"
ERROR_INSUFFICIENT_STOCK = "Insufficient stock for product '{product_name}'. Available: {available}, Requested: {requested}"
ERROR_INSUFFICIENT_CASH = (
    "Insufficient cash. Grand total: ₹{grand_total}, Cash paid: ₹{cash_paid}"
)
ERROR_NO_CASH_PAID = "Cash paid amount must be greater than zero"


def calculate_balance_denominations(
    balance: float, shop_denominations: schemas.DenominationInput
) -> Dict[str, int]:
    """
    Calculate which denominations to give as change based on available shop denominations.
    Uses greedy algorithm but respects available quantities.
    """
    result = {}
    remaining = round(
        balance * DB_CENTS_MULTIPLIER
    )  # Convert to cents to avoid floating point issues

    # Map denomination values to their available counts
    available = {
        500: shop_denominations.d500,
        100: shop_denominations.d100,
        50: shop_denominations.d50,
        20: shop_denominations.d20,
        10: shop_denominations.d10,
        5: shop_denominations.d5,
        2: shop_denominations.d2,
        1: shop_denominations.d1,
    }

    for denom in DENOMINATIONS:
        denom_cents = denom * DB_CENTS_MULTIPLIER
        max_needed = remaining // denom_cents
        available_count = available.get(denom, 0)
        count = min(max_needed, available_count)

        if count > 0:
            result[str(denom)] = int(count)
            remaining -= count * denom_cents

    return result


def calculate_cash_from_denominations(
    denominations: schemas.DenominationInput,
) -> float:
    """
    Calculate total cash from denominations
    """
    total = (
        denominations.d500 * 500
        + denominations.d100 * 100
        + denominations.d50 * 50
        + denominations.d20 * 20
        + denominations.d10 * 10
        + denominations.d5 * 5
        + denominations.d2 * 2
        + denominations.d1 * 1
    )
    return float(total)


def validate_and_fetch_products(
    db: Session, items: List[schemas.BillingItemInput]
) -> List[models.Product]:
    """
    Validate billing items and fetch products
    Raises ValueError if product not found or insufficient stock
    """
    products = []

    for item in items:
        product = product_repository.get_product_by_product_id(db, item.product_id)

        if not product:
            raise ValueError(ERROR_PRODUCT_NOT_FOUND.format(product_id=item.product_id))

        if product.available_stocks < item.quantity:
            raise ValueError(
                ERROR_INSUFFICIENT_STOCK.format(
                    product_name=product.name,
                    available=product.available_stocks,
                    requested=item.quantity,
                )
            )

        products.append(product)

    return products


def calculate_bill(
    items_data: List[schemas.BillingItemInput], products: List[models.Product]
) -> Dict:
    """
    Calculate bill details including tax and totals
    Returns: dict with items, total_amount, tax_amount, grand_total
    """
    total_amount = 0.0
    tax_amount = 0.0
    calculated_items = []

    for item_input, product in zip(items_data, products):
        quantity = item_input.quantity
        unit_price = product.price
        tax_percent = product.tax_percentage

        item_subtotal = unit_price * quantity
        item_tax = (item_subtotal * tax_percent) / 100
        item_total = item_subtotal + item_tax

        total_amount += item_subtotal
        tax_amount += item_tax

        calculated_items.append(
            {
                "product": product,
                "product_name": product.name,
                "product_id": product.product_id,
                "quantity": quantity,
                "unit_price": unit_price,
                "tax_percentage": tax_percent,
                "tax_amount": round(item_tax, 2),
                "total_amount": round(item_total, 2),
            }
        )

    grand_total = round(total_amount + tax_amount, 2)

    return {
        "items": calculated_items,
        "total_amount": round(total_amount, 2),
        "tax_amount": round(tax_amount, 2),
        "grand_total": grand_total,
    }


def validate_cash_payment(cash_paid: float, grand_total: float):
    """
    Validate that cash paid is sufficient
    Raises ValueError if insufficient
    """
    if cash_paid < grand_total:
        raise ValueError(
            ERROR_INSUFFICIENT_CASH.format(grand_total=grand_total, cash_paid=cash_paid)
        )


def process_billing(
    db: Session, billing_data: schemas.BillingInput
) -> schemas.BillResponse:
    """
    Process billing transaction and return bill details

    Note: Customer is charged the rounded net price (nearest rupee), not the exact net price.
    Rounding rules: 0.50 and above rounds up, below 0.50 rounds down.
    Balance is calculated based on rounded net price.

    Calculates balance denominations based on shop_denominations provided in the request.
    Updates product stock and saves the bill to the database.
    """
    # 1. Validate and fetch products
    products = validate_and_fetch_products(db, billing_data.items)

    # 2. Calculate bill
    bill_calculation = calculate_bill(billing_data.items, products)

    # 3. Get cash paid directly from input
    cash_paid = billing_data.cash_paid

    if cash_paid <= 0:
        raise ValueError(ERROR_NO_CASH_PAID)

    # 4. Calculate rounded net price (actual amount to charge)
    rounded_net_price = round(bill_calculation["grand_total"])

    # 5. Validate cash payment (against rounded price)
    validate_cash_payment(cash_paid, rounded_net_price)

    # 6. Calculate balance based on rounded price
    balance = round(cash_paid - rounded_net_price, 2)
    denominations = (
        calculate_balance_denominations(balance, billing_data.shop_denominations)
        if balance > 0
        else {}
    )

    # 7. Update product stocks
    for item in bill_calculation["items"]:
        product_repository.update_product_stock(
            db, item["product"].id, -item["quantity"]
        )

    # 8. Calculate available denominations after giving change
    # Start with shop denominations and subtract what was given as change
    available_denominations = {
        "500": billing_data.shop_denominations.d500 - denominations.get("500", 0),
        "100": billing_data.shop_denominations.d100 - denominations.get("100", 0),
        "50": billing_data.shop_denominations.d50 - denominations.get("50", 0),
        "20": billing_data.shop_denominations.d20 - denominations.get("20", 0),
        "10": billing_data.shop_denominations.d10 - denominations.get("10", 0),
        "5": billing_data.shop_denominations.d5 - denominations.get("5", 0),
        "2": billing_data.shop_denominations.d2 - denominations.get("2", 0),
        "1": billing_data.shop_denominations.d1 - denominations.get("1", 0),
    }

    # 9. Create bill response
    bill_response = schemas.BillResponse(
        customer_email=billing_data.customer_email,
        items=[
            schemas.BillItemResponse(
                product_name=item["product_name"],
                product_id=item["product_id"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                tax_percentage=item["tax_percentage"],
                tax_amount=item["tax_amount"],
                total_amount=item["total_amount"],
            )
            for item in bill_calculation["items"]
        ],
        total_price_without_tax=bill_calculation["total_amount"],
        total_tax_payable=bill_calculation["tax_amount"],
        net_price=bill_calculation["grand_total"],
        rounded_net_price=rounded_net_price,
        cash_paid=cash_paid,
        balance_payable=balance,
        balance_denominations=denominations,
        available_denominations=available_denominations,
    )

    # 10. Save bill to database
    saved_bill = bill_repository.create_bill(db, bill_response)

    # 11. Add invoice number to response
    bill_response.invoice_number = saved_bill.invoice_number

    # 12. Send invoice email asynchronously (don't wait for it)
    asyncio.create_task(
        email_service.send_invoice_email(bill_response, saved_bill.invoice_number)
    )

    # 13. Return bill response
    return bill_response
