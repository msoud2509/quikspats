import importlib
import json
from pathlib import Path

import pytest
import yaml

SAMPLE_CONFIG = {
    "name": "sample",
    "description": "Sample source.",
    "source": {
        "url_template": "https://example.com/api?season={season}",
        "method": "GET",
        "format": "json",
    },
    "parameters": {"required": {"season": {"type": "integer"}}},
    "output": {
        "file_name_template": "sample_{season}",
        "raw_output_type": "json",
        "transformed_output_type": "csv",
    },
}

SAMPLE_RAW = {"items": [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}]}


@pytest.fixture
def sample_config() -> dict:
    return json.loads(json.dumps(SAMPLE_CONFIG))  # deep copy


@pytest.fixture
def data_sources_dir(tmp_path, monkeypatch) -> Path:
    """Temp data_sources dir containing sample.yml, patched into every module that uses it."""
    d = tmp_path / "data_sources"
    (d / "nested").mkdir(parents=True)
    (d / "nested" / "sample.yml").write_text(yaml.safe_dump(SAMPLE_CONFIG))
    for mod in (
        "quikspats.config",
        "quikspats.data_sources",
        "quikspats.tools.discover_sources",
    ):
        monkeypatch.setattr(importlib.import_module(mod), "DATA_SOURCES_DIR", d)
    return d


@pytest.fixture
def output_dir(tmp_path, monkeypatch) -> Path:
    """Temp data output dir patched into every module that writes data."""
    d = tmp_path / "data"
    for mod in ("quikspats.tools.fetch_data", "quikspats.tools.transform_data"):
        # import_module (not string paths): the tools package shadows module names
        monkeypatch.setattr(importlib.import_module(mod), "OUTPUT_DATA_DIR", d)
    return d


@pytest.fixture
def raw_json_file(tmp_path) -> Path:
    p = tmp_path / "raw.json"
    p.write_text(json.dumps(SAMPLE_RAW))
    return p
