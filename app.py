import streamlit as st

from pathlib import Path

from config import (
    MAX_ITERATIONS,
    OPENAI_MODEL
)

from agents.nodes import analyze_requirements

from agents.workflow import agent


# ==========================================
# Page Configuration
# ==========================================

st.set_page_config(
    page_title="CodeRefine AI",
    page_icon="🤖",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent


# ==========================================
# Predefined Tasks
# ==========================================

TASKS = {
    "Prime Number": {
        "task": (
            "Write a Python function is_prime(n) "
            "that returns True if an integer is prime, "
            "otherwise False."
        ),
        "file": "prime.py"
    },

    "Factorial": {
        "task": (
            "Write a factorial(n) function. "
            "Raise ValueError for negative integers "
            "and TypeError for non-integer inputs."
        ),
        "file": "factorial.py"
    },

    "Palindrome": {
        "task": (
            "Write an is_palindrome(text) function. "
            "Ignore case, whitespace and punctuation."
        ),
        "file": "palindrome.py"
    }
}


# ==========================================
# Session State
# ==========================================

if "analysis" not in st.session_state:

    st.session_state.analysis = None

if "analyzed_input" not in st.session_state:

    st.session_state.analyzed_input = None

if "result" not in st.session_state:

    st.session_state.result = None


# ==========================================
# Header
# ==========================================

st.title("🤖 CodeRefine AI")

st.caption(
    "AI-powered code generation, automated testing "
    "and self-correction using OpenAI and LangGraph."
)


# ==========================================
# Sidebar
# ==========================================

with st.sidebar:

    st.header("Configuration")

    st.write(f"Model: `{OPENAI_MODEL}`")

    max_iterations = st.slider(
        "Maximum Attempts",
        min_value=1,
        max_value=5,
        value=max(1, min(MAX_ITERATIONS, 5))
    )

    selected_task = st.selectbox(
        "Select Coding Task",
        [
            "Prime Number",
            "Factorial",
            "Palindrome",
            "Custom Task"
        ]
    )

    st.divider()

    st.write("Agent Workflow")

    st.code(
        "Analyze\n"
        "   ↓\n"
        "Generate\n"
        "   ↓\n"
        "Test\n"
        "   ↓\n"
        "Refine if failed\n"
        "   ↓\n"
        "Final Result",
        language="text"
    )


# ==========================================
# User Input
# ==========================================

st.subheader("1. Coding Requirements")

if selected_task == "Custom Task":

    default_task = ""

    default_tests = """
from solution import add

def test_positive():
    assert add(2, 3) == 5

def test_negative():
    assert add(-2, -3) == -5

def test_zero():
    assert add(0, 0) == 0
""".strip()

else:

    default_task = TASKS[selected_task]["task"]

    test_path = (
        BASE_DIR
        / "test_cases"
        / TASKS[selected_task]["file"]
    )

    default_tests = test_path.read_text(
        encoding="utf-8"
    )


task = st.text_area(
    "Enter your coding task",
    value=default_task,
    height=140,
    key=f"task_{selected_task}"
)


if selected_task == "Custom Task":

    test_code = st.text_area(
        "Enter predefined Pytest unit tests",
        value=default_tests,
        height=250,
        key="custom_tests"
    )

else:

    test_code = default_tests

    with st.expander("View Predefined Unit Tests"):

        st.code(
            test_code,
            language="python"
        )


# Invalidate old analysis if task or tests change

current_input = (task, test_code)

if st.session_state.analyzed_input != current_input:

    st.session_state.analysis = None
    st.session_state.result = None


# ==========================================
# Requirement Analysis
# ==========================================

if st.button(
    "Analyze Requirements",
    type="primary"
):

    if not task.strip():

        st.warning("Please enter a coding task.")

    elif not test_code.strip():

        st.warning("Please provide unit tests.")

    else:

        st.session_state.analysis = None
        st.session_state.result = None

        try:

            with st.spinner(
                "Analyzing requirements using OpenAI..."
            ):

                analysis = analyze_requirements(
                    task,
                    test_code
                )

                st.session_state.analysis = (
                    analysis.model_dump()
                )

                st.session_state.analyzed_input = (
                    current_input
                )

        except Exception as error:

            st.error(f"Analysis failed: {error}")


# ==========================================
# Human-in-the-loop Clarification
# ==========================================

analysis = st.session_state.analysis

if analysis:

    st.subheader("2. Requirement Analysis")

    if not analysis["is_clear"]:

        st.warning(
            "Additional information is required."
        )

        answers = []

        for index, question in enumerate(
            analysis["questions"]
        ):

            answer = st.text_input(
                question,
                key=f"answer_{task}_{index}"
            )

            answers.append(
                f"{question}\nAnswer: {answer}"
            )

        if st.button("Submit Clarifications"):

            if any(
                not item.split("Answer: ", 1)[1].strip()
                for item in answers
            ):

                st.warning(
                    "Please answer all questions."
                )

            else:

                updated_task = (
                    task
                    + "\n\nClarifications:\n"
                    + "\n".join(answers)
                )

                try:

                    with st.spinner(
                        "Re-analyzing requirements..."
                    ):

                        updated_analysis = (
                            analyze_requirements(
                                updated_task,
                                test_code
                            )
                        )

                        st.session_state.analysis = (
                            updated_analysis.model_dump()
                        )

                        st.session_state.result = None

                    st.rerun()

                except Exception as error:

                    st.error(str(error))

    else:

        st.success("Requirements are clear.")

        st.info(
            analysis["refined_task"]
        )


# ==========================================
# Agent Execution
# ==========================================

if analysis and analysis["is_clear"]:

    st.subheader("3. Agent Execution")

    if st.button(
        "Generate and Test Code",
        type="primary"
    ):

        initial_state = {
            "task": task,
            "refined_task": analysis["refined_task"],
            "test_code": test_code,
            "code": "",
            "explanation": "",
            "test_output": "",
            "tests_passed": False,
            "iteration": 0,
            "max_iterations": max_iterations,
            "history": [],
            "status": "pending"
        }

        st.session_state.result = None

        progress = st.progress(0)

        status_placeholder = st.empty()

        try:

            final_state = None

            for state in agent.stream(
                initial_state,
                config={
                    "recursion_limit": (
                        max_iterations * 2 + 5
                    )
                },
                stream_mode="values"
            ):

                final_state = state

                iteration = state["iteration"]

                status = state["status"]

                progress.progress(
                    min(
                        iteration / max_iterations,
                        1.0
                    )
                )

                status_placeholder.info(
                    f"Attempt {iteration}/"
                    f"{max_iterations} | "
                    f"Status: {status}"
                )

            st.session_state.result = final_state

            progress.progress(1.0)

            status_placeholder.empty()

        except Exception as error:

            st.error(
                f"Agent execution failed: {error}"
            )


# ==========================================
# Display Final Result
# ==========================================

result = st.session_state.result

if result:

    st.divider()

    st.subheader("4. Final Result")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Attempts",
            result["iteration"]
        )

    with col2:

        st.metric(
            "Test Status",
            "Passed"
            if result["tests_passed"]
            else "Failed"
        )

    with col3:

        st.metric(
            "Refinements",
            max(0, result["iteration"] - 1)
        )

    if result["tests_passed"]:

        st.success(
            "All predefined unit tests passed!"
        )

    elif result["status"] == "execution_error":

        st.error(
            "Execution infrastructure error. "
            "Check Docker configuration."
        )

    else:

        st.error(
            "Maximum attempts reached. "
            "Some tests are still failing."
        )

    code_tab, test_tab, history_tab = st.tabs(
        [
            "Generated Code",
            "Test Results",
            "Iteration History"
        ]
    )

    with code_tab:

        st.code(
            result["code"],
            language="python"
        )

        st.write(
            result["explanation"]
        )

    with test_tab:

        st.code(
            result["test_output"],
            language="text"
        )

    with history_tab:

        for item in result["history"]:

            status = (
                "Passed"
                if item["passed"]
                else "Failed"
            )

            with st.expander(
                f"Attempt {item['iteration']} - {status}"
            ):

                st.markdown("**Generated Code**")

                st.code(
                    item["code"],
                    language="python"
                )

                st.markdown("**Explanation**")

                st.write(
                    item["explanation"]
                )

                st.markdown("**Test Output**")

                st.code(
                    item["test_output"],
                    language="text"
                )