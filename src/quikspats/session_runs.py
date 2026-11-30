import uuid, logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from strands.session.file_session_manager import FileSessionManager

from quikspats.config import LOG_LEVEL, SESSION_RUNS_DIR

@dataclass
class RunContext:
    run_id: str
    run_dir: Path
    session_manager: FileSessionManager

def create_run() -> RunContext:
    SESSION_RUNS_DIR.mkdir(parents=True, exist_ok=True) # create folder if it doesn't exist
    while True: # need unique uuid
        run_id = f"{datetime.now():%Y-%m-%d_%H-%M-%S}_{uuid.uuid4().hex[:6]}"
        run_dir = SESSION_RUNS_DIR / run_id
        try:
            run_dir.mkdir()
            break
        except FileExistsError:
            continue

    handler = logging.FileHandler(run_dir / "run.log")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s | %(message)s"))
    logging.getLogger("strands").addHandler(handler)
    logging.getLogger("strands").setLevel(LOG_LEVEL)

    return RunContext(
        run_id=run_id,
        run_dir=run_dir,
        session_manager=FileSessionManager(session_id=run_id, storage_dir=(run_dir / "session"))
    )
