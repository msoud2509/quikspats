import pytest

from quikspats.data_sources import find_data_source_config, get_output_path


def test_finds_config_in_nested_dir(data_sources_dir):
    cfg = find_data_source_config("sample")
    assert cfg["name"] == "sample"
    assert cfg["output"]["raw_output_type"] == "json"


@pytest.mark.parametrize("suffix", [".yml", ".yaml", ".YML"])
def test_accepts_yaml_suffixes(data_sources_dir, suffix):
    (data_sources_dir / f"other{suffix}").write_text("name: other\n")
    assert find_data_source_config("other") == {"name": "other"}


def test_missing_source_raises(data_sources_dir):
    with pytest.raises(ValueError, match="not found"):
        find_data_source_config("nope")


def test_invalid_yaml_raises_runtime_error(data_sources_dir):
    (data_sources_dir / "bad.yml").write_text("a: [unclosed")
    with pytest.raises(RuntimeError, match="Unable to read"):
        find_data_source_config("bad")


@pytest.mark.parametrize(
    "content", ["- 1\n- 2\n", "", "just a string"], ids=["list", "empty", "scalar"]
)
def test_non_dict_yaml_raises(data_sources_dir, content):
    (data_sources_dir / "notdict.yaml").write_text(content)
    with pytest.raises(TypeError, match="not a valid dictionary"):
        find_data_source_config("notdict")


def test_ignores_non_yaml_files(data_sources_dir):
    (data_sources_dir / "other.txt").write_text("name: x")
    with pytest.raises(ValueError, match="not found"):
        find_data_source_config("other")


@pytest.mark.parametrize(
    "template",
    ["sample_{season}", "sample_{season}.json"],
    ids=["bare", "with-extension"],
)
@pytest.mark.parametrize(
    ("stage", "extension"), [("raw", "json"), ("transformed", "csv")]
)
def test_get_output_path(
    output_dir, sample_config, sample_params, template, stage, extension
):
    sample_config["output"]["file_name_template"] = template
    path = get_output_path("sample", sample_config, sample_params, stage)
    assert path == output_dir / stage / f"sample_2023.{extension}"


def test_get_output_path_lowercases_format(output_dir, sample_config, sample_params):
    sample_config["output"]["raw_output_type"] = "JSON"
    path = get_output_path("sample", sample_config, sample_params, "raw")
    assert path == output_dir / "raw" / "sample_2023.json"


def test_get_output_path_defaults_to_source_name(output_dir, sample_config):
    del sample_config["output"]["file_name_template"]
    assert (
        get_output_path("sample", sample_config, {}, "raw")
        == output_dir / "raw" / "sample.json"
    )
