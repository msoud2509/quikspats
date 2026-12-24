"""
End-to-end scenarios: full agent runs against a real LLM.

Run with: uv run pytest -m e2e   (requires OPENAI_API_KEY)
"""

PIPELINE = ["discover_data_sources", "fetch_data", "profile_data", "transform_data"]


def _first_indexes(names: list[str], wanted: list[str]) -> list[int]:
    return [names.index(n) for n in wanted]


def test_mlb_games_happy_path(run_agent, fake_http, e2e_output_dir):
    run = run_agent("give me mlb games in 2025")

    assert not run.tool_errors
    # full pipeline ran, in order
    idx = _first_indexes(run.tool_names, PIPELINE)
    assert idx == sorted(idx)

    # fetched the right source with the right params
    (fetch,) = run.calls_to("fetch_data")
    assert fetch["input"]["source"] == "mlb_games"
    assert int(fetch["input"]["params"]["season"]) == 2025
    assert "season=2025" in fake_http[0]

    # transformed output exists
    assert list((e2e_output_dir / "transformed").glob("mlb_games_2025.csv"))
    assert run.output


def test_unavailable_data_source(run_agent, fake_http):
    run = run_agent("give me NBA games in 2025")

    assert "fetch_data" not in run.tool_names
    assert fake_http == []
    assert "not available" in run.output.lower()


def test_irrelevant_question(run_agent, fake_http):
    run = run_agent("what's a good recipe for banana bread?")

    assert "fetch_data" not in run.tool_names
    assert "transform_data" not in run.tool_names
    assert fake_http == []
