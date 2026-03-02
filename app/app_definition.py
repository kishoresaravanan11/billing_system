from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.products import product_blueprint
from app.routers.billing import billing_blueprint, billing_views_blueprint
from app.routers.infra import infra_blueprint

# Database migrations are handled by Alembic
# Run: alembic upgrade head

app = FastAPI(
    title="Billing System API",
    description="A comprehensive billing system with FastAPI, PostgreSQL, and Docker",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(product_blueprint)
app.include_router(billing_blueprint)
app.include_router(billing_views_blueprint)
app.include_router(infra_blueprint)
