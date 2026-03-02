"""
Unit tests for billing service
"""
import pytest
from unittest.mock import patch, AsyncMock
from app.services import billing_service
from app import schemas, models


@pytest.mark.unit
class TestCalculateBalanceDenominations:
    """Tests for calculate_balance_denominations function"""

    def test_exact_change_with_large_notes(self, sample_denominations):
        """Test when exact change can be given with large denominations"""
        balance = 500.0
        result = billing_service.calculate_balance_denominations(balance, sample_denominations)

        assert result == {"500": 1}
        assert sum(int(denom) * count for denom, count in result.items()) == 500

    def test_change_with_multiple_denominations(self, sample_denominations):
        """Test change requiring multiple denominations"""
        balance = 782.0
        result = billing_service.calculate_balance_denominations(balance, sample_denominations)

        # Should use greedy algorithm: 1x500, 2x100, 1x50, 1x20, 1x10, 1x2
        total = sum(int(denom) * count for denom, count in result.items())
        assert total == 782

    def test_no_change_needed(self, sample_denominations):
        """Test when no change is needed"""
        balance = 0.0
        result = billing_service.calculate_balance_denominations(balance, sample_denominations)

        assert result == {}

    def test_insufficient_denominations(self):
        """Test when shop doesn't have enough denominations"""
        balance = 100.0
        limited_denominations = schemas.DenominationInput(
            d500=0, d100=0, d50=1, d20=0, d10=0, d5=0, d2=0, d1=0
        )
        result = billing_service.calculate_balance_denominations(balance, limited_denominations)

        # Should give 1x50 but can't make exact 100
        assert result == {"50": 1}
        total = sum(int(denom) * count for denom, count in result.items())
        assert total == 50  # Can't make exact change

    def test_small_change(self, sample_denominations):
        """Test small change calculation"""
        balance = 7.0
        result = billing_service.calculate_balance_denominations(balance, sample_denominations)

        total = sum(int(denom) * count for denom, count in result.items())
        assert total == 7
        # Could be 1x5 + 1x2 or other combinations


@pytest.mark.unit
class TestCalculateCashFromDenominations:
    """Tests for calculate_cash_from_denominations function"""

    def test_calculate_total_cash(self):
        """Test calculating total cash from denominations"""
        denominations = schemas.DenominationInput(
            d500=2,  # 1000
            d100=5,  # 500
            d50=10,  # 500
            d20=20,  # 400
            d10=30,  # 300
            d5=40,   # 200
            d2=50,   # 100
            d1=100,  # 100
        )
        total = billing_service.calculate_cash_from_denominations(denominations)

        assert total == 3100.0

    def test_zero_denominations(self):
        """Test with all zero denominations"""
        denominations = schemas.DenominationInput(
            d500=0, d100=0, d50=0, d20=0, d10=0, d5=0, d2=0, d1=0
        )
        total = billing_service.calculate_cash_from_denominations(denominations)

        assert total == 0.0

    def test_only_coins(self):
        """Test with only small denominations"""
        denominations = schemas.DenominationInput(
            d500=0, d100=0, d50=0, d20=0, d10=5, d5=10, d2=20, d1=50
        )
        total = billing_service.calculate_cash_from_denominations(denominations)

        assert total == 190.0  # 50 + 50 + 40 + 50


@pytest.mark.unit
class TestValidateAndFetchProducts:
    """Tests for validate_and_fetch_products function"""

    def test_valid_products(self, db_session, sample_products):
        """Test fetching valid products"""
        items = [
            schemas.BillingItemInput(product_id="PROD001", quantity=2),
            schemas.BillingItemInput(product_id="PROD002", quantity=1),
        ]

        products = billing_service.validate_and_fetch_products(db_session, items)

        assert len(products) == 2
        assert products[0].product_id == "PROD001"
        assert products[1].product_id == "PROD002"

    def test_product_not_found(self, db_session, sample_products):
        """Test with non-existent product"""
        items = [
            schemas.BillingItemInput(product_id="INVALID", quantity=1),
        ]

        with pytest.raises(ValueError) as exc_info:
            billing_service.validate_and_fetch_products(db_session, items)

        assert "not found" in str(exc_info.value).lower()

    def test_insufficient_stock(self, db_session, sample_products):
        """Test with insufficient stock"""
        items = [
            schemas.BillingItemInput(product_id="PROD001", quantity=1000),
        ]

        with pytest.raises(ValueError) as exc_info:
            billing_service.validate_and_fetch_products(db_session, items)

        assert "insufficient stock" in str(exc_info.value).lower()


