import os
# import asyncio
from dotenv import load_dotenv
from ollama import Client
from pydantic import Field, BaseModel
from deepagents import create_deep_agent
from langchain_core.tools import StructuredTool
from langgraph.checkpoint.memory import MemorySaver
from deepagents.backends import FilesystemBackend
from ...agent_tools.CodeFixer_tools import write_save_file, read_sandbox_file, code_editor

load_dotenv()

print("model provider is one : gemini\n provide the gemini api key only.")
    
ollama_api_key = os.getenv("OLLAMA_API_KEY")

gemini_api_key = os.getenv("GEMINI_API_KEY")

working_dir = os.path.abspath("Codes")

class WebSearchInput(BaseModel):
    query: str = Field(description="The search query to look up on the web.")


class CodeFixer:
    def __init__(self):
        self.memory = MemorySaver()
        self.gemini_model = os.getenv("gemini_model")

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
    
        model = create_deep_agent(model=self.gemini_model,
                                tools=[web_search_tool, write_save_file, read_sandbox_file],
                                system_prompt=f"""You are the main CodeFixer orchestrator.
                                                Your responsibilities are:
                                                1. Understand the user's coding issue.
                                                2. Inspect relevant files before proposing changes.
                                                3. Delegate code diagnosis to the audit-code subagent when needed.
                                                4. Delegate implementation to the code-fixer subagent.
                                                5. Use tools only when necessary.
                                                6. Return a clear final explanation of the diagnosis and proposed changes.""",
                                subagents=[fixer_agent, audit_agent], # instead of agents to interupt on its better to interupt on the tool call. 
                                interrupt_on={"code_editor":True}, # add whether to accept reject or edit the request by the agent
                                backend=FilesystemBackend(working_dir),
                                checkpointer=self.memory
                                )

        return model

codefixer = CodeFixer()