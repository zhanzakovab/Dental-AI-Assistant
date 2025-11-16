from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field, ValidationError
from typing import List
from config import get_openai_api_key

class Procedure(BaseModel):
    tooth: int = Field(description="Tooth number (1-32)")
    procedure: str = Field(description="Procedure type")

class ParsedNotes(BaseModel):
    patient_name: str = Field(default="Unknown Patient", description="Patient name")
    procedures: List[Procedure] = Field(default_factory=list, description="List of procedures")

system_prompt = """Parse dental treatment notes into structured data.

Extract patient name and procedures that need to be scheduled.
Ignore procedures already completed (past tense: "was", "got", "had").

For each procedure, extract:
- Tooth number (1-32)
- Procedure type (filling, crown, root canal, extraction, cleaning, etc.)

Normalize procedure names to common terms."""

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("user", "Parse: {notes}\n\nReturn JSON: {{\"patient_name\": \"...\", \"procedures\": [{{\"tooth\": 14, \"procedure\": \"filling\"}}]}}")
])

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.1,
    api_key=get_openai_api_key(),
    model_kwargs={"response_format": {"type": "json_object"}}
)

json_parser = JsonOutputParser()

def parse_and_validate(output):
    content = output.content if hasattr(output, 'content') else str(output)
    json_data = json_parser.parse(content)
    try:
        procedures = [Procedure(**p) for p in json_data.get("procedures", [])]
        return ParsedNotes(
            patient_name=json_data.get("patient_name", "Unknown Patient"),
            procedures=procedures
        )
    except (ValidationError, KeyError, TypeError) as e:
        return ParsedNotes(
            patient_name=json_data.get("patient_name", "Unknown Patient"),
            procedures=[]
        )

parse_notes_chain = prompt | llm | parse_and_validate

