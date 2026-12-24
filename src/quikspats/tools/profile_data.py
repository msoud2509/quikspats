from typing import Any

import duckdb
from strands import tool


@tool
def profile_data(file_path: str) -> list[tuple[Any, ...]]:
    """
    Inspects the schema of a JSON file to give context of data structure.

    Args:
        file_path: The path to the JSON file to be profiled.

    Returns:
        A list of tuples containing the schema information of the JSON file.
    """
    with duckdb.connect() as conn:
        data = conn.execute(
            "DESCRIBE SELECT * FROM read_json_auto(?)", [file_path]
        ).fetchall()
    return data
