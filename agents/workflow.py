from langgraph.graph import (
    StateGraph,
    START,
    END
)

from agents.states import AgentState

from agents.nodes import (
    generate_code,
    test_generated_code,
    refine_code
)

#conditional Routing

def should_continue(state:AgentState):

    if state["status"]=="execution_error":
        return "end"

    if state["test_passed"]:
        return "end"

    if state["iteration"]>=state["max_iterations"]:
        return "end"

    return "refine"

# Build Langgraph WorkFlow

def build_workflow():

    workflow=StateGraph(AgentState)

    workflow.add_node(
        "generate",
        generate_code
    )
    workflow.add_node(
        "test",
        test_generated_code
    )

    workflow.add_node(
        "refine",
        refine_code
    )

    workflow.add_edge(
        START,
        "generate"
    )

    workflow.add_edge(
        "generate",
        "test"
    )

    # Conditional routing after testing

    workflow.add_conditional_edges(
        "test",
        should_continue,
        {
            "refine": "refine",
            "end": END
        }
    )

    # Test corrected code again

    workflow.add_edge(
        "refine",
        "test"
    )

    return workflow.compile()


agent = build_workflow()