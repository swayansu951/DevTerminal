"""A overall agent with knowledge of everything in a bird's eye view.\n Uses everything with minimal works.\n Make it only work as a sidekick shit.."""
from langchain.agents import create_agent
from ....agent_tools.easy_tools import text_websearch, image_websearch, video_websearch, news_websearch
from pydantic import BaseModel
# import pdb

class workerSchema(BaseModel):
    pass

def easy_worker():

    worker = create_agent(
        model="google_genai:gemini-3.5-flash-lite",
        system_prompt="""You are an overall base assistant with very minimal abilities,
                You are meant to handle basic user request with your tools provided. 
                You must use your tools to response.""",
        tools=[text_websearch, image_websearch, news_websearch, video_websearch],
    )

    return worker
