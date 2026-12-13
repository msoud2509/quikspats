from quikspats.tools.profile_data import profile_data


def test_profile_returns_schema(raw_json_file):
    rows = profile_data(str(raw_json_file))
    assert rows[0][0] == "items"
    assert "STRUCT" in rows[0][1]
