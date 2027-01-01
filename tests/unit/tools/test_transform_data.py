import csv

import duckdb
import pytest

from quikspats.tools.transform_data import transform_data

QUERY = "SELECT UNNEST(items).id AS id FROM raw"

pytestmark = pytest.mark.usefixtures("data_sources_dir")


@pytest.mark.usefixtures("raw_json_file")
def test_transform_writes_csv(output_dir, sample_params):
    result = transform_data("sample", QUERY, sample_params)

    out = output_dir / "transformed" / "sample_2023.csv"
    assert result["output_path"] == str(out)
    assert out.read_text().splitlines() == ["id", "1", "2"]


@pytest.mark.usefixtures("raw_json_file")
@pytest.mark.parametrize(
    "suffix",
    [";", ";;", " ; \n\t;\r\n"],
    ids=["single", "multiple", "mixed-whitespace"],
)
def test_transform_strips_trailing_semicolons(output_dir, sample_params, suffix):
    transform_data("sample", QUERY + suffix, sample_params)

    out = output_dir / "transformed" / "sample_2023.csv"
    assert out.read_text().splitlines() == ["id", "1", "2"]


@pytest.mark.usefixtures("raw_json_file")
@pytest.mark.parametrize(
    ("query", "expected"),
    [(QUERY, 2), ("SELECT * FROM raw WHERE FALSE", 0)],
    ids=["expanded", "filtered-out"],
)
def test_transform_reports_rows_written(sample_params, query, expected):
    result = transform_data("sample", query, sample_params)

    with open(result["output_path"], newline="") as out:
        assert result["rows_written"] == len(list(csv.DictReader(out))) == expected


def test_transform_without_params_and_quoted_path(
    output_dir, raw_json_file, write_config, sample_config
):
    sample_config["output"]["file_name_template"] = "o'brien"
    write_config(sample_config)
    raw_json_file.rename(raw_json_file.with_name("o'brien.json"))

    transform_data("sample", QUERY)

    out = output_dir / "transformed" / "o'brien.csv"
    assert out.read_text().splitlines() == ["id", "1", "2"]


@pytest.mark.usefixtures("output_dir")
def test_transform_unsupported_output(write_config, sample_config, sample_params):
    sample_config["output"]["transformed_output_type"] = "parquet"
    write_config(sample_config)
    with pytest.raises(ValueError, match="Unsupported output format.*parquet"):
        transform_data("sample", QUERY, sample_params)


@pytest.mark.usefixtures("raw_json_file")
def test_transform_bad_sql(sample_params):
    with pytest.raises(duckdb.BinderException):
        transform_data("sample", "SELECT nope FROM raw", sample_params)


@pytest.mark.usefixtures("output_dir")
def test_transform_missing_raw_file(sample_params):
    with pytest.raises(duckdb.IOException):
        transform_data("sample", QUERY, sample_params)
