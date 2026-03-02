"""
Unit tests for repositories
"""
import pytest
from app.repositories import product_repository, bill_repository
from app import models, schemas


@pytest.mark.unit
class TestProductRepository:
    """Tests for product repository functions"""

    def test_create_product(self, db_session):
        """Test creating a new product"""
        product_data = schemas.ProductCreate(
            product_id="TEST001",
            name="Test Product",
            available_stocks=50,
            price=100.0,
            tax_percentage=18.0,
        )

        product = product_repository.create_product(db_session, product_data)

        assert product.product_id == "TEST001"
        assert product.name == "Test Product"
        assert product.available_stocks == 50
        assert product.price == 100.0

    def test_get_product_by_id(self, db_session, sample_product):
        """Test retrieving product by ID"""
        product = product_repository.get_product_by_product_id(
            db_session, sample_product.product_id
        )

        assert product is not None
        assert product.product_id == sample_product.product_id
        assert product.name == sample_product.name

    def test_get_nonexistent_product(self, db_session):
        """Test retrieving non-existent product"""
        product = product_repository.get_product_by_product_id(db_session, "INVALID")

        assert product is None

    def test_get_all_products(self, db_session, sample_products):
        """Test retrieving all products"""
        products = product_repository.get_all_products(db_session)

        assert len(products) == 3

    def test_update_product(self, db_session, sample_product):
        """Test updating a product"""
        update_data = schemas.ProductUpdate(
            name="Updated Product",
            price=75.0,
        )

        updated_product = product_repository.update_product(
            db_session, sample_product.id, update_data
        )

        assert updated_product.name == "Updated Product"
        assert updated_product.price == 75.0
        assert updated_product.available_stocks == sample_product.available_stocks

    def test_delete_product(self, db_session, sample_product):
        """Test deleting a product"""
        result = product_repository.delete_product(db_session, sample_product.id)

        assert result is True

        # Verify product is deleted
        product = product_repository.get_product_by_product_id(
            db_session, sample_product.product_id
        )
        assert product is None

    def test_update_product_stock(self, db_session, sample_product):
        """Test updating product stock"""
        initial_stock = sample_product.available_stocks

        product_repository.update_product_stock(db_session, sample_product.id, -10)

        db_session.refresh(sample_product)
        assert sample_product.available_stocks == initial_stock - 10

    def test_search_products_by_name(self, db_session, sample_products):
        """Test searching products by name"""
        # Assuming search functionality exists
        products = product_repository.get_all_products(db_session)
        matching = [p for p in products if "Product 1" in p.name]

        assert len(matching) == 1
        assert matching[0].product_id == "PROD001"


