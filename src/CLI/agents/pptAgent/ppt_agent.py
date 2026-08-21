from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from src.agent_tools.ppt_tools import sandbox, create_slide, create_image, skills_path

def PPT_AGENT():
    sub_agent = {
        "name" : "slide-maker",
        "description" : "creates powerpoint slide on the basis of the request.",
        "system_prompt" : "You are a research slide maker, make a slide basis on the skill i.e. slide-skills",
        "tools" : [create_slide, create_image],
        "skills" : [skills_path],
    }

    PPT_agent = create_deep_agent(
        model="google_genai:gemini-3.5-flash-lite",
        subagents=[sub_agent],
        system_prompt="You are a Research professional, make a research for presentation for your slide-maker sub_agent",
        backend=FilesystemBackend(root_dir=sandbox, virtual_mode=True),
    )

    return PPT_agent