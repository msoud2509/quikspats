import pytest
from strands.models.openai import OpenAIModel

from quikspats import agent


def test_fetch_tools_finds_all_tools():
    names = {t.tool_name for t in agent._fetch_tools()}
    assert names == {"discover_data_sources", "fetch_data", "profile_data", "transform_data"}


def test_create_model_openai(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    assert isinstance(agent._create_model(), OpenAIModel)


def test_create_model_unsupported():
    with pytest.raises(ValueError, match="Unsupported"):
        agent._create_model(provider="other")
