from sqlalchemy.orm import Session
from app import schemas
from app.repositories import product_repository
from typing import List, Optional
from fastapi import Request
from urllib.parse import urlencode
from uuid import UUID

# Error messages
ERROR_PRODUCT_ALREADY_EXISTS = "Product with ID '{product_id}' already exists"


def get_all_products(
    db: Session,
    request: Request,
    offset: int = 0,
    limit: int = 100,
    search_params: schemas.ProductSearchParams = None,
) -> schemas.PaginatedProductResponse:
    """Get all products with filtering, sorting, and pagination"""
    if search_params is None:
        search_params = schemas.ProductSearchParams()

    db_products, total_count = product_repository.get_all_products_with_count(
        db,
        offset,
        limit,
        search_params.name,
        search_params.product_id,
        search_params.sort_by,
        search_params.sort_order,
    )

    products = [schemas.Product.model_validate(p) for p in db_products]

    # Build base URL
    base_url = str(request.url.replace(query=""))

    # Build query parameters dict (excluding offset for page-based params)
    query_params = {}
    if limit != 100:
        query_params["limit"] = limit
    if search_params.name:
        query_params["name"] = search_params.name
    if search_params.product_id:
        query_params["product_id"] = search_params.product_id
    if search_params.sort_by != "created_at":
        query_params["sort_by"] = search_params.sort_by
    if search_params.sort_order != "desc":
        query_params["sort_order"] = search_params.sort_order

    # Calculate current page number (1-indexed)
    current_page = (offset // limit) + 1

    # Build next page URL
    next_page_url = None
    if offset + limit < total_count:
        next_page_num = current_page + 1
        next_params = {**query_params, "page": next_page_num}
        next_page_url = f"{base_url}?{urlencode(next_params)}"

    # Build previous page URL
    previous_page_url = None
    if offset > 0:
        previous_page_num = current_page - 1
        if previous_page_num > 0:
            prev_params = {**query_params, "page": previous_page_num}
            previous_page_url = f"{base_url}?{urlencode(prev_params)}"

    return schemas.PaginatedProductResponse(
        count=total_count,
        next_page=next_page_url,
        previous_page=previous_page_url,
        results=products,
    )


def get_product(db: Session, id: UUID) -> Optional[schemas.Product]:
    """
    Get product by UUID

    Args:
        db: Database session
        id: UUID identifier of the product (not the product_id string)

    Returns:
        Product schema if found, None otherwise
    """
    db_product = product_repository.get_product_by_id(db, id)
    if db_product:
        return schemas.Product.model_validate(db_product)
    return None


def create_product(db: Session, product: schemas.ProductCreate) -> schemas.Product:
    """
    Create a new product

    Args:
        db: Database session
        product: Product creation data (includes product_id string)

    Business logic:
        - Checks if product_id (string identifier) already exists
        - Auto-generates UUID id field

    Returns:
        Created product schema

    Raises:
        ValueError: If product_id already exists
    """
    existing = product_repository.get_product_by_product_id(db, product.product_id)
    if existing:
        raise ValueError(
            ERROR_PRODUCT_ALREADY_EXISTS.format(product_id=product.product_id)
        )

    db_product = product_repository.create_product(db, product)
    return schemas.Product.model_validate(db_product)


def update_product(
    db: Session, id: UUID, product_update: schemas.ProductUpdate
) -> Optional[schemas.Product]:
    """
    Update product by UUID

    Args:
        db: Database session
        id: UUID identifier of the product (not the product_id string)
        product_update: Fields to update

    Returns:
        Updated product schema if found, None otherwise
    """
    db_product = product_repository.update_product(db, id, product_update)
    if db_product:
        return schemas.Product.model_validate(db_product)
    return None


def delete_product(db: Session, id: UUID) -> bool:
    """
    Delete product by UUID

    Args:
        db: Database session
        id: UUID identifier of the product (not the product_id string)

    Returns:
        True if deleted, False if not found
    """
    return product_repository.delete_product(db, id)
