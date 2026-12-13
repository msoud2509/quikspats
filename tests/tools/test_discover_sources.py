import pytest

from quikspats.tools.discover_sources import discover_data_sources


def test_discovers_sources(data_sources_dir):
    result = discover_data_sources()
    assert set(result) == {"sample"}
    entry = result["sample"]
    assert entry["file_path"].endswith("nested/sample.yml")
    assert entry["description"] == "Sample source."
    assert "season" in entry["parameters"]["required"]


def test_no_yaml_files_raises(data_sources_dir):
    for f in data_sources_dir.rglob("*.yml"):
        f.unlink()
    with pytest.raises(RuntimeError, match="No YAML files"):
        discover_data_sources()


def test_invalid_yaml_raises(data_sources_dir):
    (data_sources_dir / "bad.yml").write_text("a: [unclosed")
    with pytest.raises(RuntimeError, match="Unable to read"):
        discover_data_sources()
