from typing import TypedDict

class IterationRecord(TypedDict):

    iteration: int
    code:str
    explanation:str
    passed:bool
    test_output:str

class AgentState(TypedDict):

    task:str

    refined_task:str

    test_code:str

    code:str

    explanation:str

    test_output:str

    test_passed:bool

    iteration:int

    max_iterations:int

    history:list[IterationRecord]

    status:str