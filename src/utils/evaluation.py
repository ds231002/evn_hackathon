import time
# from openai import OpenAI
from pydantic import BaseModel

from ds_toolkit.files import save_json
from ds_toolkit.retrieval import search_nearest_chunks
from ds_toolkit.llm import get_response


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

def _build_prompt(new_information: str, chunks: list[str]) -> str:
    prompt = f"Informationsinhalt:\n\n{new_information}\n\n"
    prompt += "Bereitgestellte Wissensabschnitte:\n\n"

    for i, chunk in enumerate(chunks, start=1):
        prompt += f"Abschnitt {i}\n{chunk}\n\n"

    return prompt

def create_evaluation(
    index,
    chunks: list[str],
    new_informations: list[str],
    client,
    model: str,
    embedder,
    next_k_chunks: int = 3
) -> list[dict]:
    results = []
    total = len(new_informations)
    start_time = time.perf_counter()

    for i, new_information in enumerate(new_informations, start=1):
        iteration_start = time.perf_counter()

        nearest_chunks = search_nearest_chunks(new_information, index, chunks, embedder, k=next_k_chunks)
        prompt = _build_prompt(new_information, chunks)
        # print("start get_response")
        response = get_response(
            client=client,
            model=model,
            user_input=prompt,
            text_format=Evaluation,
        )
        # print(response)
        evaluation = response.output_parsed

        results.append({
            "new_information": new_information,
            "chunks": [
                {
                    "text": chunk,
                    "score": score,
                }
                for chunk, score in nearest_chunks
            ],
            "category": evaluation.category,
            "reason": evaluation.reason,
        })

        iteration_time = time.perf_counter() - iteration_start
        elapsed_time = time.perf_counter() - start_time
        average_time = elapsed_time / i
        remaining_time = average_time * (total - i)

        print(
            f"{i}/{total} | "
            f"Durchlauf: {iteration_time:.1f}s | "
            f"Gesamt: {elapsed_time:.1f}s | "
            f"Rest: ~{remaining_time:.1f}s"
        )

    return results