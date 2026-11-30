
import json
import os
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

# Configuration
DATA_PATH = Path("/app/data/apple_2025_chunks.jsonl")
COLLECTION_NAME = "apple_2025_10k"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Step 1: Load JSONL
with DATA_PATH.open("r", encoding="utf-8") as f:
    all_chunks = [
        json.loads(line)
        for line in f
        if line.strip()
    ]

# Step 2: Apply the same filtering used in Colab
filtered_chunks = [
    c for c in all_chunks
    if "TABLE OF CONTENTS" not in c["text"].upper()
]

print("Original chunks:", len(all_chunks))
print("Filtered chunks:", len(filtered_chunks))

assert filtered_chunks, "No chunks available."
assert len({
    c["chunk_id"] for c in filtered_chunks
}) == len(filtered_chunks), "Duplicate chunk IDs."

# Step 3: Generate embeddings
model = SentenceTransformer(MODEL_NAME)

texts = [c["text"] for c in filtered_chunks]

embeddings = model.encode(
    texts,
    batch_size=32,
    show_progress_bar=True,
    normalize_embeddings=True
)

print("Embedding shape:", embeddings.shape)

# Step 4: Connect to ChromaDB server
client = chromadb.HttpClient(
    host=os.getenv("CHROMA_HOST", "chromadb"),
    port=int(os.getenv("CHROMA_PORT", "8000"))
)

print("ChromaDB heartbeat:", client.heartbeat())

# Step 5: Create or reuse collection
collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    configuration={"hnsw": {"space": "cosine"}}
)

# Step 6: Store embeddings in batches
for start in range(0, len(filtered_chunks), 50):
    batch = filtered_chunks[start:start + 50]
    batch_embeddings = embeddings[start:start + 50]

    collection.upsert(
        ids=[c["chunk_id"] for c in batch],
        documents=[c["text"] for c in batch],
        embeddings=batch_embeddings.tolist(),
        metadatas=[
            {
                "company": "Apple",
                "year": 2025,
                "page": int(c["page"])
            }
            for c in batch
        ]
    )

print("Stored chunks:", collection.count())

assert collection.count() == len(filtered_chunks)
print("Financial document ingestion completed!")
