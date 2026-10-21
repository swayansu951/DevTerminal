import os, re
import pymupdf
from pathlib import Path
from dotenv import load_dotenv
from langchain.tools import tool
from langchain.agents.middleware import wrap_tool_call
from pathlib import Path
from PIL import Image

load_dotenv()

pushover_user = os.getenv("PUSHOVER_USER")
pushover_token = os.getenv("PUSHOVER_TOKEN")
pushover_url = os.getenv("pushover_url")

file_dir = os.path.abspath("Codes/output") # outputs are here 
os.makedirs(file_dir, exist_ok=True)

read_file_dir = os.path.abspath("Codes/input") # inputs are here
os.makedirs(read_file_dir, exist_ok=True)
# but use both of them its okay handles all!!

@wrap_tool_call
async def log_tool_calls(request:str, handler:str):
    call = request.tool_call
    print(f"middleware calling : {call['name']} | {call['args']}")
    return await handler(request)

@tool
def write_save_file(messages:str,filename:str, task:int) -> str: # we can set the task as 0/1, lets try
    """To write anything and save in a file with appropriate suffix.
        Args:
            messages : the messages to be stored.
            filename : the name of the file the message should be stored at.
            task : whether to append text or create with new file. only 0 or 1 \nEx. 0 for append changes to a file\n 1 for create with a new file."""

    try:
        target_file = os.path.join(file_dir, filename)

        if task == 0 : # means want to add changes into a file
            with open(target_file, 'a') as f:
                f.write(messages)
                return f"wrtie the content in this dir: {target_file}"

        elif task == 1: # means want to add new text into a file
            with open(target_file, 'w') as f:
                f.write(messages)
                return f"saved the text in this dir: {target_file}"
    except Exception as e:
        return f"Error {str(e)}"

@tool
def code_editor(edit_block:str, filename:str):
    """Applies a safe search-and-replace edit block to a specific file.
    
    The edit_block parameter MUST use the exact format:
        <<<<<<< SEARCH
        old code block with context lines
        =======
        new code block
        >>>>>>> REPLACE
    
    Args:
        edit_block : the block of code or anything in the file to be edited as per the format.
        filename : the name of the file to be edited.
    """
    # add here the logic from the work_list..
    try: 
        if file_dir/filename:
            target_path = os.path.join(file_dir, filename)
        elif read_file_dir/filename:
            target_path = os.path.join(read_file_dir, filename)
        else:
            return f"Error filename '{filename} does not exists.."    

        with open(target_path, 'r') as f:
            content = f.read()

        # Legendary ReGex if you got then good ☠️
        pattern = r"<<<<<<< SEARCH\n(.*?)\n=======\n(.*?)\n>>>>>>> REPLACE"
        matches = re.search(pattern,edit_block, re.DOTALL ) # returns the match else None if no matches found

        if not matches:
            return "Error: Invalid edit block format. Ensure you used <<<<<<< SEARCH, =======, and >>>>>>> REPLACE tags."

        search_content = matches.group(1)
        replace_content = matches.group(2)

        if search_content not in content:
            return f"Error: The SEARCH block was not found in {filename}. Check for typos or formatting differences."
        # gets the whole content and replace only the searched one with the replacable one...
        update_content = content.replace(search_content, replace_content, 1)

        with open(target_path, "w") as f:
            f.write(update_content)

        return f"Successfully updated the file : {filename}"

    except Exception as e:
        return f"Error while processing the file : {filename}\n Error : {str(e)}"
    
@tool
def read_sandbox_file(filename:str) -> str:
    """To read a file with appropriate suffix.
        Args:
            filename : the name of the file you want to see."""

    dir_1 = Path(file_dir).resolve() # resolve the path defined
    dir_2 = Path(read_file_dir).resolve()

    target_1 = dir_1/filename # go to the file 
    target_2 = dir_2/filename

    exc = os.path.splitext(filename)[1].lower() # catch the prefix used 

    try:

        if target_1.is_file(): # if file present then use that
            target_file = target_1

        elif target_2.is_file():
            target_file = target_2

        else:
            return "Sorry.. No Such file exists."

        # if a image then use this else normal text open
        if exc in (".jpeg", ".img", ".webp", ".jpg", ".png"):
            image = Image.open(target_file)
            return image

        with open(target_file, 'r', encoding="utf-8") as f:
            content = f.read()
            return f"The content in the file : {content}"
        
    except Exception as e:
        return f"Error {str(e)}"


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