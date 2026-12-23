import pytest
from strands.models.openai import OpenAIModel

from quikspats import agent, tools


def test_fetch_tools_finds_all_tools():
    names = {t.tool_name for t in agent._fetch_tools()}
    assert names == set(tools.__all__)


def test_create_model_openai(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    model = agent._create_model(model_id="gpt-test")

    assert isinstance(model, OpenAIModel)
    assert model.get_config()["model_id"] == "gpt-test"


def test_create_model_unsupported():
    with pytest.raises(ValueError, match="Unsupported model type: other"):
        agent._create_model(provider="other")


@pytest.mark.parametrize(
    ("argv", "expected"),
    [([], False), (["-d"], True), (["--debug"], True)],
)
def test_parse_args_debug_flag(monkeypatch, argv, expected):
    monkeypatch.setattr("sys.argv", ["agent", *argv])
    assert agent._parse_args().debug is expected
