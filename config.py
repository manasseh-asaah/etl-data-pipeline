"""
config.py
---------
Centralised configuration for the ETL pipeline.
"""

# Source API
COUNTRIES_API_URL = "https://restcountries.com/v3.1/region/africa"

# Storage
DATABASE_PATH = "data/africa_countries.db"
TABLE_NAME = "african_countries"

# Output
OUTPUT_DIR = "outputs"

# Date range for log naming
LOG_FILE = f"{OUTPUT_DIR}/pipeline.log"
