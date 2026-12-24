import json
from pathlib import Path
from typing import Any

import requests
from strands import tool

from quikspats.data_sources import find_data_source_config, get_output_path

DEFAULT_REQUEST_TIMEOUT_SECONDS = 30


def _validate_params(source_config: dict[str, Any], params: dict[str, Any]) -> None:
    required_params = source_config.get("parameters", {}).get("required", {})
    missing = required_params.keys() - params.keys()
    if missing:
        raise ValueError(f"Missing required parameters: {', '.join(sorted(missing))}")


def _submit_request(
    url: str,
    method: str = "GET",
    timeout: float = DEFAULT_REQUEST_TIMEOUT_SECONDS,
    **kwargs: Any,
) -> dict:
    try:
        response = requests.request(method, url, timeout=timeout, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        raise RuntimeError(f"Request failed: {e}") from e
    except ValueError as e:
        raise RuntimeError(f"Failed to parse JSON response: {e}") from e


def _write_to_json_file(output_path: Path, data: dict[str, Any]) -> None:
    output_path.parent.mkdir(
        parents=True, exist_ok=True
    )  # create parent dirs if don't already exist

    with output_path.open(
        "w", encoding="utf-8"
    ) as f:  # truncates file if it already exists
        json.dump(data, f, indent=2)


@tool
def fetch_data(source: str, params: dict[str, Any] | None = None) -> Path:
    """
    Fetch a configured data source with the given params.

    Returns:
        Path to the output JSON file containing the fetched data.
    """
    params = params or {}
    src_config = find_data_source_config(source)
    _validate_params(src_config, params)

    request_config = src_config["source"]
    response = _submit_request(
        url=request_config["url_template"].format(**params),
        method=request_config.get("method", "GET"),
    )

    output_format = src_config["output"]["raw_output_type"].lower()
    if output_format != "json":
        raise ValueError(
            "Unsupported output format (only JSON currently supported): "
            f"{output_format}"
        )

    output_path = get_output_path(source, src_config, params, "raw")
    _write_to_json_file(output_path, response)

    return output_path
