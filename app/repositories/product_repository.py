from sqlalchemy.orm import Session
from app import models, schemas
from typing import List, Optional, Tuple
from uuid import UUID


def create_product(db: Session, product: schemas.ProductCreate) -> models.Product:
    """Create a new product in database"""
    db_product = models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def get_product_by_id(db: Session, id: UUID) -> Optional[models.Product]:
    """
    Get product by UUID

    Args:
        db: Database session
        id: UUID identifier (not the product_id string field)

    Returns:
        Product model if found, None otherwise
    """
    return db.query(models.Product).filter(models.Product.id == id).first()


def get_product_by_product_id(db: Session, product_id: str) -> Optional[models.Product]:
    """Get product by product_id (string identifier)"""
    return (
        db.query(models.Product).filter(models.Product.product_id == product_id).first()
    )


def get_all_products(
    db: Session,
    offset: int = 0,
    limit: int = 100,
    name: Optional[str] = None,
    product_id: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc"
) -> List[models.Product]:
    """Get all products with pagination, filtering, and sorting"""
    query = db.query(models.Product)

    # Apply filters
    if name:
        query = query.filter(models.Product.name.ilike(f"%{name}%"))
    if product_id:
        query = query.filter(models.Product.product_id.ilike(f"%{product_id}%"))

    # Apply sorting
    if sort_order.lower() == "asc":
        query = query.order_by(getattr(models.Product, sort_by).asc())
    else:
        query = query.order_by(getattr(models.Product, sort_by).desc())

    return query.offset(offset).limit(limit).all()


def get_all_products_with_count(
    db: Session,
    offset: int = 0,
    limit: int = 100,
    name: Optional[str] = None,
    product_id: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc"
) -> Tuple[List[models.Product], int]:
    """Get all products with pagination, filtering, sorting, and total count"""
    query = db.query(models.Product)

    # Apply filters
    if name:
        query = query.filter(models.Product.name.ilike(f"%{name}%"))
    if product_id:
        query = query.filter(models.Product.product_id.ilike(f"%{product_id}%"))

    # Get total count before pagination
    total_count = query.count()

    # Apply sorting
    if sort_order.lower() == "asc":
        query = query.order_by(getattr(models.Product, sort_by).asc())
    else:
        query = query.order_by(getattr(models.Product, sort_by).desc())

    products = query.offset(offset).limit(limit).all()

    return products, total_count


def update_product(
    db: Session, id: UUID, product_update: schemas.ProductUpdate
) -> Optional[models.Product]:
    """
    Update product by UUID

    Args:
        db: Database session
        id: UUID identifier (not the product_id string field)
        product_update: Fields to update

    Returns:
        Updated product model if found, None otherwise
    """
    db_product = get_product_by_id(db, id)
    if not db_product:
        return None

    update_data = product_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_product, field, value)

    db.commit()
    db.refresh(db_product)
    return db_product


def delete_product(db: Session, id: UUID) -> bool:
    """
    Delete product by UUID

    Args:
        db: Database session
        id: UUID identifier (not the product_id string field)

    Returns:
        True if deleted, False if not found
    """
    db_product = get_product_by_id(db, id)
    if db_product:
        db.delete(db_product)
        db.commit()
        return True
    return False


def update_product_stock(
    db: Session, id: UUID, quantity_change: int
) -> Optional[models.Product]:
    """
    Update product stock by UUID (increment or decrement)

    Args:
        db: Database session
        id: UUID identifier (not the product_id string field)
        quantity_change: Amount to change stock by (positive or negative)

    Returns:
        Updated product model if found, None otherwise
    """
    db_product = get_product_by_id(db, id)
    if db_product:
        db_product.available_stocks += quantity_change
        db.commit()
        db.refresh(db_product)
        return db_product
    return None
