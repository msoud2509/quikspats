import json

import pytest
import yaml

from quikspats.tools.transform_data import transform_data

QUERY = "SELECT UNNEST(items).id AS id FROM raw"


def _write_raw(output_dir, name="sample_2023"):
    raw = output_dir / "raw"
    raw.mkdir(parents=True)
    (raw / f"{name}.json").write_text(json.dumps({"items": [{"id": 1}, {"id": 2}]}))


def test_transform_writes_csv(data_sources_dir, output_dir):
    _write_raw(output_dir)
    result = transform_data("sample", QUERY, {"season": 2023})

    out = output_dir / "transformed" / "sample_2023.csv"
    assert result["output_path"] == str(out)
    assert out.read_text().split() == ["id", "1", "2"]


def test_transform_unsupported_output(data_sources_dir, output_dir):
    p = data_sources_dir / "nested" / "sample.yml"
    cfg = yaml.safe_load(p.read_text())
    cfg["output"]["transformed_output_type"] = "parquet"
    p.write_text(yaml.safe_dump(cfg))
    with pytest.raises(ValueError, match="Unsupported"):
        transform_data("sample", QUERY, {"season": 2023})


def test_transform_bad_sql(data_sources_dir, output_dir):
    _write_raw(output_dir)
    with pytest.raises(Exception):
        transform_data("sample", "SELECT nope FROM raw", {"season": 2023})
