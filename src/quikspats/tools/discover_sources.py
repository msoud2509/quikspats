from pathlib import Path
from typing import Any
import yaml

from strands import tool

DATA_SOURCES_DIR = Path(__file__).resolve().parents[3] / "data_sources"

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

    files = (
        path
        for path in DATA_SOURCES_DIR.rglob("*")
        if path.is_file() and path.suffix.lower() in {".yml", ".yaml"}
    )

    for file_path in files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data: dict[str, Any] = yaml.safe_load(f)
                sources[file_path.stem] = {
                    "file_path": file_path.as_posix(),
                    "description": data.get("description", "No description provided."),
                    "parameters": data.get("parameters", {}),
                    "url_template": data.get("url_template", ""),
                    "method": data.get("method", "GET"),
                    "response_format": data.get("response_format", ""),
                    "target_table": data.get("target_table", ""),
                }
        except Exception as e:
            print(f"Error reading {file_path}: {e}")

    return sources
    