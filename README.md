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

### Run tests
```shell
# run tests
uv run pytest

# run tests and get test coverage report
uv run pytest --cov=quikspats --cov-report=term-missing
```
