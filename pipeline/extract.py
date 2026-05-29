"""
pipeline/extract.py
-------------------
EXTRACT phase: pulls raw country data from the REST Countries public API.
"""

import requests
import logging

logger = logging.getLogger(__name__)


def extract_countries(url: str) -> list[dict]:
    """
    Fetch raw country records from the REST Countries API.

    Args:
        url: Full API endpoint (e.g. https://restcountries.com/v3.1/region/africa)

    Returns:
        List of raw country dictionaries as returned by the API.

    Raises:
        requests.HTTPError: On non-2xx responses.
        requests.ConnectionError: On network issues.
    """
    logger.info(f"[EXTRACT] Connecting to: {url}")
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    data = response.json()
    logger.info(f"[EXTRACT] Retrieved {len(data)} raw records.")
    return data
