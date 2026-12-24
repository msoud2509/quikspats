from dotenv import load_dotenv

load_dotenv()

import argparse
import os

from strands import Agent
from strands.handlers.callback_handler import PrintingCallbackHandler
from strands.models.openai import Model, OpenAIModel
from strands.tools.decorator import DecoratedFunctionTool

import quikspats.tools as quikspats_tools
from quikspats.logs import LOGGING_HOOKS, setup_logging
from quikspats.prompts import SYSTEM_PROMPT
from quikspats.session_runs import create_run


def _fetch_tools() -> list[DecoratedFunctionTool]:
    tools = [
        obj
        for obj in vars(quikspats_tools).values()
        if isinstance(obj, DecoratedFunctionTool)
    ]
    return tools


def _create_model(provider: str = "openai", model_id: str = "gpt-4o") -> Model:
    if provider == "openai":
        return OpenAIModel(
            model_id=model_id, client_args={"api_key": os.getenv("OPENAI_API_KEY")}
        )
    raise ValueError(f"Unsupported model type: {provider}")


def _create_agent(
    model: Model, tools: list[DecoratedFunctionTool], args: argparse.Namespace
) -> Agent:
    return Agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        hooks=LOGGING_HOOKS,
        callback_handler=PrintingCallbackHandler() if args.debug else None,
    )


def _parse_args() -> argparse.Namespace:
    args = argparse.ArgumentParser(description="Run the Quikspats data agent.")
    args.add_argument(
        "-d", "--debug", action="store_true", help="show tool calls and debug logs"
    )
    return args.parse_args()


USER_PROMPT = """
give me mlb games in 2025
"""

if __name__ == "__main__":
    run_ctx = create_run()
    args = _parse_args()
    setup_logging(run_ctx.run_dir, "DEBUG" if args.debug else "WARNING")

    model = _create_model()
    tools_lst = _fetch_tools()
    agent = _create_agent(model, tools=tools_lst, args=args)
    result = agent(USER_PROMPT)

    if args.debug:
        print()
    else:
        print(str(result).strip())
