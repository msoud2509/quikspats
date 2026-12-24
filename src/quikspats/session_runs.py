import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from quikspats.config import SESSION_RUNS_DIR


@dataclass
class RunContext:
    run_id: str
    run_dir: Path


def create_run() -> RunContext:
    SESSION_RUNS_DIR.mkdir(
        parents=True, exist_ok=True
    )  # create folder if it doesn't exist
    while True:  # need unique uuid
        run_id = f"{datetime.now():%Y-%m-%d_%H-%M-%S}_{uuid.uuid4().hex[:6]}"
        run_dir = SESSION_RUNS_DIR / run_id
        try:
            run_dir.mkdir()
            break
        except FileExistsError:
            continue

    return RunContext(run_id=run_id, run_dir=run_dir)
