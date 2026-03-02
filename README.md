# 🛒 Billing System

A comprehensive billing system built with **FastAPI**, **PostgreSQL**, and **Docker**. Features include product management, billing with tax calculations, denomination-based change calculation, asynchronous email invoicing, and purchase history tracking.

## ✨ Features

- **Product Management**: CRUD operations for products with stock tracking
- **Billing System**: Create bills with multiple products, automatic tax calculation
- **Smart Denomination Calculation**: Calculate balance change using ₹500, 100, 50, 20, 10, 5, 2, 1 denominations
- **Async Email Invoicing**: Automatically send invoice emails to customers
- **Purchase History**: View all purchases by customer email with detailed invoice information
- **RESTful API**: Complete API with Swagger documentation
- **Docker Support**: Fully containerized with Docker Compose
- **Comprehensive Tests**: Unit and integration tests with coverage reporting

## 🏗️ Tech Stack

- **Backend**: FastAPI (Python 3.11)
- **Database**: PostgreSQL 16
- **ORM**: SQLAlchemy
- **Validation**: Pydantic
- **Containerization**: Docker & Docker Compose
- **Email**: aiosmtplib (async email sending)
- **Templates**: Jinja2
- **Testing**: pytest

## 📋 Prerequisites

- Docker & Docker Compose installed
- (Optional) Gmail account for email functionality

## Suggestions
Sample screenshots of the application are available in the `sample_images` folder for your reference.

For easiest setup, use Docker—this allows you to start both the database and application with a single command.
After spinning up the containers use `make seed` to insert some product data in the product table and play around.

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone <repository-url>
cd billing_system
```

### 2. Start the application

```bash
make build
make init
```

Or using docker-compose directly:

```bash
docker-compose up --build
```

This will:
- Build the FastAPI application container
- Start PostgreSQL database container
- Apply database migrations automatically
- Start the application on http://localhost:8000

### 3. Access the application

- **Billing Page**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Alternative API Docs**: http://localhost:8000/redoc

## 🗄️ Database Setup

Database tables are created automatically via Alembic migrations when the application starts.

### Add Sample Products

You can add sample products via the API or Swagger UI:

```bash
curl -X POST "http://localhost:8000/api/products/" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": "PROD001",
    "name": "Laptop",
    "available_stocks": 50,
    "price": 45000.00,
    "tax_percentage": 18.0
  }'
```

Or use the Swagger UI at http://localhost:8000/docs

### Database Migrations

```bash
# Apply pending migrations
make db-upgrade

# Create new migration
make db-create MSG='add new field'

# Show current version
make db-current

# Show migration history
make db-history

# Rollback last migration
make db-downgrade
```

## 📧 Email Configuration (Optional)

To enable email invoice sending, update the email settings in your config file:

Edit `config/serverlocal.cfg`:

```ini
[email]
smtp_host = smtp.gmail.com
smtp_port = 587
smtp_user = your-email@gmail.com
smtp_password = your-app-password
from_email = your-email@gmail.com
```

**For Gmail:**
- Enable 2-Factor Authentication
- Generate an App Password: https://myaccount.google.com/apppasswords
- Use the App Password (not your regular password)

**Note**: If email is not configured, the application works normally but invoices won't be sent via email.

## 📖 API Endpoints

### Products

- `POST /api/products/` - Create a new product
- `GET /api/products/` - List all products (with pagination)
- `GET /api/products/{id}` - Get a specific product by UUID
- `PUT /api/products/{id}` - Update a product
- `DELETE /api/products/{id}` - Delete a product

### Billing

- `POST /api/billing/process` - Process a billing transaction
- `GET /api/billing/history/{email}` - Get purchase history by customer email
- `GET /api/billing/history/detail/{bill_id}` - Get detailed bill information

### Infrastructure

- `GET /api/infra/health` - Health check endpoint

### Web Pages

- `GET /` - Billing page (create new bill)

## 💡 Usage

### Creating a Bill

1. Navigate to http://localhost:8000
2. Enter customer email
3. Click "Add New" to add products
4. Enter Product ID and quantity for each item
5. Enter available shop denominations (₹500, 100, 50, 20, 10, 5, 2, 1)
6. Enter cash paid by customer
7. Click "Generate Bill"
8. View invoice with:
   - All purchased items with tax breakdown
   - Total amounts
   - Balance denominations to return to customer
9. Invoice automatically sent to customer email (if configured)

### Viewing Purchase History

1. On billing page, click "View Purchase History"
2. Enter customer email and click "Search"
3. View list of all purchases with invoice numbers and amounts
4. Click on any purchase to view detailed invoice
5. Click "Back to List" to return to purchase list

## 🧪 Testing

The project includes comprehensive unit and integration tests with 67+ test cases.

### Running Tests in Docker (Recommended)

```bash
# Run all tests (with coverage report)
make test

# Run only unit tests (fast)
make test-unit

# Run only integration tests
make test-integration
```

### Running Tests Locally

First, ensure dependencies are installed:

```bash
pip install -r requirements.txt
```

Then run tests:

```bash
# Run all tests
pytest

# Run unit tests only
pytest -m unit

