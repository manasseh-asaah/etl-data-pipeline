"""
pipeline/load.py
----------------
LOAD phase: persists transformed data to SQLite and runs analytical SQL queries.
"""

import logging
import os
import sqlite3

import pandas as pd

logger = logging.getLogger(__name__)


def load_to_sqlite(df: pd.DataFrame, db_path: str, table_name: str) -> int:
    """
    Load a DataFrame into a SQLite table (full refresh strategy).

    Args:
        df:         Transformed DataFrame.
        db_path:    Path to the SQLite database file.
        table_name: Target table name (will be replaced on each run).

    Returns:
        Number of rows loaded.
    """
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    logger.info(f"[LOAD] Writing {len(df)} rows → {db_path} :: {table_name}")

    with sqlite3.connect(db_path) as conn:
        df.to_sql(table_name, conn, if_exists="replace", index=True, index_label="id")
        count = pd.read_sql(f"SELECT COUNT(*) AS n FROM {table_name}", conn)["n"][0]

    logger.info(f"[LOAD] {count} rows successfully loaded.")
    return int(count)


QUERIES: dict[str, str] = {
    "top_10_by_population": """
        SELECT country_name, flag_emoji, population
        FROM african_countries
        ORDER BY population DESC
        LIMIT 10
    """,
    "top_10_by_area": """
        SELECT country_name, area_km2
        FROM african_countries
        ORDER BY area_km2 DESC
        LIMIT 10
    """,
    "highest_population_density": """
        SELECT country_name, population_density
        FROM african_countries
        WHERE area_km2 > 0
        ORDER BY population_density DESC
        LIMIT 10
    """,
    "population_by_subregion": """
        SELECT subregion,
               COUNT(*)          AS country_count,
               SUM(population)   AS total_population,
               AVG(population)   AS avg_population
        FROM african_countries
        GROUP BY subregion
        ORDER BY total_population DESC
    """,
    "landlocked_countries": """
        SELECT country_name, population, area_km2
        FROM african_countries
        WHERE landlocked = 1
        ORDER BY population DESC
    """,
}


def run_queries(db_path: str) -> dict[str, pd.DataFrame]:
    """
    Execute the analytical SQL queries on the loaded database.

    Returns:
        Dict mapping query name → result DataFrame.
    """
    logger.info("[QUERY] Running analytical SQL queries...")
    results: dict[str, pd.DataFrame] = {}

    with sqlite3.connect(db_path) as conn:
        for name, sql in QUERIES.items():
            df = pd.read_sql(sql.strip(), conn)
            results[name] = df
            logger.info(f"\n  ── {name} ──\n{df.to_string(index=False)}")

    return results


def export_csv(db_path: str, table_name: str, output_dir: str) -> str:
    """Export the main table to a CSV file."""
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, f"{table_name}.csv")

    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql(f"SELECT * FROM {table_name}", conn)

    df.to_csv(out_path, index=False)
    logger.info(f"[EXPORT] CSV saved → {out_path}")
    return out_path
