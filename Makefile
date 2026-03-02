.PHONY: help build up down restart logs seed clean db-upgrade db-downgrade db-current db-history db-create db-reset test test-unit test-integration

help:
	@echo "📋 Available commands:"
	@echo ""
	@echo "🐳 Docker Commands:"
	@echo "  make build       - Build Docker containers"
	@echo "  make init          - Start the application"
	@echo "  make down        - Stop the application"
	@echo "  make restart     - Restart the application"
	@echo "  make logs        - View application logs"
	@echo "  make clean       - Stop and remove all containers and volumes"
	@echo ""
	@echo "🗄️  Database Migration Commands:"
	@echo "  make db-upgrade  - Apply all pending migrations"
	@echo "  make db-downgrade - Rollback last migration"
	@echo "  make db-current  - Show current migration version"
	@echo "  make db-history  - Show migration history"
	@echo "  make db-create   - Create new migration (use MSG='description')"
	@echo "  make db-reset    - Reset database (drop all and recreate)"
	@echo ""
	@echo "🧪 Test Commands:"
	@echo "  make test        - Run all tests in container"
	@echo "  make test-unit   - Run only unit tests"
	@echo "  make test-integration - Run only integration tests"
	@echo ""
	@echo "🌱 Data Commands:"
	@echo "  make seed        - Seed database with sample products"

# Docker commands
build:
	@echo "🔨 Building containers..."
	docker-compose build

init:
	@echo "🚀 Starting application..."
	docker-compose up -d
	@echo "⏳ Waiting for services to be ready..."
	@sleep 3
	@echo "✅ Application running at http://localhost:8000"
	@echo "📚 API Docs: http://localhost:8000/docs"
	@echo "ℹ️  Database tables created automatically via migrations"

down:
	@echo "🛑 Stopping application..."
	docker-compose down

restart:
	@echo "🔄 Restarting application..."
	docker-compose restart

logs:
	@echo "📜 Viewing logs (Ctrl+C to exit)..."
	docker-compose logs -f

clean:
	@echo "🧹 Cleaning up containers and volumes..."
	docker-compose down -v
	@echo "✅ Cleanup complete!"

# Database migration commands
db-upgrade:
	@echo "⬆️  Applying database migrations..."
	docker-compose exec web alembic upgrade head
	@echo "✅ Migrations applied!"

db-downgrade:
	@echo "⬇️  Rolling back last migration..."
	docker-compose exec web alembic downgrade -1
	@echo "✅ Migration rolled back!"

db-current:
	@echo "📍 Current database version:"
	docker-compose exec web alembic current

db-history:
	@echo "📜 Migration history:"
	docker-compose exec web alembic history --verbose

db-create:
	@echo "✨ Creating new migration..."
	@if [ -z "$(MSG)" ]; then \
		echo "❌ Error: Please provide a message with MSG='description'"; \
		echo "   Example: make db-create MSG='add new field'"; \
		exit 1; \
	fi
	docker-compose exec web alembic revision --autogenerate -m "$(MSG)"
	@echo "✅ Migration created! Review the file in migrations/versions/"

db-reset:
	@echo "⚠️  WARNING: This will delete all data!"
	@echo "Press Ctrl+C to cancel, or wait 5 seconds to continue..."
	@sleep 5
	@echo "🔄 Resetting database..."
	docker-compose down -v
	docker-compose up -d db
	@echo "⏳ Waiting for database to be ready..."
	@sleep 5
	docker-compose up -d web
	@echo "✅ Database reset complete!"

# Data commands
seed:
	@echo "🌱 Seeding database with sample products..."
	@echo "⏳ Waiting for application to be ready..."
	@sleep 3
	docker-compose exec web python seed_products.py
	@echo "✅ Seeding completed!"

# Test commands
test:
	@echo "🧪 Running all tests in container..."
	docker-compose exec web pytest -v
	@echo "✅ All tests completed!"

test-unit:
	@echo "🧪 Running unit tests..."
	docker-compose exec web pytest -v -m unit
	@echo "✅ Unit tests completed!"

test-integration:
	@echo "🧪 Running integration tests..."
	docker-compose exec web pytest -v -m integration
	@echo "✅ Integration tests completed!"
