import yaml
import requests
from typing import Any
from pathlib import Path

from strands import tool

DATA_SOURCES_DIR = Path(__file__).resolve().parents[3] / "data_sources"

def _find_source(source: str) -> dict[str, Any]:
    for fp in DATA_SOURCES_DIR.rglob("*"):
        if fp.suffix.lower() not in {".yml", ".yaml"}:
            continue

        try:
            with open(fp, "r", encoding="utf-8") as f:
                if fp.stem == source:
                    data = yaml.safe_load(f)
                    return data
        except Exception as e:
            print(f"Error reading {fp}: {e}")
    
    raise ValueError(f"Source '{source}' not found in {DATA_SOURCES_DIR}.")




def _submit_request(url: str, method: str = "GET", **kwargs) -> dict:
    try:
        response = requests.request(method, url, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        raise RuntimeError(f"Request failed: {e}") from e

@tool
def fetch_data(source: str, params: dict[str, Any] = {}) -> dict:
    """Fetch a configured data source with the given params."""
    src_config = _find_source(source)
    url_template = src_config["url_template"]

    required_params = src_config.get("parameters", {}).get("required", {})
    missing = required_params.keys() - params.keys()
    if missing:
        raise ValueError(f"Missing required parameters: {', '.join(missing)}")

    url = url_template.format(**params)