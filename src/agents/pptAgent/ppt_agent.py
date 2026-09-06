import os
from dotenv import load_dotenv
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from src.agent_tools.websearch_tools import read_file
from src.agent_tools.ppt_tools import sandbox, create_slide, create_image, skills_path

load_dotenv()

print("model provider is one : gemini\n provide the gemini api key only.")
    
ollama_api_key = os.getenv("OLLAMA_API_KEY")

gemini_api_key = os.getenv("GEMINI_API_KEY")

gemini_model = os.getenv("gemini_model")

def PPT_AGENT():
    sub_agent = {
        "name" : "slide-maker",
        "description" : "creates powerpoint slide on the basis of the request.",
        "system_prompt" : "You are a research slide maker, make a slide basis on the skill i.e. slide-skills",
        "tools" : [create_slide, create_image, read_file],
        "skills" : [skills_path],
    }

    PPT_agent = create_deep_agent(
        model=gemini_model,
        subagents=[sub_agent],
        system_prompt="You are a Research professional, make a research for presentation for your slide-maker sub_agent",
        backend=FilesystemBackend(root_dir=sandbox, virtual_mode=True),
    )

    return PPT_agent