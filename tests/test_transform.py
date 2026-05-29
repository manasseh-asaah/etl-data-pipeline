"""
tests/test_transform.py
------------------------
Unit tests for the transform and validate pipeline stages.
Runs fully offline with synthetic data.
"""

import pytest
import pandas as pd
from pipeline.transform import transform, validate


SAMPLE_RAW = [
    {
        "name": {"common": "Ghana", "official": "Republic of Ghana"},
        "capital": ["Accra"],
        "subregion": "Western Africa",
        "population": 32395450,
        "area": 238533.0,
        "languages": {"aka": "Akan", "eng": "English"},
        "currencies": {"GHS": {"name": "Ghanaian cedi", "symbol": "₵"}},
        "timezones": ["UTC+00:00"],
        "landlocked": False,
        "unMember": True,
        "flag": "🇬🇭",
    },
    {
        "name": {"common": "Niger", "official": "Republic of Niger"},
        "capital": ["Niamey"],
        "subregion": "Western Africa",
        "population": 25252722,
        "area": 1267000.0,
        "languages": {"fra": "French"},
        "currencies": {"XOF": {"name": "West African CFA franc", "symbol": "Fr"}},
        "timezones": ["UTC+01:00"],
        "landlocked": True,
        "unMember": True,
        "flag": "🇳🇪",
    },
]

MALFORMED_RECORD = {"name": None, "population": None}


class TestTransform:
    def test_returns_dataframe(self):
        df = transform(SAMPLE_RAW)
        assert isinstance(df, pd.DataFrame)

    def test_correct_row_count(self):
        df = transform(SAMPLE_RAW)
        assert len(df) == 2

    def test_required_columns_present(self):
        df = transform(SAMPLE_RAW)
        required = {"country_name", "population", "area_km2", "population_density",
                    "capital", "subregion", "languages", "currencies", "landlocked"}
        assert required.issubset(df.columns)

    def test_country_names_extracted(self):
        df = transform(SAMPLE_RAW)
        assert "Ghana" in df["country_name"].values
        assert "Niger" in df["country_name"].values

    def test_sorted_by_population_desc(self):
        df = transform(SAMPLE_RAW)
        assert df["population"].iloc[0] >= df["population"].iloc[1]

    def test_population_density_computed(self):
        df = transform(SAMPLE_RAW)
        ghana = df[df["country_name"] == "Ghana"].iloc[0]
        expected = round(32395450 / 238533.0, 2)
        assert ghana["population_density"] == pytest.approx(expected, rel=1e-2)

    def test_landlocked_flag_correct(self):
        df = transform(SAMPLE_RAW)
        assert df[df["country_name"] == "Niger"]["landlocked"].values[0] == True
        assert df[df["country_name"] == "Ghana"]["landlocked"].values[0] == False

    def test_languages_joined_as_string(self):
        df = transform(SAMPLE_RAW)
        ghana = df[df["country_name"] == "Ghana"].iloc[0]
        assert "English" in ghana["languages"]

    def test_missing_capital_defaults_to_na(self):
        raw = [{**SAMPLE_RAW[0], "capital": None}]
        df = transform(raw)
        assert df["capital"].iloc[0] == "N/A"

    def test_zero_area_gives_zero_density(self):
        raw = [{**SAMPLE_RAW[0], "area": 0}]
        df = transform(raw)
        assert df["population_density"].iloc[0] == 0.0

    def test_skips_malformed_records_gracefully(self):
        raw = SAMPLE_RAW + [MALFORMED_RECORD]
        df = transform(raw)
        assert len(df) >= 2  # malformed record skipped, valid ones retained

    def test_empty_input_returns_empty_df(self):
        df = transform([])
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 0


class TestValidate:
    def test_valid_data_passes(self):
        df = transform(SAMPLE_RAW)
        assert validate(df) is True

    def test_empty_dataframe_fails(self):
        assert validate(pd.DataFrame()) is False

    def test_missing_required_column_fails(self):
        df = transform(SAMPLE_RAW).drop(columns=["population"])
        assert validate(df) is False

    def test_null_country_name_fails(self):
        df = transform(SAMPLE_RAW).copy()
        df.loc[0, "country_name"] = None
        assert validate(df) is False

    def test_negative_population_fails(self):
        df = transform(SAMPLE_RAW).copy()
        df.loc[0, "population"] = -1
        assert validate(df) is False

    def test_negative_area_fails(self):
        df = transform(SAMPLE_RAW).copy()
        df.loc[0, "area_km2"] = -500
        assert validate(df) is False
