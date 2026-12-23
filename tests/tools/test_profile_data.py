import duckdb
import pytest

from quikspats.tools.profile_data import profile_data


def test_profile_returns_schema(raw_json_file):
    (row,) = profile_data(str(raw_json_file))
    column_name, column_type, *_ = row

    assert column_name == "items"
    assert column_type.startswith("STRUCT(")
    assert column_type.endswith(")[]")


def test_profile_path_with_quote(tmp_path):
    path = tmp_path / "o'brien.json"
    path.write_text('{"id": 1}')
    assert profile_data(str(path))[0][0] == "id"


def test_profile_missing_file_raises(tmp_path):
    with pytest.raises(duckdb.IOException):
        profile_data(str(tmp_path / "missing.json"))
