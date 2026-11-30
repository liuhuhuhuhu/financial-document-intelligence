
import os
from functools import lru_cache

import chromadb
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "apple_2025_10k"


@lru_cache(maxsize=1)
def get_model():
    return SentenceTransformer(MODEL_NAME)


@lru_cache(maxsize=1)
def get_collection():
    client = chromadb.HttpClient(
        host=os.getenv("CHROMA_HOST", "chromadb"),
        port=int(os.getenv("CHROMA_PORT", "8000"))
    )
    return client.get_collection(COLLECTION_NAME)


def retrieve_evidence(query: str, top_k: int = 5):
    model = get_model()
    collection = get_collection()

    embedding = model.encode(
        [query],
        normalize_embeddings=True
    ).tolist()

    count = collection.count()
    if count == 0:
        return []

    results = collection.query(
        query_embeddings=embedding,
        n_results=min(top_k, count),
        include=["documents", "metadatas", "distances"]
    )

    evidence = []

    for i, chunk_id in enumerate(results["ids"][0]):
        evidence.append({
            "rank": i + 1,
            "chunk_id": chunk_id,
            "page": results["metadatas"][0][i]["page"],
            "similarity": round(
                1 - results["distances"][0][i], 4
            ),
            "text": results["documents"][0][i]
        })

    return evidence