# Run integration tests only
pytest -m integration

# Run specific test file
pytest tests/unit/test_billing_service.py

# Run specific test
pytest tests/unit/test_billing_service.py::TestCalculateBalanceDenominations::test_exact_change_with_large_notes

# Verbose output
pytest -v
```

### Test Structure

```
tests/
├── conftest.py                      # Test fixtures and configuration
├── unit/                            # Unit tests (42 tests)
│   ├── test_billing_service.py    # Billing logic tests
│   └── test_repositories.py        # Database operation tests
└── integration/                     # Integration tests (25 tests)
    └── test_api_endpoints.py       # API endpoint tests
```

### Test Coverage

Tests automatically show coverage report with:
- Statement coverage
- Branch coverage
- Missing lines indication

Example output:
```
---------- coverage: platform linux, python 3.11.0-final-0 ----------
Name                                   Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------------------------------------
app/services/billing_service.py         145     12     45      8    89%   23-25, 67-69
app/repositories/bill_repository.py      58      5     12      2    92%   45-47
----------------------------------------------------------------------------------
TOTAL                                    812     45    145     18    91%
```

## 🛠️ Make Commands

The project includes a Makefile with helpful commands:

```bash
# View all available commands
make help

# Docker Commands
make build       # Build Docker containers
make init        # Start application
make down        # Stop application
make restart     # Restart application
make logs        # View application logs
make clean       # Stop and remove all containers and volumes

# Database Migration Commands
make db-upgrade  # Apply all pending migrations
make db-downgrade # Rollback last migration
make db-current  # Show current migration version
make db-history  # Show migration history
make db-create MSG='description'  # Create new migration
make db-reset    # Reset database (drop all and recreate)

# Test Commands
make test        # Run all tests
make test-unit   # Run unit tests only
make test-integration  # Run integration tests only

# Data Commands
make seed        # Seed database with sample products
```

## 🗂️ Project Structure

```
billing_system/
├── app/
│   ├── __init__.py
│   ├── app_definition.py       # FastAPI application entry point
│   ├── database.py             # Database configuration
│   ├── models.py               # SQLAlchemy models
│   ├── schemas.py              # Pydantic schemas
│   ├── config.py               # Configuration loader
│   ├── constants.py            # Application constants
│   ├── routers/
│   │   ├── products.py         # Product endpoints
│   │   ├── billing.py          # Billing endpoints
│   │   └── infra.py            # Infrastructure endpoints
│   ├── services/
│   │   ├── billing_service.py  # Billing business logic
│   │   ├── product_service.py  # Product business logic
│   │   └── email_service.py    # Email sending service
│   ├── repositories/
│   │   ├── product_repository.py  # Product database operations
│   │   └── bill_repository.py     # Bill database operations
│   └── templates/
│       └── billing.html        # Billing page UI
├── tests/
│   ├── conftest.py             # Test fixtures
│   ├── unit/                   # Unit tests
│   └── integration/            # Integration tests
├── config/                     # Environment-specific configs
│   ├── serverlocal.cfg
│   ├── serverdev.cfg
│   ├── serverqa.cfg
│   ├── serverstg.cfg
│   └── serverprod.cfg
├── migrations/                 # Alembic database migrations
├── docker-compose.yml          # Docker Compose configuration
├── Dockerfile                  # Application Dockerfile
├── Makefile                    # Make commands
├── requirements.txt            # Python dependencies
├── pytest.ini                  # Pytest configuration
└── README.md                   # This file
```

## 🔧 Development

### Running without Docker

#### Step 1: Install PostgreSQL

**On macOS (using Homebrew):**
```bash
# Install PostgreSQL
brew install postgresql@16

# Start PostgreSQL service
brew services start postgresql@16

# Verify installation
psql --version
```

**On Ubuntu/Debian:**
```bash
# Install PostgreSQL
sudo apt update
sudo apt install postgresql postgresql-contrib

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Verify installation
psql --version
```

**On Windows:**
1. Download PostgreSQL installer from https://www.postgresql.org/download/windows/
2. Run the installer and follow the setup wizard
3. Remember the password you set for the `postgres` user
4. PostgreSQL service starts automatically

#### Step 2: Create Database and User

**On macOS/Linux:**
```bash
# Switch to postgres user and open psql
sudo -u postgres psql

# Or on macOS with Homebrew
psql postgres
```

**In PostgreSQL shell (psql):**
```sql
-- Create database user
CREATE USER billing_user WITH PASSWORD 'billing_pass';

-- Create database
CREATE DATABASE billing_db OWNER billing_user;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE billing_db TO billing_user;

-- Exit psql
\q
```

**On Windows (using pgAdmin or psql):**
```sql
-- Open SQL Shell (psql) from Start Menu
-- Login as postgres user

CREATE USER billing_user WITH PASSWORD 'billing_pass';
CREATE DATABASE billing_db OWNER billing_user;
GRANT ALL PRIVILEGES ON DATABASE billing_db TO billing_user;
```

#### Step 3: Verify Database Connection

```bash
# Test connection
psql -h localhost -U billing_user -d billing_db

# If successful, you should see:
# billing_db=>

