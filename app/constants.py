"""
Application constants
All hardcoded values should be stored here
"""

# Denominations
DENOMINATIONS = [500, 100, 50, 20, 10, 5, 2, 1]

# Pagination defaults
DEFAULT_PAGE_SIZE = 100
DEFAULT_OFFSET = 0

# Validation limits
MIN_QUANTITY = 1
MIN_STOCK = 0
MIN_PRICE = 0.01
MIN_TAX_PERCENTAGE = 0
MAX_TAX_PERCENTAGE = 100

# Database
DB_CENTS_MULTIPLIER = 100  # For denomination calculations
