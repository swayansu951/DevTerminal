from pydantic import BaseModel, Field, computed_field
from typing import TypedDict, Sequence, List, Dict, Annotated, Any, Literal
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
    path : str = Field(description="")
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