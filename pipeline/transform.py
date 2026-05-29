"""
pipeline/transform.py
---------------------
TRANSFORM phase: cleans, flattens, enriches, and validates the raw API data.
"""

import logging
import pandas as pd

logger = logging.getLogger(__name__)


def _safe_get(d: dict, *keys, default=None):
    """Safely traverse nested dicts."""
    for key in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(key, default)
    return d


def transform(raw: list[dict]) -> pd.DataFrame:
    """
    Flatten and clean raw country records into a structured DataFrame.

    Transformations applied:
      - Flattens nested fields (name, capital, languages, currencies)
      - Computes population density (people / km²)
      - Casts types and fills missing values
      - Sorts by population descending

    Args:
        raw: List of raw API records from the extract phase.

    Returns:
        Clean, typed pandas DataFrame.
    """
    logger.info(f"[TRANSFORM] Processing {len(raw)} records...")
    records = []

    for country in raw:
        try:
            population = country.get("population", 0) or 0
            area = country.get("area", 0) or 0

            records.append({
                "country_name":       _safe_get(country, "name", "common", default="Unknown"),
                "official_name":      _safe_get(country, "name", "official", default="Unknown"),
                "capital":            (country.get("capital") or ["N/A"])[0],
                "subregion":          country.get("subregion", "N/A") or "N/A",
                "population":         int(population),
                "area_km2":           float(area),
                "population_density": round(population / area, 2) if area > 0 else 0.0,
                "languages":          ", ".join((country.get("languages") or {}).values()) or "N/A",
                "currencies":         ", ".join(
                                          v.get("name", k)
                                          for k, v in (country.get("currencies") or {}).items()
                                      ) or "N/A",
                "timezones":          ", ".join(country.get("timezones") or []),
                "landlocked":         bool(country.get("landlocked", False)),
                "un_member":          bool(country.get("unMember", False)),
                "flag_emoji":         country.get("flag", ""),
            })
        except Exception as exc:
            logger.warning(f"[TRANSFORM] Skipped a record due to error: {exc}")

    if not records:
        logger.warning("[TRANSFORM] No records produced — returning empty DataFrame.")
        return pd.DataFrame(columns=[
            "country_name", "official_name", "capital", "subregion",
            "population", "area_km2", "population_density", "languages",
            "currencies", "timezones", "landlocked", "un_member", "flag_emoji",
        ])

    df = pd.DataFrame(records).sort_values("population", ascending=False).reset_index(drop=True)
    logger.info(f"[TRANSFORM] Produced {len(df)} clean records with {len(df.columns)} columns.")
    return df


def validate(df: pd.DataFrame) -> bool:
    """
    Run data-quality checks on the transformed DataFrame.

    Returns:
        True if all checks pass, False otherwise.
    """
    logger.info("[VALIDATE] Running data quality checks...")
    passed = True

    def check(label: str, result: bool) -> bool:
        icon = "✅" if result else "❌"
        logger.info(f"  {icon} {label}")
        return result

    # Guard 1: must have rows
    if not check("Non-empty dataset", len(df) > 0):
        return False

    # Guard 2: required columns must exist before we try to access them
    required = {"country_name", "population", "area_km2"}
    if not check("Required columns present", required.issubset(df.columns)):
        return False

    # Column-level checks (safe now that we know columns exist)
    if not check("No null country names",          df["country_name"].notna().all()):
        passed = False
    if not check("Population values non-negative", (df["population"] >= 0).all()):
        passed = False
    if not check("Area values non-negative",       (df["area_km2"] >= 0).all()):
        passed = False

    return passed
