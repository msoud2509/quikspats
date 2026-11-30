import duckdb

from strands import tool

from quikspats.config import find_data_source_config, OUTPUT_DATA_DIR

@tool
def transform_data(source: str, sql_query: str):
    """
    Transforms data in a JSON file using a provided SQL query.
    
    Args:
        source: The name of the data source to transform.
        sql_query: The SQL query to apply to the data.
    Returns:
        On success: status, output_path, row_count, columns, preview
        On failure: status="error" and an error message
    """
    src_config = find_data_source_config(source)
    file_name = src_config["output"].get("file_name_template", source)
    output_format = src_config["output"]["transformed_output_type"].lower()
    if output_format != "csv":
        raise ValueError(f"Unsupported output format (only CSV currently supported): {output_format}")
    
    output_path = OUTPUT_DATA_DIR / "transformed" / file_name
    output_path.parent.mkdir(parents=True, exist_ok=True)  # create parent dirs if don't already exist

    try:
        conn = duckdb.connect()
        conn.execute(f"""
            COPY (
                {sql_query}
            ) TO '{output_path}' (FORMAT CSV, HEADER TRUE)
        """)
    except Exception as e:
        return {"status": "error", "message": f"Failed to connect to DuckDB: {e}"}
    finally:
        conn.close()
