import os
from dotenv import load_dotenv
from google.adk.agents import Agent
from src.tools import ALL_TOOLS
from src.agent.prompts import SYSTEM_INSTRUCTION

# Load .env variables
load_dotenv()

DEFAULT_MODEL = os.getenv("MODEL_NAME", "gemini-3.1-flash-lite")

def get_agent(model_name: str = DEFAULT_MODEL) -> Agent:
    """Instantiates and returns the Meridian Finance Analyst ADK Agent.

    Args:
        model_name (str): Model name to use (defaults to 'gemini-3.1-flash-lite').

    Returns:
        Agent: ADK Agent instance configured with financial tools.
    """
    return Agent(
        name="meridian_finance_assistant",
        model=model_name,
        instruction=SYSTEM_INSTRUCTION,
        tools=ALL_TOOLS
    )

# Package level root agent instance for ADK web dev UI entry point
root_agent = get_agent()
