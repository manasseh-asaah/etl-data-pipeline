"""
tests/test_load.py
------------------
Unit tests for the load stage — uses a temporary file-based SQLite DB
so no real database is modified.
"""

import os
import sqlite3
import tempfile
import pytest
import pandas as pd

from pipeline.load import load_to_sqlite, run_queries, export_csv

SAMPLE_DF = pd.DataFrame([
    {
        "country_name": "Ghana", "official_name": "Republic of Ghana",
        "capital": "Accra", "subregion": "Western Africa",
        "population": 32395450, "area_km2": 238533.0,
        "population_density": 135.8, "languages": "English, Akan",
        "currencies": "Ghanaian cedi", "timezones": "UTC+00:00",
        "landlocked": False, "un_member": True, "flag_emoji": "🇬🇭",
    },
    {
        "country_name": "Niger", "official_name": "Republic of Niger",
        "capital": "Niamey", "subregion": "Western Africa",
        "population": 25252722, "area_km2": 1267000.0,
        "population_density": 19.9, "languages": "French",
        "currencies": "West African CFA franc", "timezones": "UTC+01:00",
        "landlocked": True, "un_member": True, "flag_emoji": "🇳🇪",
    },
])


@pytest.fixture
def tmp_db(tmp_path):
    """Temporary SQLite database path."""
    db_dir = tmp_path / "data"
    db_dir.mkdir()
    return str(db_dir / "test.db")


@pytest.fixture
def tmp_out(tmp_path):
    """Temporary output directory."""
    return str(tmp_path / "outputs")


class TestLoadToSQLite:
    def test_returns_correct_row_count(self, tmp_db):
        count = load_to_sqlite(SAMPLE_DF, tmp_db, "african_countries")
        assert count == 2

    def test_data_persisted_correctly(self, tmp_db):
        load_to_sqlite(SAMPLE_DF, tmp_db, "african_countries")
        with sqlite3.connect(tmp_db) as conn:
            result = pd.read_sql("SELECT * FROM african_countries", conn)
        assert "Ghana" in result["country_name"].values

    def test_full_refresh_on_rerun(self, tmp_db):
        load_to_sqlite(SAMPLE_DF, tmp_db, "african_countries")
        load_to_sqlite(SAMPLE_DF.head(1), tmp_db, "african_countries")
        with sqlite3.connect(tmp_db) as conn:
            count = pd.read_sql("SELECT COUNT(*) AS n FROM african_countries", conn)["n"][0]
        assert count == 1  # table replaced, not appended

    def test_creates_db_directory_if_missing(self, tmp_path):
        db_path = str(tmp_path / "nested" / "dir" / "test.db")
        load_to_sqlite(SAMPLE_DF, db_path, "african_countries")
        assert os.path.exists(db_path)


class TestRunQueries:
    def test_returns_dict_of_dataframes(self, tmp_db):
        load_to_sqlite(SAMPLE_DF, tmp_db, "african_countries")
        results = run_queries(tmp_db)
        assert isinstance(results, dict)
        for df in results.values():
            assert isinstance(df, pd.DataFrame)

    def test_top_by_population_sorted_correctly(self, tmp_db):
        load_to_sqlite(SAMPLE_DF, tmp_db, "african_countries")
        results = run_queries(tmp_db)
        pop = results["top_10_by_population"]
        assert pop["population"].iloc[0] >= pop["population"].iloc[-1]

    def test_landlocked_query_returns_only_landlocked(self, tmp_db):
        load_to_sqlite(SAMPLE_DF, tmp_db, "african_countries")
        results = run_queries(tmp_db)
        landlocked = results["landlocked_countries"]
        assert len(landlocked) == 1
        assert landlocked["country_name"].iloc[0] == "Niger"


class TestExportCsv:
    def test_csv_file_created(self, tmp_db, tmp_out):
        load_to_sqlite(SAMPLE_DF, tmp_db, "african_countries")
        export_csv(tmp_db, "african_countries", tmp_out)
        assert os.path.exists(os.path.join(tmp_out, "african_countries.csv"))

    def test_csv_contains_correct_data(self, tmp_db, tmp_out):
        load_to_sqlite(SAMPLE_DF, tmp_db, "african_countries")
        export_csv(tmp_db, "african_countries", tmp_out)
        df = pd.read_csv(os.path.join(tmp_out, "african_countries.csv"))
        assert "Ghana" in df["country_name"].values
