import ast
import subprocess
import tempfile
import uuid

from pathlib import Path
from typing import TypedDict

from config import EXECUTION_TIMEOUT, DOCKER_IMAGE


class ExecutionResult(TypedDict):

    passed: bool
    output: str
    infrastructure_error: bool


def execute_tests(
    generated_code: str,
    test_code: str
) -> ExecutionResult:

    # Step 1: Check Python syntax

    try:
        ast.parse(generated_code)

    except SyntaxError as error:

        return {
            "passed": False,
            "output": f"SyntaxError: {error}",
            "infrastructure_error": False
        }

    # Step 2: Create temporary workspace

    container_name = (
        f"coderefine-{uuid.uuid4().hex}"
    )

    with tempfile.TemporaryDirectory() as temp_dir:

        workspace = Path(temp_dir)

        solution_file = workspace / "solution.py"

        test_file = workspace / "test_solution.py"

        solution_file.write_text(
            generated_code,
            encoding="utf-8"
        )

        test_file.write_text(
            test_code,
            encoding="utf-8"
        )

        # Allow the non-root container user to read files

        workspace.chmod(0o755)
        solution_file.chmod(0o644)
        test_file.chmod(0o644)

        # Step 3: Configure restricted execution

        command = [
            "docker",
            "run",
            "--rm",

            "--name",
            container_name,

            "--network",
            "none",

            "--memory",
            "256m",

            "--cpus",
            "0.5",

            "--pids-limit",
            "64",

            "--cap-drop",
            "ALL",

            "--security-opt",
            "no-new-privileges:true",

            "--read-only",

            "--tmpfs",
            "/tmp:rw,noexec,nosuid,size=32m",

            "--mount",
            f"type=bind,source={workspace.resolve()},"
            "target=/workspace,readonly",

            "--workdir",
            "/workspace",

            "--pull",
            "never",

            DOCKER_IMAGE,

            "python",
            "-m",
            "pytest",

            "-q",

            "--tb=short",

            "-p",
            "no:cacheprovider",

            "test_solution.py"
        ]

        # Step 4: Execute tests

        try:

            with tempfile.TemporaryFile() as log_file:

                result = subprocess.run(
                    command,
                    stdout=log_file,
                    stderr=subprocess.STDOUT,
                    timeout=EXECUTION_TIMEOUT
                )

                # Keep only the last 12 KB of output

                log_file.seek(0, 2)

                size = log_file.tell()

                log_file.seek(
                    max(0, size - 12000)
                )

                output = log_file.read().decode(
                    "utf-8",
                    errors="replace"
                )

            infrastructure_error = (
                result.returncode in (125, 126, 127)
            )

            return {
                "passed": result.returncode == 0,
                "output": output,
                "infrastructure_error": infrastructure_error
            }

        except subprocess.TimeoutExpired:

            return {
                "passed": False,
                "output": (
                    "Execution timed out. "
                    "Check for infinite loops or "
                    "inefficient algorithms."
                ),
                "infrastructure_error": False
            }

        except FileNotFoundError:

            return {
                "passed": False,
                "output": (
                    "Docker is not installed "
                    "or is not available in PATH."
                ),
                "infrastructure_error": True
            }

        finally:

            # Ensure timed-out containers are removed

            try:
                subprocess.run(
                    [
                        "docker",
                        "rm",
                        "-f",
                        container_name
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=10
                )

            except (
                FileNotFoundError,
                subprocess.TimeoutExpired
            ):
                pass