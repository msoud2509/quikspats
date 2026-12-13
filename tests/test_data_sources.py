import pytest

from quikspats.data_sources import find_data_source_config


def test_finds_config_in_nested_dir(data_sources_dir):
    cfg = find_data_source_config("sample")
    assert cfg["name"] == "sample"
    assert cfg["output"]["raw_output_type"] == "json"


def test_missing_source_raises(data_sources_dir):
    with pytest.raises(ValueError, match="not found"):
        find_data_source_config("nope")


def test_invalid_yaml_raises_runtime_error(data_sources_dir):
    (data_sources_dir / "bad.yml").write_text("a: [unclosed")
    with pytest.raises(RuntimeError, match="Unable to read"):
        find_data_source_config("bad")


def test_non_dict_yaml_raises(data_sources_dir):
    (data_sources_dir / "lst.yaml").write_text("- 1\n- 2\n")
    with pytest.raises(ValueError, match="not a valid dictionary"):
        find_data_source_config("lst")


def test_ignores_non_yaml_files(data_sources_dir):
    (data_sources_dir / "other.txt").write_text("name: x")
    with pytest.raises(ValueError):
        find_data_source_config("other")
