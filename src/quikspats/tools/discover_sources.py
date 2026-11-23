from typing import Any
import yaml

from strands import tool

from quikspats.config import DATA_SOURCES_DIR

@tool
def discover_data_sources() -> dict[str, dict[str, Any]]:
    """
    Lists data sources (YAML) and metadata, including:
        - File path
        - Description
        - Parameters
        - URL template
        - HTTP method
        - Response format
        - Target table
    """
    sources: dict[str, dict[str, Any]] = {}

    files = [
        path
        for path in DATA_SOURCES_DIR.rglob("*")
        if path.is_file() and path.suffix.lower() in {".yml", ".yaml"}
    ]
    if not files:
        print("here")
        raise RuntimeError(f"No YAML files found in {DATA_SOURCES_DIR}")

    for fp in files:
        try:
            with fp.open("r", encoding="utf-8") as f:
                data: dict[str, Any] = yaml.safe_load(f)
                sources[fp.stem] = {
                    "file_path": fp.as_posix(),
                    "description": data.get("description", "No description provided."),
                    "parameters": data.get("parameters", {}),
                    "url_template": data.get("url_template", ""),
                    "method": data.get("method", "GET"),
                    "response_format": data.get("response_format", ""),
                    "target_table": data.get("target_table", ""),
                }
        except (OSError, yaml.YAMLError) as e:
            raise RuntimeError(f"Unable to read source configuration {fp}") from e
        except Exception as e:
            raise RuntimeError(f"Unexpected error while processing {fp}: {e}") from e

    return sources
    