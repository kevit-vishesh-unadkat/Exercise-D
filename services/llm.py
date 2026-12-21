
from openai import OpenAI
from pydantic import BaseModel

from config import OPEN_API_KEY,OPENAI_MODEL

class RequirementResponse(BaseModel):
    is_clear:bool
    questions:list[str]
    refined_task:str

class CodeResponse(BaseModel):
    code:str
    explanation:str

def get_client():

    if not OPEN_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY is missing in .env file."
        )

    return OpenAI(
        api_key=OPEN_API_KEY,
        timeout=60,
        max_retries=2
    )

def invoke_llm(
        system_prompt:str,
        user_prompt:str,
        response_schema:type[BaseModel]
):

    client=get_client()

    response=client.responses.parse(
        model=OPENAI_MODEL,
        input=[
            {
                "role":"system",
                "content":system_prompt
            },
            {
                "role":"user",
                "content":user_prompt
            }
        ],
        text_format=response_schema,
        max_output_tokens=6000,
        store=False
    )

    if response.output_parsed is None:
        raise RuntimeError(
            "OpenAI did not return a valid structured response."
        )

    return response.output_parsed