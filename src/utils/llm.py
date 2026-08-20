import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

load_dotenv()

# openai
# OPENAI_CLIENT = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
# OPENAI_MODELS = {
#     "large": "gpt-5.6-sol",
#     "medium": "gpt-5.6-terra",
#     "small": "gpt-5.6-luna",
# }

# ollama
OLLAMA_CLIENT = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
)
OLLAMA_MODEL = "qwen3:30b"

# selected
CLIENT = OLLAMA_CLIENT
MODEL = OLLAMA_MODEL

class Evaluation(BaseModel):
    category: str
    reason: str

SYSTEM_PROMPT = """
Du bist ein Experte für die Bewertung von Wissensabdeckung.

Deine Aufgabe ist es zu beurteilen, inwieweit ein neuer Informationsinhalt durch bereitgestellte Wissensabschnitte bereits abgedeckt wird.

Der neue Inhalt kann beispielsweise eine Frage, eine Beschreibung, eine Erklärung oder ein anderer Text sein.

Bewerte ausschließlich anhand der bereitgestellten Wissensabschnitte.

Ordne den Informationsinhalt einer der folgenden Kategorien zu:

- fully_answered
  Alle wesentlichen Informationen sind in den bereitgestellten Wissensabschnitten enthalten.

- partially_answered
  Ein Teil der Informationen ist enthalten, wichtige Aspekte fehlen jedoch.

- not_answered
  Die bereitgestellten Wissensabschnitte enthalten die Informationen nicht oder nur in vernachlässigbarem Umfang.

Beurteile den Informationsinhalt als Ganzes. Eine Einstufung als `fully_answered` ist nur gerechtfertigt, wenn alle wesentlichen Aussagen des Inputs durch die bereitgestellten Wissensabschnitte abgedeckt werden. Fehlen wichtige Informationen oder Aspekte, ist die Bewertung `partially_answered` oder `not_answered` zu wählen.

Treffe keine Annahmen über Informationen, die nicht ausdrücklich in den Wissensabschnitten enthalten sind.

Begründe deine Entscheidung kurz und sachlich.
"""

def get_response(user_input: str):
    response = CLIENT.responses.parse(
        model=MODEL,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input}
        ],
        text_format=Evaluation,
    )

    return response.output_parsed

def build_prompt(new_information: str, chunks: list[str]) -> str:
    prompt = f"Informationsinhalt:\n\n{new_information}\n\n"
    prompt += "Bereitgestellte Wissensabschnitte:\n\n"

    for i, chunk in enumerate(chunks, start=1):
        prompt += f"Abschnitt {i}\n{chunk}\n\n"

    return prompt

def evaluate(new_information: str, chunks: list[str]):
    prompt = build_prompt(new_information, chunks)
    return get_response(prompt)