@pytest.mark.unit
class TestCalculateBill:
    """Tests for calculate_bill function"""

    def test_single_item_bill(self, sample_products):
        """Test calculating bill for single item"""
        items = [schemas.BillingItemInput(product_id="PROD001", quantity=2)]
        products = [sample_products[0]]

        result = billing_service.calculate_bill(items, products)

        assert result["total_amount"] == 100.0  # 2 * 50
        assert result["tax_amount"] == 18.0     # 18% of 100
        assert result["grand_total"] == 118.0
        assert len(result["items"]) == 1

    def test_multiple_items_bill(self, sample_products):
        """Test calculating bill for multiple items"""
        items = [
            schemas.BillingItemInput(product_id="PROD001", quantity=2),
            schemas.BillingItemInput(product_id="PROD002", quantity=1),
        ]
        products = sample_products[:2]

        result = billing_service.calculate_bill(items, products)

        # PROD001: 2 * 50 = 100, tax = 18
        # PROD002: 1 * 100 = 100, tax = 12
        assert result["total_amount"] == 200.0
        assert result["tax_amount"] == 30.0
        assert result["grand_total"] == 230.0
        assert len(result["items"]) == 2


@pytest.mark.unit
class TestValidateCashPayment:
    """Tests for validate_cash_payment function"""

    def test_sufficient_cash(self):
        """Test with sufficient cash"""
        # Should not raise any exception
        billing_service.validate_cash_payment(200.0, 100.0)

    def test_exact_cash(self):
        """Test with exact cash amount"""
        # Should not raise any exception
        billing_service.validate_cash_payment(100.0, 100.0)

    def test_insufficient_cash(self):
        """Test with insufficient cash"""
        with pytest.raises(ValueError) as exc_info:
            billing_service.validate_cash_payment(50.0, 100.0)

        assert "insufficient cash" in str(exc_info.value).lower()


@pytest.mark.unit
class TestProcessBilling:
    """Tests for process_billing function (integration-like unit test)"""

    @patch('asyncio.create_task')
    def test_successful_billing(self, mock_create_task, db_session, sample_products, sample_billing_input):
        """Test successful billing process"""
        mock_create_task.return_value = AsyncMock()
        result = billing_service.process_billing(db_session, sample_billing_input)

        assert result.customer_email == "test@example.com"
        assert result.invoice_number is not None
        assert result.cash_paid == 200.0
        assert result.balance_payable > 0
        assert len(result.items) == 1
        assert result.items[0].product_id == "PROD001"

    def test_billing_with_zero_cash(self, db_session, sample_products):
        """Test billing with zero cash paid"""
        # Pydantic will reject cash_paid=0 at validation level
        # So we test with insufficient cash instead
        billing_input = schemas.BillingInput(
            customer_email="test@example.com",
            items=[schemas.BillingItemInput(product_id="PROD001", quantity=1)],
            cash_paid=1.0,  # Not enough for the product
            shop_denominations=schemas.DenominationInput(),
        )

        with pytest.raises(ValueError) as exc_info:
            billing_service.process_billing(db_session, billing_input)

        assert "insufficient cash" in str(exc_info.value).lower()

    @patch('asyncio.create_task')
    def test_billing_updates_stock(self, mock_create_task, db_session, sample_products):
        """Test that billing updates product stock"""
        mock_create_task.return_value = AsyncMock()
        initial_stock = sample_products[0].available_stocks

        billing_input = schemas.BillingInput(
            customer_email="test@example.com",
            items=[schemas.BillingItemInput(product_id="PROD001", quantity=5)],
            cash_paid=500.0,
            shop_denominations=schemas.DenominationInput(
                d500=10, d100=10, d50=10, d20=10, d10=10, d5=10, d2=10, d1=10
            ),
        )

        result = billing_service.process_billing(db_session, billing_input)

        db_session.refresh(sample_products[0])
        assert sample_products[0].available_stocks == initial_stock - 5

    @patch('asyncio.create_task')
    def test_billing_with_rounding(self, mock_create_task, db_session, sample_products):
        """Test that billing rounds net price correctly"""
        mock_create_task.return_value = AsyncMock()
        # Create product with price that requires rounding
        product = models.Product(
            product_id="PROD_ROUND",
            name="Rounding Product",
            available_stocks=100,
            price=33.33,  # Will create decimal
            tax_percentage=10.0,
        )
        db_session.add(product)
        db_session.commit()

        billing_input = schemas.BillingInput(
            customer_email="test@example.com",
            items=[schemas.BillingItemInput(product_id="PROD_ROUND", quantity=1)],
            cash_paid=100.0,
            shop_denominations=schemas.DenominationInput(
                d500=10, d100=10, d50=10, d20=10, d10=10, d5=10, d2=10, d1=10
            ),
        )

        result = billing_service.process_billing(db_session, billing_input)

        # Net price should be rounded
        assert isinstance(result.rounded_net_price, int)
        assert result.rounded_net_price in [36, 37]  # 33.33 + 10% = 36.663
