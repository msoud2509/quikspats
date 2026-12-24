import logging
from pathlib import Path
from types import SimpleNamespace

import pytest

from quikspats import logs


def _event(
    status: str = "error", text: str = "boom", exc: Exception | None = None
) -> SimpleNamespace:
    """Minimal stand-in for strands' AfterToolCallEvent."""
    return SimpleNamespace(
        result={"status": status, "content": [{"text": text}]},
        tool_use={"name": "my_tool"},
        exception=exc,
    )


@pytest.fixture
def clean_loggers():
    """
    Restore handlers/levels of captured package loggers,
     closing any handlers a test added.
    """
    loggers = [logging.getLogger(name) for name in logs._CAPTURED_PACKAGES]
    saved = [(lg, list(lg.handlers), lg.level) for lg in loggers]
    yield loggers
    for lg, handlers, level in saved:
        for handler in set(lg.handlers) - set(handlers):
            handler.close()
        lg.handlers = handlers
        lg.setLevel(level)


def test_logs_errors(caplog):
    with caplog.at_level(logging.ERROR, logger=logs.logger.name):
        logs.log_tool_call_errors(_event())

    (record,) = caplog.records
    assert record.levelno == logging.ERROR
    assert record.getMessage() == "tool_name=<my_tool> | boom"


def test_logs_error_with_traceback(caplog):
    exc = RuntimeError("kaboom")
    with caplog.at_level(logging.ERROR, logger=logs.logger.name):
        logs.log_tool_call_errors(_event(exc=exc))

    (record,) = caplog.records
    assert record.exc_info[1] is exc


def test_ignores_success(caplog):
    with caplog.at_level(logging.DEBUG, logger=logs.logger.name):
        logs.log_tool_call_errors(_event(status="success"))
    assert not caplog.records


def test_hooks_registered():
    assert logs.log_tool_call_errors in logs.LOGGING_HOOKS


def test_setup_logging_attaches_file_and_stream_handlers(tmp_path: Path, clean_loggers):
    logs.setup_logging(tmp_path, "WARNING")

    for lg in clean_loggers:
        assert lg.level == logging.DEBUG
        stream = [h for h in lg.handlers if type(h) is logging.StreamHandler]
        files = [h for h in lg.handlers if isinstance(h, logging.FileHandler)]
        assert [h.level for h in stream] == [logging.WARNING]
        assert [Path(h.baseFilename) for h in files] == [tmp_path / "run.log"]


def test_setup_logging_file_captures_debug(tmp_path: Path, clean_loggers):
    logs.setup_logging(tmp_path, "WARNING")
    logging.getLogger("quikspats.test").debug("debug-message")
    for h in logging.getLogger("quikspats").handlers:
        h.flush()

    assert "DEBUG quikspats.test | debug-message" in (tmp_path / "run.log").read_text()
