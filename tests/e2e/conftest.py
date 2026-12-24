"""
Fixtures for end-to-end tests.

E2E tests run the real agent against a real LLM (requires OPENAI_API_KEY) and
assert on the tools it chose to call and its final output. Only the outbound
data-source HTTP request is stubbed, so runs are deterministic apart from the LLM.
Output files are written to a temp dir instead of the project's `data/` dir.
"""

import os
from argparse import Namespace
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest
from dotenv import load_dotenv

load_dotenv()

# Minimal payload shaped like the MLB schedule API response.
FAKE_MLB_SCHEDULE = {
    "dates": [
        {
            "date": "2025-03-27",
            "games": [
                {
                    "gamePk": 1001,
                    "gameDate": "2025-03-27T20:05:00Z",
                    "teams": {
                        "home": {"team": {"name": "New York Yankees"}},
                        "away": {"team": {"name": "Boston Red Sox"}},
                    },
                },
                {
                    "gamePk": 1002,
                    "gameDate": "2025-03-27T23:10:00Z",
                    "teams": {
                        "home": {"team": {"name": "Los Angeles Dodgers"}},
                        "away": {"team": {"name": "San Diego Padres"}},
                    },
                },
            ],
        }
    ]
}


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark everything under tests/e2e as e2e; skip when no API key is available."""
    skip = pytest.mark.skip(reason="OPENAI_API_KEY not set; skipping e2e tests")
    for item in items:
        if "e2e" not in Path(str(item.fspath)).parts:
            continue
        item.add_marker(pytest.mark.e2e)
        if not os.getenv("OPENAI_API_KEY"):
            item.add_marker(skip)


@dataclass
class AgentRun:
    """Outcome of one agent run."""

    output: str
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    tool_errors: list[str] = field(default_factory=list)

    @property
    def tool_names(self) -> list[str]:
        return [c["name"] for c in self.tool_calls]

    def calls_to(self, name: str) -> list[dict[str, Any]]:
        return [c for c in self.tool_calls if c["name"] == name]


RunAgent = Callable[[str], AgentRun]


@pytest.fixture
def fake_http(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Stub the data-source HTTP request; returns the list of URLs requested."""
    urls: list[str] = []

    def _fake_submit_request(url: str, *args: Any, **kwargs: Any) -> dict:
        urls.append(url)
        return FAKE_MLB_SCHEDULE

    monkeypatch.setattr(
        "quikspats.tools.fetch_data._submit_request", _fake_submit_request
    )
    return urls


@pytest.fixture
def e2e_output_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    d = tmp_path / "data"
    monkeypatch.setattr("quikspats.data_sources.OUTPUT_DATA_DIR", d)
    return d


@pytest.fixture
def run_agent(fake_http: list[str], e2e_output_dir: Path) -> RunAgent:
    """Run the real agent on a prompt and collect tool calls + final output."""
    # imported lazily: quikspats.agent calls load_dotenv() at import time
    from quikspats import agent as agent_module

    def _run(prompt: str) -> AgentRun:
        model = agent_module._create_model(model_id=os.getenv("E2E_MODEL", "gpt-4o"))
        agent = agent_module._create_agent(
            model, agent_module._fetch_tools(), Namespace(debug=False)
        )
        result = agent(prompt)

        calls: list[dict[str, Any]] = []
        errors: list[str] = []
        for message in agent.messages:
            for block in message["content"]:
                if "toolUse" in block:
                    calls.append(
                        {
                            "name": block["toolUse"]["name"],
                            "input": block["toolUse"]["input"],
                        }
                    )
                elif "toolResult" in block and block["toolResult"]["status"] == "error":
                    errors.append(block["toolResult"]["content"][0].get("text", ""))
        return AgentRun(str(result).strip(), calls, errors)

    return _run
