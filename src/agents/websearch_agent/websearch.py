import os
# import asyncio
# from api import api_keys
# from typing import Any, Optional, Dict
# from deepagents import create_deep_agent
from langchain.agents import create_agent
from dotenv import load_dotenv
# from langchain_core.messages import AIMessage
from ollama import Client
# from langchain_ollama import ChatOllama
# from langchain.agents.middleware import AgentMiddleware
# from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import StructuredTool
from pydantic import Field, BaseModel
from ...agent_tools.websearch_tools import push, save_file, log_tool_calls, read_file

load_dotenv()

print("model provider is one : gemini\n provide the gemini api key only.")
    
ollama_api_key = os.getenv("OLLAMA_API_KEY")

gemini_api_key = os.getenv("GEMINI_API_KEY")

gemini_model = os.getenv("gemini_model")

class WebSearchState(BaseModel):
    search_result : str = Field(description="Search result according to the query.")
    sites : str = Field(description="NAME of the sites you visited.")
    urls : str = Field(description="URLS of all the sites you visited.")

class WebSearchInput(BaseModel):
    query: str = Field(description="The search query to look up on the web.")


def WebSearch_agent():

    ollama_client = Client(host="http://localhost:11434",
                            headers={"Authorization" : f"Bearer {ollama_api_key}"})

    web_search_tool = StructuredTool.from_function(
        func=lambda query: ollama_client.web_search(query=query, max_results=6),
        name="web_search",
        description="Search the web for real-time information and insights.",
        args_schema=WebSearchInput
    )
   
    model = create_agent(model=gemini_model,
                        tools=[web_search_tool, save_file, read_file],
                        system_prompt=f"""You are a web search assistant professional.\n 
                                Your role is to make a dedicated web search result with proper insights and APPROPRIATE SITATION which will be sent to a assosiate professer for review.\n 
                                You have provided with the search query.
                                Use the save_file if user told to save the response/search only.""",
                        )

    return model
    