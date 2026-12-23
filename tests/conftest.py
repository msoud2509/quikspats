import copy
import importlib
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml

SAMPLE_CONFIG: dict[str, Any] = {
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

WriteConfig = Callable[[dict[str, Any]], Path]


@pytest.fixture
def sample_config() -> dict[str, Any]:
    """A fresh, mutable copy of SAMPLE_CONFIG."""
    return copy.deepcopy(SAMPLE_CONFIG)


@pytest.fixture
def sample_params() -> dict[str, Any]:
    """Params satisfying SAMPLE_CONFIG's required parameters."""
    return {"season": 2023}


@pytest.fixture
def data_sources_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Temp data_sources dir containing nested/sample.yml, patched into every module that uses it."""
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
def write_config(data_sources_dir: Path) -> WriteConfig:
    """Write (or overwrite) a source config, named after its `name` key, into data_sources_dir."""

    def _write(config: dict[str, Any]) -> Path:
        path = data_sources_dir / "nested" / f"{config['name']}.yml"
        path.write_text(yaml.safe_dump(config))
        return path

    return _write


@pytest.fixture
def output_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Temp data output dir patched into every module that writes data."""
    d = tmp_path / "data"
    for mod in ("quikspats.tools.fetch_data", "quikspats.tools.transform_data"):
        # import_module (not string paths): the tools package shadows module names
        monkeypatch.setattr(importlib.import_module(mod), "OUTPUT_DATA_DIR", d)
    return d


@pytest.fixture
def raw_json_file(output_dir: Path) -> Path:
    """SAMPLE_RAW written where fetch_data would put it for sample_params."""
    p = output_dir / "raw" / "sample_2023.json"
    p.parent.mkdir(parents=True)
    p.write_text(json.dumps(SAMPLE_RAW))
    return p
