import logging
from pathlib import Path

from strands.hooks import AfterToolCallEvent

from quikspats.config import DEFAULT_FILE_LOG_LEVEL

logger = logging.getLogger(__name__)


# logging hooks to log errors from tool calls to the run.log file
def log_tool_call_errors(event: AfterToolCallEvent):
    if event.result["status"] == "error":
        logger.error(
            "tool_name=<%s> | %s",
            event.tool_use["name"],
            event.result["content"][0]["text"],
            exc_info=event.exception,  # adds the traceback
        )


LOGGING_HOOKS = [log_tool_call_errors]

# set up logging for both terminal and file output
_CAPTURED_PACKAGES = (
    "strands",
    "quikspats",
)  # packages whose messages we want to capture for logging


def _attach_handler(handler: logging.Handler) -> None:
    """Attach provided handler to all loggers in captured packages."""
    for name in _CAPTURED_PACKAGES:
        package_logger = logging.getLogger(name)
        package_logger.setLevel(logging.DEBUG)  # filtering done in handlers
        package_logger.addHandler(handler)


def _setup_file_logging(run_dir: Path) -> None:
    """Write Strands log records to run.log inside the run folder."""
    handler = logging.FileHandler(run_dir / "run.log", encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s | %(message)s")
    )
    handler.setLevel(DEFAULT_FILE_LOG_LEVEL)
    _attach_handler(handler)


def _setup_terminal_logging(terminal_output_lvl: str) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(levelname)s %(name)s | %(message)s"))
    handler.setLevel(terminal_output_lvl)
    _attach_handler(handler)


def setup_logging(run_dir: Path, terminal_output_lvl: str) -> None:
    """
    Sets up 2 logging handlers:
    1. A file handler that writes to run.log in the run directory.
    2. A terminal handler that writes to stdout with the specified level.
    """
    _setup_terminal_logging(terminal_output_lvl)
    _setup_file_logging(run_dir)
