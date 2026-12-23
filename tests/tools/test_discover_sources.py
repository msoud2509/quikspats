import pytest

from quikspats.tools.discover_sources import discover_data_sources


def test_discovers_sources(data_sources_dir):
    assert discover_data_sources() == {
        "sample": {
            "description": "Sample source.",
            "parameters": {"required": {"season": {"type": "integer"}}},
        }
    }


def test_discovers_multiple_sources_and_yaml_suffix(data_sources_dir):
    (data_sources_dir / "other.yaml").write_text("description: Other.\n")
    assert set(discover_data_sources()) == {"sample", "other"}


def test_missing_fields_get_defaults(data_sources_dir):
    (data_sources_dir / "bare.yml").write_text("name: bare\n")
    assert discover_data_sources()["bare"] == {
        "description": "No description provided.",
        "parameters": {},
    }


def test_ignores_non_yaml_files(data_sources_dir):
    (data_sources_dir / "notes.txt").write_text("description: nope\n")
    assert set(discover_data_sources()) == {"sample"}


def test_no_yaml_files_raises(data_sources_dir):
    for f in data_sources_dir.rglob("*.yml"):
        f.unlink()
    with pytest.raises(RuntimeError, match="No YAML files"):
        discover_data_sources()


def test_invalid_yaml_raises(data_sources_dir):
    (data_sources_dir / "bad.yml").write_text("a: [unclosed")
    with pytest.raises(RuntimeError, match="Unable to read"):
        discover_data_sources()


@pytest.mark.parametrize("content", ["- 1\n- 2\n", ""], ids=["list", "empty"])
def test_non_dict_yaml_raises(data_sources_dir, content):
    (data_sources_dir / "notdict.yml").write_text(content)
    with pytest.raises(ValueError, match="notdict.yml is not a valid dictionary"):
        discover_data_sources()
