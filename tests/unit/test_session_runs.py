import re
import uuid
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from quikspats import session_runs

RUN_ID_PATTERN = r"\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}_[0-9a-f]{6}"


@pytest.fixture
def runs_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    d = tmp_path / "runs"
    monkeypatch.setattr(session_runs, "SESSION_RUNS_DIR", d)
    return d


def test_create_run_makes_unique_dirs(runs_dir):
    a = session_runs.create_run()
    b = session_runs.create_run()

    assert a.run_dir.is_dir()
    assert b.run_dir.is_dir()
    assert a.run_id != b.run_id
    assert a.run_dir == runs_dir / a.run_id
    assert re.fullmatch(RUN_ID_PATTERN, a.run_id)


def test_create_run_retries_on_collision(runs_dir, monkeypatch):
    fixed_now = datetime(2026, 1, 2, 3, 4, 5)
    monkeypatch.setattr(
        session_runs, "datetime", SimpleNamespace(now=lambda: fixed_now)
    )
    # patch the module reference (not uuid.uuid4 itself) so other code isn't affected
    uuids = iter(
        [
            uuid.UUID("aaaaaa00-0000-0000-0000-000000000000"),
            uuid.UUID("bbbbbb00-0000-0000-0000-000000000000"),
        ]
    )
    monkeypatch.setattr(
        session_runs, "uuid", SimpleNamespace(uuid4=lambda: next(uuids))
    )
    (runs_dir / "2026-01-02_03-04-05_aaaaaa").mkdir(parents=True)

    run = session_runs.create_run()

    assert run.run_id == "2026-01-02_03-04-05_bbbbbb"
    assert run.run_dir.is_dir()
