"""A json schema for the absolute path and dynamic path for the sandbox tool to use while being invoked by the agent."""
import json, os, time, shlex
from langchain_core.tools import tool

def _back_flip(history:list[str]) -> str:
    """handles changing to previous directory"""
    if len(history) > 1 : history.pop()
    current_dir = history[-1] if history else "/workspace"

    return current_dir

# json schema that looks the current file path and redirected path
@tool
def prepare_execution_context(command:str, args:list[str]|None, history:list[str]|None, current_dir:str = "/workspace"):
    """A sandbox dynamic path changer, helps to change the sandbox path.
        Args:
            command : carries the original command you want to perform
            args : only gets the command values in a splitted manner Example : ["cd", ".."] or ["cd", "orchestration/"]
            history : carries the history of the changed directories, not mandatory but okay.
            success : whether the performed task is successfull or not, True or False.
            error : whether the performed task caused any error define the error.
            current_dir : the base directory of the sandbox the default set is universal "/workspace"
    """
    content = []

    if history is None:
        history = [current_dir]

    if not history:
        history = [current_dir] 

    raw_command = command
    tokens = shlex.split(raw_command)
    command_name = tokens[0]
    args = tokens[1:]
    resolved_path = os.path.normpath(current_dir)

    if (command_name == "cd") and (args):
        resolved_path = os.path.normpath(os.path.join(current_dir, args[-1]))
        history.append(resolved_path) # error : history should store the absolute path always!!1
       
        content.append(args[0])

    elif (command_name == 'ls') and args:
        target = os.path.join(current_dir, args[-1]) if args else current_dir
        content = os.listdir(target)
        
    elif (command_name == 'cd') and (args) and (args[0] == ".."):
        resolved_path = _back_flip(history)

    current_dir = resolved_path
    
    CD = {
            'contents' : content,
            'state' : {
                'current' : os.path.normpath(resolved_path),
                'prev_dir' : os.path.normpath(history[-2]) if len(history) > 1 else os.path.normpath(history[0]), # always takes the previous path [-2], lol.. used [-1]
                'history' : [os.path.normpath(path) for path in history],
            },
            'path' : {
                'relative' : args[-1] if args else ".",
                'absolute' : resolved_path,
            },
            'command' : {
                'raw' : command,
                'name' : command_name,
                'args' : args,
            },
            'resolution' : {
                'input' : args[-1],
                'absolute' : resolved_path, # not like this, must come from a resolved_path
                'exists' : os.path.exists(resolved_path),
            },
            'details' : {
                'file_type' : 'code_based',
                'backtrase' : args[1:],
                'metadata' : {
                    'name' : command_name.removeprefix('/'),
                    'timestamp' : time.strftime("%Y-%m-%dT%H:%M:%S"),
                },
            },
        }

    return json.dumps(CD, indent=2)
