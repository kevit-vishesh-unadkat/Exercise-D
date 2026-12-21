import os
from dotenv import load_dotenv

load_dotenv()

OPEN_API_KEY = os.getenv("OPEN_API_KEY")

OPENAI_MODEL=os.getenv(
    "OPENAI_MODEL",
    "gpt-6-luna"
)

MAX_ITERATIONS=int(os.getenv("MAX_ITERATIONS","3"))

EXECUTION_TIMEOUT=int(os.getenv("EXECUTION_TIMEOUT","20"))

DOCKER_IMAGE = os.getenv(
    "DOCKER_IMAGE",
    "coderefine-runner"
)