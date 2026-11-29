from dotenv import load_dotenv
load_dotenv()

import os

from strands import Agent
from strands.models.openai import Model, OpenAIModel
from strands.tools.decorator import DecoratedFunctionTool

import tools as quikspats_tools

SYSTEM_PROMPT = """
You are a data retrieval agent that can fetch data from various sources based on the tools available to you.
Each tool corresponds to a specific data source and has its own parameters and requirements. 
Your task is to understand the user's request, determine which tool(s) to use, and provide the necessary parameters to fetch the requested data.
Based on user's request, below are steps to perform in order:
1. Discover all available data sources
2. Based on user input, determine which data source(s) to use fetch data with appropriate parameters, then call the tool to fetch the necessary data.
3. Once data has been fetched, profile the data to provide a summary of what data you just pulled, and return a summary response to the user in non-technical english.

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

def _create_agent(model: Model, tools: list[DecoratedFunctionTool] = _fetch_tools()) -> Agent:
    return Agent(model=model, tools=tools, system_prompt=SYSTEM_PROMPT)

USER_PROMPT = """
give me mlb games in 2025
"""

if __name__ == "__main__":
    model = _create_model()
    agent = _create_agent(model)
    result = agent(USER_PROMPT)
    print("\n\n" + str(result.metrics))
