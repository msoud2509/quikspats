from pathlib import Path
from typing import Any, Literal

import yaml

from quikspats.config import DATA_SOURCES_DIR, OUTPUT_DATA_DIR


def find_data_source_config(source: str) -> dict[str, Any]:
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
            raise TypeError(f"Source configuration {fp} is not a valid dictionary.")

        return data

    raise ValueError(f"Source '{source}' not found in {DATA_SOURCES_DIR}.")


def get_output_path(
    source: str,
    source_config: dict[str, Any],
    params: dict[str, Any],
    stage: Literal["raw", "transformed"],
) -> Path:
    """
    Build a source's output file path,
    whether or not its template includes the raw file extension.
    """
    output_config = source_config["output"]
    raw_format = output_config["raw_output_type"].lower()
    stage_format = output_config[f"{stage}_output_type"].lower()

    file_name = output_config.get("file_name_template", source).format(**params)
    file_name = file_name.removesuffix(f".{raw_format}")

    return OUTPUT_DATA_DIR / stage / f"{file_name}.{stage_format}"
