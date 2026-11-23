import json
from typing import Any

from strands import tool

@tool
def profile_data(file_path: str, max_records: int = 10) -> dict[str, Any]:
    """
    Profiles a JSON data file by returning the total number of records and a sample of the first few records.

    Returns:
        A dictionary containing:
            - total_records: Total number of records in the JSON file.
            - sample_records: A list of the first `max_records` records from the JSON file.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        raise RuntimeError(f"Unable to read or parse JSON file {file_path}") from e

    return {
        "total_records": len(data),
        "sample_records": data[:max_records]
    }
