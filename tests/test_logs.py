import logging
from types import SimpleNamespace

import pytest

from quikspats import logs


def _event(status="error", text="boom", exc=None):
    return SimpleNamespace(
        result={"status": status, "content": [{"text": text}]},
        tool_use={"name": "my_tool"},
        exception=exc,
    )


def test_logs_errors(caplog):
    with caplog.at_level(logging.ERROR, logger=logs.logger.name):
        logs.log_tool_call_errors(_event())
    assert "my_tool" in caplog.text and "boom" in caplog.text


def test_ignores_success(caplog):
    with caplog.at_level(logging.DEBUG, logger=logs.logger.name):
        logs.log_tool_call_errors(_event(status="success"))
    assert caplog.text == ""


def test_hooks_registered():
    assert logs.log_tool_call_errors in logs.LOGGING_HOOKS


@pytest.fixture
def clean_loggers():
    loggers = [logging.getLogger(n) for n in logs._CAPTURED_PACKAGES]
    before = [(l, list(l.handlers), l.level) for l in loggers]
    yield loggers
    for l, handlers, level in before:
        l.handlers = handlers
        l.setLevel(level)


def test_setup_logging_writes_run_log(tmp_path, clean_loggers):
    logs.setup_logging(tmp_path, "WARNING")
    logging.getLogger("quikspats.test").debug("debug-message")
    for h in logging.getLogger("quikspats").handlers:
        h.flush()
    content = (tmp_path / "run.log").read_text()
    assert "debug-message" in content  # file handler captures DEBUG
    for l in clean_loggers:
        assert len(l.handlers) >= 2
