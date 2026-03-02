"""
Test fixtures and configuration
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from app.database import Base, get_db
from app.app_definition import app
from app import models, schemas
import uuid
from datetime import datetime


# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test"""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with overridden database dependency"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_product(db_session):
    """Create a sample product for testing"""
    product = models.Product(
        product_id="PROD001",
        name="Test Product",
        available_stocks=100,
        price=50.0,
        tax_percentage=18.0,
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    return product


@pytest.fixture
def sample_products(db_session):
    """Create multiple sample products for testing"""
    products = [
        models.Product(
            product_id="PROD001",
            name="Product 1",
            available_stocks=100,
            price=50.0,
            tax_percentage=18.0,
        ),
        models.Product(
            product_id="PROD002",
            name="Product 2",
            available_stocks=50,
            price=100.0,
            tax_percentage=12.0,
        ),
        models.Product(
            product_id="PROD003",
            name="Product 3",
            available_stocks=200,
            price=25.0,
            tax_percentage=5.0,
        ),
    ]
    for product in products:
        db_session.add(product)
    db_session.commit()
    for product in products:
        db_session.refresh(product)
    return products


@pytest.fixture
def sample_bill(db_session, sample_product):
    """Create a sample bill for testing"""
    bill = models.Bill(
        invoice_number="INV-20240101120000",
        customer_email="test@example.com",
        total_price_without_tax=100.0,
        total_tax_payable=18.0,
        net_price=118.0,
        rounded_net_price=118,
        cash_paid=200.0,
        balance_payable=82.0,
    )
    db_session.add(bill)
    db_session.commit()
    db_session.refresh(bill)

    # Add bill item
    bill_item = models.BillItem(
        bill_id=bill.id,
        product_name=sample_product.name,
        product_id=sample_product.product_id,
        quantity=2,
        unit_price=50.0,
        tax_percentage=18.0,
        tax_amount=18.0,
        total_amount=118.0,
    )
    db_session.add(bill_item)
    db_session.commit()
    db_session.refresh(bill)

    return bill


@pytest.fixture
def sample_billing_input():
    """Sample billing input data"""
    return schemas.BillingInput(
        customer_email="test@example.com",
        items=[
            schemas.BillingItemInput(product_id="PROD001", quantity=2)
        ],
        cash_paid=200.0,
        shop_denominations=schemas.DenominationInput(
            d500=2,
            d100=5,
            d50=10,
            d20=20,
            d10=30,
            d5=40,
            d2=50,
            d1=100,
        ),
    )


@pytest.fixture
def sample_denominations():
    """Sample shop denominations"""
    return schemas.DenominationInput(
        d500=2,
        d100=5,
        d50=10,
        d20=20,
        d10=30,
        d5=40,
        d2=50,
        d1=100,
    )
