#!/usr/bin/env python3
"""
Seed script to add sample products to the database.
Run this after starting the application with: python seed_products.py
"""

import requests
import json

API_URL = "http://localhost:8000/api/products/"

sample_products = [
    {
        "product_id": "PROD001",
        "name": "Medimix",
        "available_stocks": 50,
        "price": 45.00,
        "tax_percentage": 5.0,
    },
    {
        "product_id": "PROD002",
        "name": "Dove",
        "available_stocks": 200,
        "price": 50.00,
        "tax_percentage": 5.0,
    },
    {
        "product_id": "PROD003",
        "name": "Phone",
        "available_stocks": 150,
        "price": 2000.00,
        "tax_percentage": 12.0,
    },
    {
        "product_id": "PROD004",
        "name": "Watch",
        "available_stocks": 500,
        "price": 500.00,
        "tax_percentage": 12.0,
    },
    {
        "product_id": "PROD005",
        "name": "Rice",
        "available_stocks": 75,
        "price": 60,
        "tax_percentage": 3.0,
    },
    {
        "product_id": "PROD006",
        "name": "Headphones",
        "available_stocks": 120,
        "price": 200.00,
        "tax_percentage": 12.0,
    },
    {
        "product_id": "PROD007",
        "name": "AC",
        "available_stocks": 80,
        "price": 3500.00,
        "tax_percentage": 18.0,
    },
    {
        "product_id": "PROD008",
        "name": "Bag",
        "available_stocks": 100,
        "price": 800.00,
        "tax_percentage": 5.0,
    },
]


def seed_products():
    print("🌱 Seeding products...\n")

    success_count = 0
    error_count = 0

    for product in sample_products:
        try:
            response = requests.post(API_URL, json=product)

            if response.status_code == 201:
                print(f"✅ Created: {product['product_id']} - {product['name']}")
                success_count += 1
            elif response.status_code == 400 and "already exists" in response.text:
                print(f"⚠️  Already exists: {product['product_id']} - {product['name']}")
            else:
                print(
                    f"❌ Failed: {product['product_id']} - Status: {response.status_code}"
                )
                print(f"   Response: {response.text}")
                error_count += 1

        except requests.exceptions.RequestException as e:
            print(f"❌ Error connecting to API: {e}")
            print("   Make sure the application is running on http://localhost:8000")
            return

    print(f"\n📊 Summary:")
    print(f"   Successfully created: {success_count}")
    if error_count > 0:
        print(f"   Errors: {error_count}")
    print(f"\n✨ Done! Visit http://localhost:8000 to start billing.")


if __name__ == "__main__":
    seed_products()
