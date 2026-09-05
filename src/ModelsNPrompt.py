from dotenv import load_dotenv
import os
from typing import TypedDict
from dotenv import load_dotenv

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
KIMI_KEY = os.getenv("KIMI_API_KEY")

class Models(TypedDict):
    Gemini_model : str |None = os.getenv("gemini_model") 
    Ollama_model : str | None 
    OpenAI_model : str | None
    Kimi_model : str | None
    Deepseek_model : str | None
    Claude_model : str | None
    Grok_model : str | None
    GPTOSS_model : str | None

class Prompt:
    SHPlanner_Prompt = """
    You are a Planner Agent, You are assigned to do a task.
    Make the Problem into sub-tasks.
    Mention what are the bugs you got while executing the task .
    Give a brief reason why you choosed the sub-tasks.
    """

    SHExecutor_Prompt = """
    You are a Executor Agent, You are assigned with description, query and the bugs.
    Resolve the bugs using your *TOOLS provided ONLY*.
    """