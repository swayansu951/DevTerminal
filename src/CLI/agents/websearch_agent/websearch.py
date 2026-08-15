import os
import requests
import asyncio
from dotenv import load_dotenv
# from api import api_keys
from typing import Any, Optional, Dict
# from deepagents import create_deep_agent
from langchain.agents import create_agent
from langchain_core.messages import AIMessage
from ollama import web_search, web_fetch, Client
from langchain_ollama import ChatOllama
from langchain.agents.middleware import AgentMiddleware
# from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain_core.tools import StructuredTool
from pydantic import Field, BaseModel
from langchain.agents.middleware import wrap_tool_call

load_dotenv()

print("model provider is one : gemini\n provide the gemini api key only.")
    
ollama_api_key = os.getenv("OLLAMA_API_KEY")
pushover_user = os.getenv("PUSHOVER_USER")
pushover_token = os.getenv("PUSHOVER_TOKEN")
pushover_url = os.getenv("pushover_url")
gemini_api_key = os.getenv("GEMINI_API_KEY")

class WebSearchState(BaseModel):
    search_result : str = Field(description="Search result according to the query.")
    sites : str = Field(description="NAME of the sites you visited.")
    urls : str = Field(description="URLS of all the sites you visited.")

class WebSearchInput(BaseModel):
    query: str = Field(description="The search query to look up on the web.")

@wrap_tool_call
async def log_tool_calls(request:str, handler:str):
    call = request.tool_call
    print(f"middleware calling : {call['name']} | {call['args']}")
    return await handler(request)

@tool
def push(messages:str) -> str:
    """Send notification to the user that the work is done, write summary as per the parameter provided only."""
    if not pushover_user or not pushover_token: 
        print("missing credentials!") 
        return
    print(f"pushover message: {messages}")
    payload = {"user" : pushover_user, "token" : pushover_token, "message" : messages}
    response = requests.post(pushover_url, data=payload)
    print(response.status_code)
    return "Done"

def WebSearch_agent():

    ollama_client = Client(host="http://localhost:11434",
                            headers={"Authorization" : f"Bearer {ollama_api_key}"})

    web_search_tool = StructuredTool.from_function(
        func=lambda query: ollama_client.web_search(query=query, max_results=6),
        name="web_search",
        description="Search the web for real-time information and insights.",
        args_schema=WebSearchInput
    )
   
    model = create_agent(model="google_genai:gemini-3.5-flash-lite",
                        tools=[web_search_tool, push],
                        system_prompt=f"""You are a web search assistant professional.\n 
                                Your role is to make a dedicated web search result with proper insights and APPROPRIATE SITATION which will be sent to a assosiate professer for review.\n 
                                You have provided with the search query.""",
                        )

    return model
    
    
    # result = await model.ainvoke({"messages" : [{"role" : "user", "content" : query}]})

    # response = result["messages"][-1]
    # text = response.content[-1]['text']
    # print("Message: ",text)
    # return text

