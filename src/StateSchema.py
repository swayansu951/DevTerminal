from pydantic import BaseModel, Field, computed_field
from typing import TypedDict, Sequence, List, Dict, Annotated, Any, Literal, Optional
from langgraph.graph.message import add_messages
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage, AIMessage, BaseMessage


# self-heal states 
class CodeOutputState(BaseModel):
    user_input : str = Field(description="Refined intent of the user input")
    reason : str = Field(description="Mention the reason for the task objective being splited into smaller tasks.")
    carryout : List[str] = Field(description="breakdown the problem into smaller sub tasks based on the reason to solve the problem.")
    bugs : List[str] = Field(description="Mention what are the bugs you faced during carryout the smaller sub-tasks.")
    language : str = Field(description="Mention which language the code is writen, Example: cpp or c or python or javascript or nodejs like that.")
    command : str = Field(description="what command you want to run in the sandbox (use only SAFE CODES)")
    path : str = Field(description="which path do you want to see.")

class SHAgentInputState(TypedDict):
    messages : Annotated[Sequence[BaseMessage], add_messages] # saves any kind of inputs (mainly the strings one) and then manage with the reducer
    query : str
    code : str
    details : CodeOutputState

    @computed_field
    @property
    def bugs(self) -> List[str]:
        return self.details.bugs

# git action states
class GitOutputState(BaseModel):
    pass

class GAAgentInputState(TypedDict):
    pass

class CodeFixerState(BaseModel): # for the output..
    code : str = Field(description="code you have added or changed.")
    review : str = Field(description="cause of code uncertainity or any bugs or errors.")
    dependencies : str = Field(description="name of the file you are depending on.")

class CodeFixerInputState(TypedDict): # for the input..
    query : str
    details : CodeFixerState

class AuditCodeOpState(BaseModel):
    healthy : bool = Field(description="Whether the code reviewed/audit is totally error free or not, True or False")
    Error_log : Optional[str] = Field(description="what error you got from the audit")
    description : str = Field(description="what extra info or instruction to solve the error.")
    advice : str = Field(description="what advice for the coder agent you would additionally give.")

class WriteCodeOpState(BaseModel):
    code : str = Field(description="Only the code to write.")

    # To the tommorrow dev add the formats to the codefixer and then add it to the cli3.py anyhow!!! 
    # GOODLUCK !