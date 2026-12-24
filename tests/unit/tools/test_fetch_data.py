import importlib
import json
from unittest.mock import MagicMock

import pytest
import requests

# quikspats.tools re-exports the `fetch_data` tool, shadowing the module name
fd = importlib.import_module("quikspats.tools.fetch_data")
fetch_data = fd.fetch_data


@pytest.fixture
def mock_request(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Patch requests.request; the returned mock's return_value is the fake Response."""
    mock = MagicMock(return_value=MagicMock(spec=requests.Response))
    monkeypatch.setattr(fd.requests, "request", mock)
    return mock


@pytest.fixture
def fake_submit(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Patch _submit_request to skip the network and return a fixed payload."""
    mock = MagicMock(return_value={"data": [1]})
    monkeypatch.setattr(fd, "_submit_request", mock)
    return mock


# --- _validate_params ---------------------------------------------------------


@pytest.mark.parametrize("params", [{"season": 2023}, {"season": 2023, "extra": 1}])
def test_validate_params_ok(sample_config, params):
    fd._validate_params(sample_config, params)


def test_validate_params_missing(sample_config):
    with pytest.raises(ValueError, match="Missing required parameters: season"):
        fd._validate_params(sample_config, {})


def test_validate_params_lists_missing_sorted(sample_config):
    sample_config["parameters"]["required"] = {"season": {}, "date": {}, "league": {}}
    with pytest.raises(
        ValueError, match="Missing required parameters: date, league, season"
    ):
        fd._validate_params(sample_config, {})


def test_validate_params_no_parameters_section(sample_config):
    del sample_config["parameters"]
    fd._validate_params(sample_config, {})


# --- _submit_request ----------------------------------------------------------


def test_submit_request_returns_json(mock_request):
    mock_request.return_value.json.return_value = {"ok": True}

    assert fd._submit_request("http://x", timeout=5) == {"ok": True}
    mock_request.assert_called_once_with("GET", "http://x", timeout=5)


def test_submit_request_has_default_timeout(mock_request):
    fd._submit_request("http://x")
    mock_request.assert_called_once_with(
        "GET", "http://x", timeout=fd.DEFAULT_REQUEST_TIMEOUT_SECONDS
    )


@pytest.mark.parametrize(
    ("attr", "error", "match"),
    [
        ("raise_for_status", requests.HTTPError("500"), "Request failed"),
        ("json", ValueError("bad"), "parse JSON"),
    ],
    ids=["http-error", "bad-json"],
)
def test_submit_request_response_errors(mock_request, attr, error, match):
    getattr(mock_request.return_value, attr).side_effect = error
    with pytest.raises(RuntimeError, match=match) as exc_info:
        fd._submit_request("http://x")
    assert exc_info.value.__cause__ is error


def test_submit_request_connection_error(mock_request):
    mock_request.side_effect = requests.ConnectionError("down")
    with pytest.raises(RuntimeError, match="Request failed: down"):
        fd._submit_request("http://x")


# --- _write_to_json_file ------------------------------------------------------


def test_write_to_json_file_creates_parents_and_overwrites(tmp_path):
    path = tmp_path / "new" / "dir" / "out.json"
    for data in ({"a": 1}, {"b": 2}):
        fd._write_to_json_file(path, data)
        assert json.loads(path.read_text()) == data


# --- fetch_data ---------------------------------------------------------------


@pytest.mark.usefixtures("data_sources_dir")
def test_fetch_data_end_to_end(output_dir, fake_submit, sample_params):
    path = fetch_data("sample", sample_params)

    fake_submit.assert_called_once_with(
        url="https://example.com/api?season=2023", method="GET"
    )
    assert path == output_dir / "raw" / "sample_2023.json"
    assert json.loads(path.read_text()) == {"data": [1]}


@pytest.mark.usefixtures("data_sources_dir", "output_dir")
def test_fetch_data_missing_params(fake_submit):
    with pytest.raises(ValueError, match="Missing required"):
        fetch_data("sample", {})
    fake_submit.assert_not_called()


def test_fetch_data_without_params(
    output_dir, fake_submit, write_config, sample_config
):
    del sample_config["parameters"]
    sample_config["source"]["url_template"] = "https://example.com/api"
    sample_config["output"]["file_name_template"] = "sample"
    write_config(sample_config)

    assert fetch_data("sample") == output_dir / "raw" / "sample.json"
    fake_submit.assert_called_once_with(url="https://example.com/api", method="GET")


@pytest.mark.usefixtures("output_dir")
@pytest.mark.parametrize(
    ("source_override", "expected"),
    [({"method": "POST"}, "POST"), ({}, "GET")],
    ids=["configured", "default"],
)
def test_fetch_data_request_method(
    fake_submit, write_config, sample_config, sample_params, source_override, expected
):
    del sample_config["source"]["method"]
    sample_config["source"] |= source_override
    write_config(sample_config)

    fetch_data("sample", sample_params)
    assert fake_submit.call_args.kwargs["method"] == expected


@pytest.mark.usefixtures("output_dir", "fake_submit")
def test_fetch_data_unsupported_format(write_config, sample_config, sample_params):
    sample_config["output"]["raw_output_type"] = "xml"
    write_config(sample_config)
    with pytest.raises(ValueError, match="Unsupported output format.*xml"):
        fetch_data("sample", sample_params)
