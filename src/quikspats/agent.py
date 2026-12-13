from dotenv import load_dotenv
load_dotenv()

import argparse
import os

from strands import Agent
from strands.handlers.callback_handler import PrintingCallbackHandler
from strands.models.openai import Model, OpenAIModel
from strands.tools.decorator import DecoratedFunctionTool

import quikspats.tools as quikspats_tools
from quikspats.session_runs import create_run
from quikspats.logs import setup_logging, LOGGING_HOOKS

SYSTEM_PROMPT = """
You are a data retrieval agent that can fetch data from various sources based on the tools available to you.
Each tool corresponds to a specific data source and has its own parameters and requirements. 
Your task is to understand the user's request, determine which tool(s) to use, and provide the necessary parameters to fetch the requested data.
Based on user's request, below are steps to perform in order:
1. Discover all available data sources
2. Based on user input, determine which data source(s) to use fetch data with appropriate parameters, then call the tool to fetch the necessary data.
3. Once data has been fetched, profile the data to get an idea of the schema structure of the data.
4. Once you have a sense of the raw data, transform data with duckdb SQL, transforming the data into readable and usable format. Pass the same parameters that you used to fetch the data.
    - Query ONLY the view `raw`, and use ONLY column
   names and nesting shown in the profile_data output. Never invent new tables or fields.
5. Finally, provide the user with a non-technical summary of the data retrieved and transformed.

ALWAYS check for below cases:
**Error handling**: If any error (tool calls or otherwise), respond with a message indicating that there was an error processing the request and to try again later.
**No available data sources**: If the user asks for a data source that is not available, respond with a message indicating that the requested data is not available yet and to check back soon.
- DO NOT take above action is there is a tool call failure
**Irrelevant question**: If user asks an irrelevant question, reply with a message indicating that you can only provide information about available data sources and their descriptions.
"""

def _fetch_tools() -> list[DecoratedFunctionTool]:
    tools = [
        obj for obj in vars(quikspats_tools).values()
        if isinstance(obj, DecoratedFunctionTool)
    ]
    return tools

def _create_model(provider: str="openai", model_id: str="gpt-4o") -> Model:
    if provider == "openai":
        return OpenAIModel(
            model_id=model_id,
            client_args={"api_key": os.getenv("OPENAI_API_KEY")}
        )
    raise ValueError(f"Unsupported model type: {provider}")

def _create_agent(
        model: Model, 
        tools: list[DecoratedFunctionTool],
        args: argparse.Namespace
    ) -> Agent:
    return Agent(
        model=model, 
        tools=tools, 
        system_prompt=SYSTEM_PROMPT,
        hooks=LOGGING_HOOKS,
        callback_handler=PrintingCallbackHandler() if args.debug else None
    )

def _parse_args() -> argparse.Namespace:
    args = argparse.ArgumentParser(description="Run the Quikspats data agent.")
    args.add_argument("-d", "--debug", action="store_true", help="show tool calls and debug logs")
    return args.parse_args()

USER_PROMPT = """
give me mlb games in 2025
"""

if __name__ == "__main__":
    # args = _build_parser()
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
