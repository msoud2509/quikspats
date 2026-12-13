from typing import Any
import duckdb

from strands import tool

from quikspats.config import OUTPUT_DATA_DIR
from quikspats.data_sources import find_data_source_config

@tool
def transform_data(source: str, sql_query: str, params: dict[str, Any] = {}) -> dict[str, Any]:
    """
    Transforms data in a JSON file using a provided SQL query.

    Example:
        SELECT g.gamePk, g.teams.home.team.name AS home_team
        FROM (SELECT UNNEST(dates) AS d FROM raw),
             UNNEST(d.games) AS t(g)
    
    Args:
        source: The name of the data source to transform.
        sql_query: The SQL query to apply to the data.
        params: A dictionary of parameters to use in the file name template.
    
    Returns:
        A dictionary with the output path and number of rows written to the transformed CSV file.
    """
    src_config = find_data_source_config(source)
    raw_file_name = src_config["output"].get("file_name_template", source).format(**params)
    raw_file_format = src_config["output"]["raw_output_type"].lower()

    raw_file_path = OUTPUT_DATA_DIR / "raw" / f"{raw_file_name}.{raw_file_format}"

    output_format = src_config["output"]["transformed_output_type"].lower()
    if output_format != "csv":
        raise ValueError(f"Unsupported output format (only CSV currently supported): {output_format}")
    
    output_path = OUTPUT_DATA_DIR / "transformed" / f"{raw_file_name}.{output_format}"
    output_path.parent.mkdir(parents=True, exist_ok=True)  # create parent dirs if don't already exist

    with duckdb.connect() as conn:
        conn.execute(f"CREATE VIEW raw AS SELECT * FROM read_json_auto('{raw_file_path}')")
        conn.execute(f"COPY ({sql_query}) TO '{output_path}' (FORMAT CSV, HEADER TRUE)")
        row_count = conn.execute("SELECT COUNT(*) FROM raw").fetchone()[0]

    return {
        "output_path": str(output_path),
        "rows_written": row_count
    }
