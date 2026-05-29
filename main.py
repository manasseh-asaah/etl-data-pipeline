"""
African Countries ETL Pipeline
================================
A modular Extract → Transform → Load pipeline that:

  1. EXTRACTS country data for Africa from the REST Countries public API
  2. TRANSFORMS raw JSON into a clean, typed DataFrame (flattening nested
     fields, computing population density, validating quality)
  3. LOADS the result into a SQLite database and runs five analytical
     SQL queries
  4. EXPORTS the full table to CSV

Usage:
    pip install -r requirements.txt
    python main.py

Outputs:
    data/africa_countries.db        – SQLite database
    outputs/african_countries.csv   – CSV export
    outputs/pipeline.log            – Full run log
"""

import logging
import os
import sys
from datetime import datetime

from config import COUNTRIES_API_URL, DATABASE_PATH, TABLE_NAME, OUTPUT_DIR, LOG_FILE
from pipeline.extract import extract_countries
from pipeline.transform import transform, validate
from pipeline.load import load_to_sqlite, run_queries, export_csv

# ── Logging setup ──────────────────────────────────────────────────────────────
os.makedirs(OUTPUT_DIR, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


def run() -> bool:
    """Execute the full ETL pipeline. Returns True on success."""
    start = datetime.now()
    logger.info("=" * 60)
    logger.info("  African Countries ETL Pipeline — starting")
    logger.info(f"  {start.strftime('%Y-%m-%d  %H:%M:%S')}")
    logger.info("=" * 60)

    try:
        # 1. EXTRACT
        raw = extract_countries(COUNTRIES_API_URL)

        # 2. TRANSFORM
        df = transform(raw)

        # 3. VALIDATE
        if not validate(df):
            logger.error("Data validation failed — aborting pipeline.")
            return False

        # 4. LOAD
        rows = load_to_sqlite(df, DATABASE_PATH, TABLE_NAME)

        # 5. QUERY
        run_queries(DATABASE_PATH)

        # 6. EXPORT
        export_csv(DATABASE_PATH, TABLE_NAME, OUTPUT_DIR)

        # Summary
        duration = (datetime.now() - start).total_seconds()
        logger.info("=" * 60)
        logger.info(f"  ✅  Pipeline completed successfully")
        logger.info(f"  Rows loaded : {rows}")
        logger.info(f"  Duration    : {duration:.2f}s")
        logger.info(f"  DB          : {DATABASE_PATH}")
        logger.info(f"  Log         : {LOG_FILE}")
        logger.info("=" * 60)
        return True

    except Exception as exc:
        logger.exception(f"Pipeline failed: {exc}")
        return False


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
