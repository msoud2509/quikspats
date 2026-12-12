import yaml
from pathlib import Path
from typing import Any

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_SOURCES_DIR = PROJECT_DIR / "data_sources"
if not DATA_SOURCES_DIR.exists():
    raise RuntimeError(f"Data sources directory {DATA_SOURCES_DIR} does not exist.")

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

OUTPUT_DATA_DIR = PROJECT_DIR / "data"

def get_raw_file_path(src_config: dict, params: dict[str, Any]) -> Path:
    file_name = src_config["output"]["file_name_template"].format(**params)
    return OUTPUT_DATA_DIR / "raw" / file_name

SESSION_RUNS_DIR = PROJECT_DIR / "runs"

LOG_LEVEL = "INFO"