# Exit with \q
```

#### Step 4: Setup Python Environment

Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

#### Step 5: Configure Application

Edit `config/serverlocal.cfg`:

```ini
[database]
host = localhost
port = 5432
username = billing_user
password = billing_pass
database = billing_db

[app]
host = 0.0.0.0
port = 8000
debug = true
reload = true

[logging]
level = INFO
format = %(asctime)s - %(name)s - %(levelname)s - %(message)s

[email]
smtp_host = smtp.gmail.com
smtp_port = 587
smtp_user =
smtp_password =
from_email =
```

#### Step 6: Set Environment Variable

```bash
# On macOS/Linux
export ENV=local

# On Windows (Command Prompt)
set ENV=local

# On Windows (PowerShell)
$env:ENV="local"
```

#### Step 7: Run Database Migrations

```bash
alembic upgrade head
```

You should see output like:
```
INFO  [alembic.runtime.migration] Running upgrade  -> 819fd6f26e1a, initial_migration
INFO  [alembic.runtime.migration] Running upgrade 819fd6f26e1a -> ..., add_bills_tables
```

#### Step 8: Run the Application

```bash
uvicorn app.app_definition:app --reload
```

The application will be available at:
- http://localhost:8000
- API Docs: http://localhost:8000/docs

#### Step 9: Seed Sample Data (Optional)

```bash
python seed_products.py
```

### Stopping the Application

```bash
make down
```

To remove volumes (database data):

```bash
make clean
```

## 📝 Features Details

### Denomination Calculator

The system automatically calculates optimal change denominations using a greedy algorithm:
- Available denominations: ₹500, ₹100, ₹50, ₹20, ₹10, ₹5, ₹2, ₹1
- Uses shop's available denominations provided for each transaction
- Calculates minimal number of notes/coins needed for change

Example: For ₹782 change with sufficient denominations:
- ₹500 × 1
- ₹100 × 2
- ₹50 × 1
- ₹20 × 1
- ₹10 × 1
- ₹2 × 1

### Tax Calculation

- Each product has its own tax percentage
- Tax calculated per item: `(unit_price × quantity × tax_percentage) / 100`
- Total tax and grand total calculated automatically
- Net price rounded to nearest rupee (0.50+ rounds up)
- Balance calculated based on rounded net price

### Stock Management

- Stock automatically reduced when bill is generated
- Validation ensures sufficient stock before processing
- Prevents overselling
- Real-time stock updates reflected immediately

## 🐛 Troubleshooting

### Database connection errors (Docker)

```bash
# Check if containers are running
docker-compose ps

# Check database logs
docker-compose logs db

# Restart services
make restart
```

### PostgreSQL connection errors (Local Setup)

**Can't connect to PostgreSQL:**
```bash
# Check if PostgreSQL is running
# On macOS
brew services list | grep postgresql

# On Linux
sudo systemctl status postgresql

# On Windows
# Check Services app or use:
sc query postgresql-x64-16
```

**Start PostgreSQL if not running:**
```bash
# On macOS
brew services start postgresql@16

# On Linux
sudo systemctl start postgresql

# On Windows
# Start from Services app or:
net start postgresql-x64-16
```

**Password authentication failed:**
- Verify username and password in `config/serverlocal.cfg`
- Check PostgreSQL user exists: `psql -U postgres -c "\du"`
- Reset password if needed:
  ```sql
  psql -U postgres
  ALTER USER billing_user WITH PASSWORD 'billing_pass';
  ```

**Database does not exist:**
```bash
# Create the database
psql -U postgres -c "CREATE DATABASE billing_db OWNER billing_user;"
```

**Connection refused on localhost:5432:**
- Check if PostgreSQL is listening on port 5432
  ```bash
  sudo lsof -i :5432  # macOS/Linux
  netstat -an | findstr 5432  # Windows
  ```
- Check `postgresql.conf` for `listen_addresses` setting
- Restart PostgreSQL after changes

**Permission denied errors:**
```sql
-- Grant necessary permissions
psql -U postgres
GRANT ALL PRIVILEGES ON DATABASE billing_db TO billing_user;
GRANT ALL ON SCHEMA public TO billing_user;
```

### Email not sending

- Verify SMTP credentials in `config/serverlocal.cfg`
- Check application logs: `make logs`
- Email functionality is optional; billing works without it
- For Gmail, ensure you're using an App Password, not regular password

### Port already in use

Edit `docker-compose.yml` to use different port:
```yaml
ports:
  - "8001:8000"  # Use 8001 instead of 8000
```

### Tests failing

```bash
# Rebuild containers with latest code
make build

# Run specific test for debugging
docker-compose exec web pytest tests/unit/test_billing_service.py -v

# Check test database
docker-compose exec web pytest --collect-only
```

### Import errors in tests

- Ensure you're running from project root directory
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check Python path includes project root

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

### Development Guidelines

1. Write tests for new features
2. Ensure all tests pass: `make test`
3. Follow existing code style
4. Update documentation as needed
5. Keep commits focused and descriptive

## 👨‍💻 Author

Built with ❤️ using FastAPI, PostgreSQL, Docker, and modern Python best practices.

---
