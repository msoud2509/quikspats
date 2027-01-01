from typing import Any

import duckdb
from strands import tool

from quikspats.data_sources import find_data_source_config, get_output_path


@tool
def transform_data(
    source: str, sql_query: str, params: dict[str, Any] | None = None
) -> dict[str, Any]:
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
        A dictionary with the output path and number of rows
          written to the transformed CSV file.
    """
    params = params or {}
    src_config = find_data_source_config(source)
    raw_file_path = get_output_path(source, src_config, params, "raw")

    output_format = src_config["output"]["transformed_output_type"].lower()
    if output_format != "csv":
        raise ValueError(
            f"Unsupported output format (only CSV currently supported): {output_format}"
        )

    output_path = get_output_path(source, src_config, params, "transformed")
    output_path.parent.mkdir(
        parents=True, exist_ok=True
    )  # create parent dirs if don't already exist

    # trailing semicolons/whitespace are a syntax error inside COPY (...)
    sql_query = sql_query.rstrip("; \n\t\r")

    with duckdb.connect() as conn:
        conn.read_json(str(raw_file_path)).create_view("raw")
        # COPY returns the number of rows written after the query's transformations.
        row_count = conn.execute(
            f"COPY ({sql_query}) TO ? (FORMAT CSV, HEADER TRUE)", [str(output_path)]
        ).fetchone()[0]

    return {"output_path": str(output_path), "rows_written": row_count}
