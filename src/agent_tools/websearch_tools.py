import os
import requests
from PIL import Image 
import pymupdf
from pathlib import Path
from dotenv import load_dotenv
from langchain.tools import tool
from langchain.agents.middleware import wrap_tool_call

load_dotenv()

pushover_user = os.getenv("PUSHOVER_USER")
pushover_token = os.getenv("PUSHOVER_TOKEN")
pushover_url = os.getenv("pushover_url")

file_dir = os.path.abspath("output")
os.makedirs(file_dir, exist_ok=True)

read_file_dir = os.path.abspath("input")
os.makedirs(read_file_dir, exist_ok=True)

@wrap_tool_call
async def log_tool_calls(request:str, handler:str):
    call = request.tool_call
    print(f"middleware calling : {call['name']} | {call['args']}")
    return await handler(request)

@tool
def save_file(messages:str,filename:str) -> str:
    """To save a file with appropriate suffix.
        Args:
            messages : the messages to be stored.
            filename : the name of the file the message should be stored at."""

    try:
        target_file = os.path.join(file_dir, filename)
        with open(target_file, 'w') as f:
            f.write(messages)
            return f"file successfully saved at {file_dir/filename}"
    except Exception as e:
        return f"Error {str(e)}"

@tool
def read_file(filename:str) -> str:
    """To read a file with appropriate suffix.
        Args:
            filename : the name of the file you want to see."""

    dir_1 = Path(file_dir).resolve() # resolve the path defined
    dir_2 = Path(read_file_dir).resolve()

    target_1 = dir_1/filename # go to the file 
    target_2 = dir_2/filename

    exc = os.path.splitext(filename)[1].lower()

    try:
        if target_1.is_file(): # if file present then use that
            target_file = target_1

        elif target_2.is_file():
            target_file = target_2

        else:
            return "Sorry.. No Such file exists."

        if exc in (".jpeg", ".img", ".webp", ".jpg", ".png"):
            image = Image.open(target_file)
            return image
        
        with open(target_file, 'r', encoding="utf-8") as f:
            content = f.read()
            return f"The content in the file : {content}"
        
    except Exception as e:
        return f"Error {str(e)}"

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

@tool
def read_doc(filename:str) -> str:
    """Read a PDF and get the context"""
    
    dir_1 = Path(file_dir).resolve() # resolve the path defined
    dir_2 = Path(read_file_dir).resolve()

    target_1 = dir_1/filename # go to the file 
    target_2 = dir_2/filename

    try:
        if target_1.is_file(): # if file present then use that
            target_file = target_1

        elif target_2.is_file():
            target_file = target_2

        with pymupdf.open(target_file) as book:
            context = ""

            for pages in book:
                context += pages.get_text()

        return context

    except Exception as e:
        return str(e)