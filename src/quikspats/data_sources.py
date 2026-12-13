from typing import Any
import yaml

from quikspats.config import DATA_SOURCES_DIR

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
            raise ValueError(f"Source configuration {fp} is not a valid dictionary.")

        return data

    raise ValueError(f"Source '{source}' not found in {DATA_SOURCES_DIR}.")
