import re

from quikspats import session_runs


def test_create_run_makes_unique_dirs(tmp_path, monkeypatch):
    runs = tmp_path / "runs"
    monkeypatch.setattr(session_runs, "SESSION_RUNS_DIR", runs)

    a = session_runs.create_run()
    b = session_runs.create_run()

    assert a.run_dir.is_dir() and b.run_dir.is_dir()
    assert a.run_id != b.run_id
    assert a.run_dir.parent == runs
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}_[0-9a-f]{6}", a.run_id)
