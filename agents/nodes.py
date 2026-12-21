
from agents.states import AgentState

from agents.prompts import (
    REQUIREMENT_ANALYZER_PROMPT,
    CODE_GENERATOR_PROMPT,
    CODE_REFINER_PROMPT
)

from services.llm import (
    invoke_llm,
    RequirementResponse,
    CodeResponse
)

from services.executor import execute_tests

# 1. Requirement Analyzer

def analyze_requirements(
        task:str,
        test_code:str
):

    user_prompt=f"""
    
    Coding task :
    {task}
    
    Predefined test contract:
    
    {test_code}

    """

    return invoke_llm(
        system_prompt=REQUIREMENT_ANALYZER_PROMPT,
        user_prompt=user_prompt,
        response_schema=RequirementResponse
    )


# 2 . Code Generator Node

def generate_code(state:AgentState):

    user_prompt=f"""
    
    Original Task:
    {state["task"]}
    
    Refined Requirements:
    {state["refined_task"]}
    
    Predefined unit tests:
    {state["test_code"]}
    
    Generate the python code implementation.
    """

    response=invoke_llm(
        system_prompt=CODE_GENERATOR_PROMPT,
        user_prompt=user_prompt,
        response_schema=CodeResponse
    )

    return {
        "code": response.code,
        "explanation": response.explanation,
        "iteration": state["iteration"] + 1,
        "status": "generated"
    }


# 3. Test Executor Node

def test_generated_code(state: AgentState):

    result = execute_tests(
        generated_code=state["code"],
        test_code=state["test_code"]
    )

    iteration_record = {
        "iteration": state["iteration"],
        "code": state["code"],
        "explanation": state["explanation"],
        "passed": result["passed"],
        "test_output": result["output"]
    }

    history = [
        *state["history"],
        iteration_record
    ]

    if result["infrastructure_error"]:

        status = "execution_error"

    elif result["passed"]:

        status = "success"

    elif state["iteration"] >= state["max_iterations"]:

        status = "max_iterations_reached"

    else:

        status = "failed"

    return {
        "tests_passed": result["passed"],
        "test_output": result["output"],
        "history": history,
        "status": status
    }

# 4. Code Refiner Node


def refine_code(state: AgentState):

    user_prompt = f"""
    Original coding task:

    {state["task"]}

    Refined requirements:

    {state["refined_task"]}

    Previous generated code:

    {state["code"]}

    Predefined unit tests:

    {state["test_code"]}

    Actual test execution results:

    {state["test_output"]}

    Current attempt:

    {state["iteration"]}

    Maximum attempts:

    {state["max_iterations"]}

    Analyze the test failures and return
    the complete corrected Python code.
    """

    response = invoke_llm(
        system_prompt=CODE_REFINER_PROMPT,
        user_prompt=user_prompt,
        response_schema=CodeResponse
    )

    return {
        "code": response.code,
        "explanation": response.explanation,
        "iteration": state["iteration"] + 1,
        "status": "refined"
    }