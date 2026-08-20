import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

EMBEDDING_MODEL = SentenceTransformer("BAAI/bge-m3")

def build_faiss_index(chunks: list[str]):
    """Erstellt einen FAISS-Index aus einer Liste von Text-Chunks."""

    embeddings = EMBEDDING_MODEL.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings.astype(np.float32))

    return index

def save_index(index, file_name: str):
    faiss.write_index(index, file_name)

def load_index(file_name: str):
    return faiss.read_index(file_name)

def search_chunks(
    query: str,
    index,
    chunks: list[str],
    embedding_model=EMBEDDING_MODEL,
    k: int=5
):

    query_embedding = EMBEDDING_MODEL.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    scores, indices = index.search(query_embedding.astype(np.float32), k)

    return [
        (chunks[i], float(scores[0][j]))
        for j, i in enumerate(indices[0])
    ]