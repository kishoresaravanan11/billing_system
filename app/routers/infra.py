from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from app import schemas
from app.database import get_db

infra_blueprint = APIRouter(prefix="/api/infra", tags=["infrastructure"])


@infra_blueprint.get(
    "/health",
    response_model=schemas.HealthCheckResponse,
    status_code=status.HTTP_200_OK,
)
def health_check(db: Session = Depends(get_db)):
    """
    Infrastructure health check endpoint

    Checks:
    - API server status
    - Database connectivity

    Returns:
    - status: "healthy" or "unhealthy"
    - database: "connected" or "disconnected"
    """
    db_status = "disconnected"
    overall_status = "unhealthy"

    try:
        # Execute a simple query to check database connectivity
        db.execute(text("SELECT 1"))
        db_status = "connected"
        overall_status = "healthy"
    except Exception as e:
        # Database connection failed
        db_status = f"disconnected: {str(e)}"
        overall_status = "unhealthy"

    return schemas.HealthCheckResponse(status=overall_status, database=db_status)
