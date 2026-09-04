import os
# import asyncio
from ollama import Client
from pydantic import Field, BaseModel
from deepagents import create_deep_agent
from langchain_core.tools import StructuredTool
from langgraph.checkpoint.memory import MemorySaver
from deepagents.backends import FilesystemBackend
from ...agent_tools.websearch_tools import push
from ...agent_tools.CodeFixer_tools import write_save_file, read_sandbox_file, code_editor


print("model provider is one : gemini\n provide the gemini api key only.")
    
ollama_api_key = os.getenv("OLLAMA_API_KEY")

gemini_api_key = os.getenv("GEMINI_API_KEY")

working_dir = os.path.abspath("Codes")

class WebSearchInput(BaseModel):
    query: str = Field(description="The search query to look up on the web.")


class CodeFixer:
    def __init__(self):
        self.memory = MemorySaver()

    def CodeFixer_agent(self):
        
        ollama_client = Client(host="http://localhost:11434",
                                headers={"Authorization" : f"Bearer {ollama_api_key}"})

        web_search_tool = StructuredTool.from_function(
            func=lambda query: ollama_client.web_search(query=query, max_results=6),
            name="web_search",
            description="Search the web for real-time information and insights.",
            args_schema=WebSearchInput
        )

        fixer_agent = {
                "name" : "code-fixer",
                "description" : "Code reviser revises or writes the code.",
                "system_prompt" : "You are a Code reviser, using tools and skills i.e code-review skills provided, make a proper todo list of the implementation plan before directly working on it",
                "tools" : [read_sandbox_file, write_save_file, web_search_tool, code_editor], # add a todo tool later
                "skills" : ["skills"],
                # "response_format" : "...todo.."
            }

        audit_agent = {
            "name" : "audit-code",
            "description" : "see and audits the code",
            "system_prompt" : "You are a audit agent, Your task is to dignosis the file provided only by using the 'read_sandbox_file' tool. and properly mention what causes the error and how to resolve and make a proper implementation plan using only the tool 'write_save_file' .",
            "tools" : [read_sandbox_file, write_save_file], # add a sandbox read_file instead of normal read_file
            # "response_format" : "..todo.."
        }
    
        model = create_deep_agent(model="google_genai:gemini-3.5-flash-lite",
                                tools=[web_search_tool, push, write_save_file, read_sandbox_file],
                                system_prompt=f"""You are a web search assistant professional.\n 
                                        Your role is to make a dedicated web search result with proper insights and APPROPRIATE SITATION which will be sent to a assosiate professer for review.\n 
                                        You have provided with the search query.
                                        Use the write_save_file if user told to save the response/search only.""",
                                subagents=[fixer_agent, audit_agent], # instead of agents to interupt on its better to interupt on the tool call. 
                                interrupt_on={"code-fixer":True}, # add whether to accept reject or edit the request by the agent
                                backend=FilesystemBackend(working_dir),
                                checkpointer=self.memory
                                )

        return model

codefixer = CodeFixer()