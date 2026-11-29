import yaml
import json
import requests
from typing import Any
from pathlib import Path

from strands import tool

from quikspats.config import DATA_SOURCES_DIR, OUTPUT_DATA_DIR

def _find_source(source: str) -> dict[str, Any]:
    for fp in DATA_SOURCES_DIR.rglob("*"):
        if fp.suffix.lower() not in {".yml", ".yaml"}:
            continue
        if fp.stem != source:
            continue

        try:
            with fp.open("r", encoding="utf-8") as file:
                data = yaml.safe_load(file)
        except (OSError, yaml.YAMLError) as e:
            raise RuntimeError(f"Unable to read source configuration {fp}") from e

        if not isinstance(data, dict):
            raise ValueError(f"Source configuration {fp} is not a valid dictionary.")

        return data

    raise ValueError(f"Source '{source}' not found in {DATA_SOURCES_DIR}.")

def _validate_params(source_config: dict[str, Any], params: dict[str, Any]) -> None:
    required_params = source_config.get("parameters", {}).get("required", {})
    missing = required_params.keys() - params.keys()
    if missing:
        raise ValueError(f"Missing required parameters: {', '.join(missing)}")

def _submit_request(url: str, method: str = "GET", **kwargs) -> dict:
    try:
        response = requests.request(method, url, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        raise RuntimeError(f"Request failed: {e}") from e
    except ValueError as e:
        raise RuntimeError(f"Failed to parse JSON response: {e}") from e

def _write_to_json_file(file_name: str, data: dict[str, Any]) -> Path:
    if not file_name.endswith(".json"):
        file_name += ".json"

    output_path = OUTPUT_DATA_DIR / file_name
    output_path.parent.mkdir(parents=True, exist_ok=True) # create parent dirs if don't already exist

    with output_path.open("w", encoding="utf-8") as f: # truncates file if it already exists
        json.dump(data, f, indent=2)

    return output_path

@tool
def fetch_data(source: str, params: dict[str, Any] = {}) -> Path:
    """
    Fetch a configured data source with the given params.

    Returns:
        Path to the output JSON file containing the fetched data.
    """
    src_config = _find_source(source)
    _validate_params(src_config, params)
    
    url_template = src_config["source"]["url_template"]
    response = _submit_request(url=url_template.format(**params))

    output_file = src_config["source"].get("target_table", f"{source}.json")
    output_path = _write_to_json_file(output_file, response)

    return output_path
