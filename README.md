# Quikspats
Retrieve sports data quickly, and in the exact format you need.


## Usage
This project uses the `uv` build system. To install python dependencies (including the `dev` group used for tests), run:
```shell
uv sync
```

Run the agent application with the following command (modify `USER_PROMPT` in [`agent.py`](src/quikspats/agent.py#L46) to change the query):
```shell
uv run python src/quikspats/agent.py
```

## Run tests
### Unit Tests
```shell
# run tests
uv run pytest

# run tests and get test coverage report
uv run pytest --cov=quikspats --cov-report=term-missing
```

### End-to-End Testing
E2E tests run the real agent against a real LLM and assert on which tools it calls
and its final output (only the data-source HTTP request is stubbed). They are
excluded from the default `pytest` run, need `OPENAI_API_KEY` (set in `.env`), and
are skipped if it's missing. Optionally set `E2E_MODEL` to override the model.
```shell
uv run pytest -m e2e
```

## Linting & Formatting
To check for errors/warnings (make no edits):
```shell
uv run ruff check
uv run ruff format --check
```

To make lint/formatting edits (note that this may not fix all issues, may need to edit some manually)
```shell
uv run ruff format
uv run ruff check --fix
```
