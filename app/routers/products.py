from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from uuid import UUID
from app import schemas
from app.database import get_db
from app.services import product_service

product_blueprint = APIRouter(prefix="/api/products", tags=["products"])


@product_blueprint.get(
    "/", response_model=schemas.PaginatedProductResponse, status_code=status.HTTP_200_OK
)
def list_products(
    request: Request,
    page: int = None,
    offset: int = None,
    limit: int = 10,
    search_params: schemas.ProductSearchParams = Depends(),
    db: Session = Depends(get_db),
):
    """
    Get all products with filtering, sorting, and pagination

    - **page**: Page number (1-indexed, takes precedence over offset)
    - **offset**: Number of records to skip (default: 0, ignored if page is provided)
    - **limit**: Maximum number of records to return (default: 10)
    - **name**: Filter by product name (partial match, case-insensitive)
    - **product_id**: Filter by product ID (partial match, case-insensitive)
    - **sort_by**: Field to sort by (default: created_at). Options: created_at, name, product_id, price, available_stocks
    - **sort_order**: Sort order (default: desc). Options: asc, desc

    **Response includes:**
    - **count**: Total number of products matching the filters
    - **next_page**: Full URL for the next page (null if on last page)
    - **previous_page**: Full URL for the previous page (null if on first page)
    - **results**: List of products for the current page
    """
    # Convert page to offset if page is provided
    if page is not None:
        offset = (page - 1) * limit if page > 0 else 0
    elif offset is None:
        offset = 0

    return product_service.get_all_products(
        db,
        request=request,
        offset=offset,
        limit=limit,
        search_params=search_params,
    )


@product_blueprint.get(
    "/{id}", response_model=schemas.Product, status_code=status.HTTP_200_OK
)
def get_product(id: UUID, db: Session = Depends(get_db)):
    """
    Get a specific product by UUID

    - **id**: The UUID identifier of the product (not the product_id string)
    """
    product = product_service.get_product(db, id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    return product


@product_blueprint.post(
    "/",
    response_model=schemas.ProductOperationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """Create a new product"""
    try:
        product_service.create_product(db, product)
        return schemas.ProductOperationResponse(
            success=True, message="Product created successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@product_blueprint.put(
    "/{id}",
    response_model=schemas.ProductOperationResponse,
    status_code=status.HTTP_200_OK,
)
def update_product(
    id: UUID,
    product_update: schemas.ProductUpdate,
    db: Session = Depends(get_db),
):
    """
    Update a product by UUID (supports partial updates)

    - **id**: The UUID identifier of the product (not the product_id string)
    - **product_update**: Fields to update (name, available_stocks, price, tax_percentage)

    Note: Only fields provided in the request will be updated. Omitted fields remain unchanged.
    """
    product = product_service.update_product(db, id, product_update)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    return schemas.ProductOperationResponse(
        success=True, message="Product updated successfully"
    )


@product_blueprint.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(id: UUID, db: Session = Depends(get_db)):
    """
    Delete a product by UUID

    - **id**: The UUID identifier of the product (not the product_id string)
    """
    if not product_service.delete_product(db, id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