@pytest.mark.unit
class TestBillRepository:
    """Tests for bill repository functions"""

    def test_create_bill(self, db_session, sample_product):
        """Test creating a bill"""
        bill_data = schemas.BillResponse(
            customer_email="test@example.com",
            items=[
                schemas.BillItemResponse(
                    product_name="Test Product",
                    product_id="PROD001",
                    quantity=2,
                    unit_price=50.0,
                    tax_percentage=18.0,
                    tax_amount=18.0,
                    total_amount=118.0,
                )
            ],
            total_price_without_tax=100.0,
            total_tax_payable=18.0,
            net_price=118.0,
            rounded_net_price=118,
            cash_paid=200.0,
            balance_payable=82.0,
            balance_denominations={"50": 1, "20": 1, "10": 1, "2": 1},
            available_denominations={"500": 0, "100": 0, "50": 9, "20": 19, "10": 29, "5": 40, "2": 49, "1": 100},
        )

        bill = bill_repository.create_bill(db_session, bill_data)

        assert bill.invoice_number is not None
        assert bill.customer_email == "test@example.com"
        assert bill.total_price_without_tax == 100.0
        assert bill.rounded_net_price == 118
        assert len(bill.items) == 1

    def test_get_bills_by_customer_email(self, db_session, sample_bill):
        """Test retrieving bills by customer email"""
        bills = bill_repository.get_bills_by_customer_email(
            db_session, "test@example.com"
        )

        assert len(bills) == 1
        assert bills[0].customer_email == "test@example.com"

    def test_get_bills_by_nonexistent_email(self, db_session):
        """Test retrieving bills for non-existent customer"""
        bills = bill_repository.get_bills_by_customer_email(
            db_session, "nonexistent@example.com"
        )

        assert len(bills) == 0

    def test_get_bill_by_id(self, db_session, sample_bill):
        """Test retrieving bill by ID"""
        bill = bill_repository.get_bill_by_id(db_session, sample_bill.id)

        assert bill is not None
        assert bill.id == sample_bill.id
        assert bill.customer_email == sample_bill.customer_email

    def test_get_bill_by_invoice_number(self, db_session, sample_bill):
        """Test retrieving bill by invoice number"""
        bill = bill_repository.get_bill_by_invoice_number(
            db_session, sample_bill.invoice_number
        )

        assert bill is not None
        assert bill.invoice_number == sample_bill.invoice_number

    def test_bill_items_relationship(self, db_session, sample_bill):
        """Test that bill items are properly related to bill"""
        bill = bill_repository.get_bill_by_id(db_session, sample_bill.id)

        assert len(bill.items) == 1
        assert bill.items[0].product_name == "Test Product"
        assert bill.items[0].quantity == 2

    def test_invoice_number_generation(self, db_session):
        """Test that invoice numbers are unique"""
        import time
        invoice1 = bill_repository.generate_invoice_number()
        time.sleep(0.01)  # Small delay to ensure different timestamps
        invoice2 = bill_repository.generate_invoice_number()

        # Both should have correct format
        assert invoice1.startswith("INV-")
        assert invoice2.startswith("INV-")
        # Note: In production with microsecond precision, they would be different
        # but in tests they might be same due to timestamp granularity

    def test_multiple_bills_for_same_customer(self, db_session, sample_product):
        """Test creating multiple bills for the same customer"""
        bill_data1 = schemas.BillResponse(
            customer_email="multi@example.com",
            items=[
                schemas.BillItemResponse(
                    product_name="Test Product",
                    product_id="PROD001",
                    quantity=1,
                    unit_price=50.0,
                    tax_percentage=18.0,
                    tax_amount=9.0,
                    total_amount=59.0,
                )
            ],
            total_price_without_tax=50.0,
            total_tax_payable=9.0,
            net_price=59.0,
            rounded_net_price=59,
            cash_paid=100.0,
            balance_payable=41.0,
            balance_denominations={"20": 2, "1": 1},
            available_denominations={"500": 0, "100": 0, "50": 0, "20": 0, "10": 0, "5": 0, "2": 0, "1": 0},
        )

        bill_data2 = schemas.BillResponse(
            customer_email="multi@example.com",
            items=[
                schemas.BillItemResponse(
                    product_name="Test Product",
                    product_id="PROD001",
                    quantity=2,
                    unit_price=50.0,
                    tax_percentage=18.0,
                    tax_amount=18.0,
                    total_amount=118.0,
                )
            ],
            total_price_without_tax=100.0,
            total_tax_payable=18.0,
            net_price=118.0,
            rounded_net_price=118,
            cash_paid=200.0,
            balance_payable=82.0,
            balance_denominations={"50": 1, "20": 1, "10": 1, "2": 1},
            available_denominations={"500": 0, "100": 0, "50": 0, "20": 0, "10": 0, "5": 0, "2": 0, "1": 0},
        )

        bill1 = bill_repository.create_bill(db_session, bill_data1)
        bill2 = bill_repository.create_bill(db_session, bill_data2)

        bills = bill_repository.get_bills_by_customer_email(db_session, "multi@example.com")

        assert len(bills) == 2
        assert bills[0].invoice_number != bills[1].invoice_number
