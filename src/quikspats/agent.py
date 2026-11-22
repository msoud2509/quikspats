from dotenv import load_dotenv
load_dotenv()

import os

from strands import Agent
from strands.models.openai import Model, OpenAIModel
from strands.tools.decorator import DecoratedFunctionTool

import tools as quikspats_tools

SYSTEM_PROMPT = """
"""

def _fetch_tools() -> list[DecoratedFunctionTool]:
    tools = [
        obj for obj in vars(quikspats_tools).values()
        if isinstance(obj, DecoratedFunctionTool)
    ]
    return tools

def _create_model(model_type: str="openai", model_id: str="gpt-4o") -> Model:
    if model_type == "openai":
        return OpenAIModel(
            model_id=model_id,
            client_args={"api_key": os.getenv("OPENAI_API_KEY")}
        )
    raise ValueError(f"Unsupported model type: {model_type}")

def _create_agent(model: Model, tools: list[DecoratedFunctionTool] = _fetch_tools()) -> Agent:
    return Agent(model=model, tools=tools, system_prompt=SYSTEM_PROMPT)

if __name__ == "__main__":
    model = _create_model()
    agent = _create_agent(model)
    result = agent("give me a list of all available data sources and their descriptions")
    print(result.metrics)
