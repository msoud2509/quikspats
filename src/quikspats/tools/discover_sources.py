from typing import Any
import yaml

from strands import tool

from quikspats.config import DATA_SOURCES_DIR

@tool
def discover_data_sources() -> dict[str, dict[str, Any]]:
    """
    Lists data sources (YAML) and metadata, including:
        - Description
        - Parameters
    """
    sources: dict[str, dict[str, Any]] = {}

    files = [
        path
        for path in DATA_SOURCES_DIR.rglob("*")
        if path.is_file() and path.suffix.lower() in {".yml", ".yaml"}
    ]
    if not files:
        raise RuntimeError(f"No YAML files found in {DATA_SOURCES_DIR}")

    for fp in files:
        try:
            with fp.open("r", encoding="utf-8") as f:
                data: dict[str, Any] = yaml.safe_load(f)
                sources[fp.stem] = {
                    "description": data.get("description", "No description provided."),
                    "parameters": data.get("parameters", {})
                }
        except (OSError, yaml.YAMLError) as e:
            raise RuntimeError(f"Unable to read source configuration {fp}") from e
        except Exception as e:
            raise RuntimeError(f"Unexpected error while processing {fp}: {e}") from e

    return sources
    