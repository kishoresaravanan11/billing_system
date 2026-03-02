"""
Integration tests for API endpoints
"""

import pytest
from fastapi import status


@pytest.mark.integration
class TestProductEndpoints:
    """Integration tests for product endpoints"""

    def test_create_product(self, client):
        """Test creating a product via API"""
        product_data = {
            "product_id": "API001",
            "name": "API Test Product",
            "available_stocks": 100,
            "price": 50.0,
            "tax_percentage": 18.0,
        }

        response = client.post("/api/products/", json=product_data)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["success"] == True
        assert "created successfully" in data["message"].lower()

    def test_create_duplicate_product(self, client, sample_product):
        """Test creating a product with duplicate ID"""
        product_data = {
            "product_id": sample_product.product_id,
            "name": "Duplicate Product",
            "available_stocks": 50,
            "price": 100.0,
            "tax_percentage": 10.0,
        }

        response = client.post("/api/products/", json=product_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_get_all_products(self, client, sample_products):
        """Test retrieving all products"""
        response = client.get("/api/products/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "results" in data
        assert len(data["results"]) >= 3

    def test_get_product_by_uuid(self, client, sample_product):
        """Test retrieving a specific product by UUID"""
        response = client.get(f"/api/products/{sample_product.id}")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["product_id"] == sample_product.product_id

    def test_get_nonexistent_product(self, client):
        """Test retrieving non-existent product"""
        fake_uuid = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/api/products/{fake_uuid}")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_product(self, client, sample_product):
        """Test updating a product"""
        update_data = {
            "name": "Updated Name",
            "price": 75.0,
        }

        response = client.put(f"/api/products/{sample_product.id}", json=update_data)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] == True

    def test_delete_product(self, client, sample_product):
        """Test deleting a product"""
        response = client.delete(f"/api/products/{sample_product.id}")

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verify deletion
        get_response = client.get(f"/api/products/{sample_product.id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.integration
class TestBillingEndpoints:
    """Integration tests for billing endpoints"""

    def test_process_billing_success(self, client, sample_products):
        """Test successful billing transaction"""
        billing_data = {
            "customer_email": "integration@example.com",
            "items": [{"product_id": "PROD001", "quantity": 2}],
            "cash_paid": 200.0,
            "shop_denominations": {
                "d500": 5,
                "d100": 10,
                "d50": 20,
                "d20": 30,
                "d10": 40,
                "d5": 50,
                "d2": 60,
                "d1": 100,
            },
        }

        response = client.post("/api/billing/process", json=billing_data)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["customer_email"] == "integration@example.com"
        assert data["invoice_number"] is not None
        assert data["cash_paid"] == 200.0
        assert "items" in data
        assert len(data["items"]) == 1

    def test_billing_with_invalid_product(self, client):
        """Test billing with non-existent product"""
        billing_data = {
            "customer_email": "test@example.com",
            "items": [{"product_id": "INVALID", "quantity": 1}],
            "cash_paid": 100.0,
            "shop_denominations": {
                "d500": 1,
                "d100": 1,
                "d50": 1,
                "d20": 1,
                "d10": 1,
                "d5": 1,
                "d2": 1,
                "d1": 1,
            },
        }

        response = client.post("/api/billing/process", json=billing_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "not found" in response.json()["detail"].lower()

    def test_billing_with_insufficient_stock(self, client, sample_products):
        """Test billing with insufficient stock"""
        billing_data = {
            "customer_email": "test@example.com",
            "items": [{"product_id": "PROD001", "quantity": 1000}],
            "cash_paid": 50000.0,
            "shop_denominations": {
                "d500": 100,
                "d100": 100,
                "d50": 100,
                "d20": 100,
                "d10": 100,
                "d5": 100,
                "d2": 100,
                "d1": 100,
            },
        }

        response = client.post("/api/billing/process", json=billing_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "insufficient stock" in response.json()["detail"].lower()

    def test_billing_with_insufficient_cash(self, client, sample_products):
        """Test billing with insufficient cash"""
        billing_data = {
            "customer_email": "test@example.com",
            "items": [{"product_id": "PROD001", "quantity": 2}],
            "cash_paid": 50.0,  # Not enough
            "shop_denominations": {
                "d500": 1,
                "d100": 1,
                "d50": 1,
                "d20": 1,
                "d10": 1,
                "d5": 1,
                "d2": 1,
                "d1": 1,
            },
        }

        response = client.post("/api/billing/process", json=billing_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "insufficient cash" in response.json()["detail"].lower()

    def test_multiple_items_billing(self, client, sample_products):
        """Test billing with multiple items"""
        billing_data = {
            "customer_email": "multi@example.com",
            "items": [
                {"product_id": "PROD001", "quantity": 2},
                {"product_id": "PROD002", "quantity": 1},
                {"product_id": "PROD003", "quantity": 3},
            ],
            "cash_paid": 500.0,
            "shop_denominations": {
                "d500": 10,
                "d100": 10,
                "d50": 10,
                "d20": 10,
                "d10": 10,
                "d5": 10,
                "d2": 10,
                "d1": 10,
            },
        }

        response = client.post("/api/billing/process", json=billing_data)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["items"]) == 3

    def test_get_purchase_history(self, client, sample_bill):
        """Test retrieving purchase history by email"""
        response = client.get(f"/api/billing/history/{sample_bill.customer_email}")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        # Check that the response has the expected structure
        if len(data) > 0:
            assert "id" in data[0]
            assert "invoice_number" in data[0]

    def test_get_purchase_history_no_results(self, client):
        """Test retrieving purchase history with no results"""
        response = client.get("/api/billing/history/nonexistent@example.com")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 0

    def test_get_bill_detail(self, client, sample_bill):
        """Test retrieving detailed bill information"""
        response = client.get(f"/api/billing/history/detail/{sample_bill.id}")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["invoice_number"] == sample_bill.invoice_number
        assert "items" in data
        assert len(data["items"]) >= 1

    def test_get_bill_detail_not_found(self, client):
        """Test retrieving non-existent bill detail"""
        fake_uuid = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/api/billing/history/detail/{fake_uuid}")

        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.integration
class TestInfraEndpoints:
    """Integration tests for infrastructure endpoints"""

    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/api/infra/health")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "status" in data
        assert "database" in data
        assert data["status"] == "healthy"
        assert data["database"] == "connected"


@pytest.mark.integration
class TestBillingHTMLView:
    """Integration tests for HTML billing page"""

    def test_billing_page_loads(self, client):
        """Test that billing HTML page loads"""
        response = client.get("/")

        assert response.status_code == status.HTTP_200_OK
        assert "text/html" in response.headers["content-type"]
        assert b"Billing Page" in response.content


@pytest.mark.integration
class TestEndToEndBillingFlow:
    """End-to-end integration tests"""

    def test_complete_billing_flow(self, client):
        """Test complete billing flow from product creation to bill generation"""
        # Step 1: Create a product
        product_data = {
            "product_id": "E2E001",
            "name": "E2E Product",
            "available_stocks": 100,
            "price": 100.0,
            "tax_percentage": 18.0,
        }
        create_response = client.post("/api/products/", json=product_data)
        assert create_response.status_code == status.HTTP_201_CREATED

        # Step 2: Get all products to find our product's UUID
        list_response = client.get("/api/products/")
        assert list_response.status_code == status.HTTP_200_OK
        products = list_response.json()["results"]
        e2e_product = next((p for p in products if p["product_id"] == "E2E001"), None)
        assert e2e_product is not None
        product_uuid = e2e_product["id"]

        # Step 3: Process billing
        billing_data = {
            "customer_email": "e2e@example.com",
            "items": [{"product_id": "E2E001", "quantity": 2}],
            "cash_paid": 300.0,
            "shop_denominations": {
                "d500": 5,
                "d100": 10,
                "d50": 10,
                "d20": 10,
                "d10": 10,
                "d5": 10,
                "d2": 10,
                "d1": 10,
            },
        }
        billing_response = client.post("/api/billing/process", json=billing_data)
        assert billing_response.status_code == status.HTTP_200_OK
        bill_data = billing_response.json()

        # Step 4: Verify stock was updated
        product_response = client.get(f"/api/products/{product_uuid}")
        assert product_response.status_code == status.HTTP_200_OK
        product = product_response.json()
        assert product["available_stocks"] == 98  # 100 - 2

        # Step 5: Retrieve purchase history
        history_response = client.get("/api/billing/history/e2e@example.com")
        assert history_response.status_code == status.HTTP_200_OK
        history = history_response.json()
        assert len(history) >= 1

        # Step 6: Get bill detail
        bill_id = history[0]["id"]
        detail_response = client.get(f"/api/billing/history/detail/{bill_id}")
        assert detail_response.status_code == status.HTTP_200_OK
        detail = detail_response.json()
        assert detail["customer_email"] == "e2e@example.com"
        assert len(detail["items"]) == 1
        assert detail["items"][0]["product_id"] == "E2E001"
