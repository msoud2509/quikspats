import json
from unittest.mock import MagicMock

import pytest
import requests

import importlib

# quikspats.tools re-exports the `fetch_data` tool, shadowing the module name
fd = importlib.import_module("quikspats.tools.fetch_data")
fetch_data = fd.fetch_data


def test_validate_params_ok(sample_config):
    fd._validate_params(sample_config, {"season": 2023})


def test_validate_params_missing(sample_config):
    with pytest.raises(ValueError, match="season"):
        fd._validate_params(sample_config, {})


def test_submit_request_returns_json(monkeypatch):
    resp = MagicMock()
    resp.json.return_value = {"ok": True}
    monkeypatch.setattr(fd.requests, "request", lambda *a, **k: resp)
    assert fd._submit_request("http://x") == {"ok": True}


def test_submit_request_http_error(monkeypatch):
    resp = MagicMock()
    resp.raise_for_status.side_effect = requests.HTTPError("500")
    monkeypatch.setattr(fd.requests, "request", lambda *a, **k: resp)
    with pytest.raises(RuntimeError, match="Request failed"):
        fd._submit_request("http://x")


def test_submit_request_bad_json(monkeypatch):
    resp = MagicMock()
    resp.json.side_effect = ValueError("bad")
    monkeypatch.setattr(fd.requests, "request", lambda *a, **k: resp)
    with pytest.raises(RuntimeError, match="parse JSON"):
        fd._submit_request("http://x")


def test_write_to_json_file_adds_extension(output_dir):
    p = fd._write_to_json_file("out", {"a": 1})
    assert p == output_dir / "raw" / "out.json"
    assert json.loads(p.read_text()) == {"a": 1}


def test_write_to_json_file_keeps_extension(output_dir):
    assert fd._write_to_json_file("out.json", {}).name == "out.json"


def test_fetch_data_end_to_end(data_sources_dir, output_dir, monkeypatch):
    calls = []

    def fake_submit(url, **kw):
        calls.append(url)
        return {"data": [1]}

    monkeypatch.setattr(fd, "_submit_request", fake_submit)
    path = fetch_data("sample", {"season": 2023})

    assert calls == ["https://example.com/api?season=2023"]
    assert path == output_dir / "raw" / "sample_2023.json"
    assert json.loads(path.read_text()) == {"data": [1]}


def test_fetch_data_missing_params(data_sources_dir, output_dir):
    with pytest.raises(ValueError, match="Missing required"):
        fetch_data("sample", {})


def test_fetch_data_unsupported_format(data_sources_dir, output_dir, monkeypatch):
    import yaml

    cfg_path = data_sources_dir / "nested" / "sample.yml"
    cfg = yaml.safe_load(cfg_path.read_text())
    cfg["output"]["raw_output_type"] = "xml"
    cfg_path.write_text(yaml.safe_dump(cfg))
    monkeypatch.setattr(fd, "_submit_request", lambda *a, **k: {})
    with pytest.raises(ValueError, match="Unsupported"):
        fetch_data("sample", {"season": 1})
