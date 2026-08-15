import docker
from langchain_core.tools import tool

# sandbox should return : 
# {
#   "success" : T/F,
#   "exit_code" : 0/1
#   "stdout" : "....what..ever.."
#   "stderr" : "error"/None (if none then no need to add "changed_file")
#   "changed_file" : <current_dir>
# }
# combine them in the parent json of commandline.py
# 
# Extra we can do add this..
# {
#   "container": {
#     "id": "...",
#     "name": "...",
#     "runtime": "docker"
#   }
# }

# Now the question is how will we iteract the commandline to the sandbox right after the llm 
@tool
def Sandbox_container(command:str, language:str) -> str:
    """Sandbox Container to run and test code.
        Args:
            command : the command to be executed
            language : the coding language to be used, Example : python or java or like that."""

    client = docker.from_env()

    image_map =  {
        "python" : "python:3.11-slim",
        "javascript" : "node:20-slim",
        "typescript" : "node:20-slim",
        "c" : "gcc:latest", 
        "cpp" : "gcc:latest", 
    }

    img = image_map.get(language.lower()) # gets the image accordint to the language it selects.

    try:
        response = client.containers.run()
        # add a dynamic 'cd' file path 
    except Exception as e:
        return str(e)