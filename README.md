## Gemini-Powered Financial Document Question Answering

### Overview

This project implements an end-to-end Retrieval-Augmented Generation (RAG) pipeline for financial document analysis.

The system combines semantic search, vector database retrieval, and Gemini-based answer generation to transform unstructured SEC filings into evidence-grounded financial insights.

The current implementation uses Apple's FY2025 Form 10-K as the primary document.

### System Architecture

**Document Processing**

PDF Parsing → Text Chunking → MiniLM Embeddings → ChromaDB

**Question Answering**

User Question → FastAPI → MiniLM Semantic Search → ChromaDB Retrieval → Gemini LLM → Answer with Source References

### Technology Stack

| Component | Technology |
|---|---|
| Backend API | FastAPI |
| Language Model | Google Gemini |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Containerization | Docker |
| Service Orchestration | Docker Compose |
| Development | Python, GitHub Codespaces |

### API Endpoints

**GET /health**

Checks whether the API service is running.

**POST /search**

Retrieves the most relevant document chunks using semantic similarity.

**POST /ask**

Generates a natural-language answer based on retrieved financial document evidence.

Example request:

```json
{
  "question": "What are Apple's major risk factors?",
  "top_k": 5
}
```

The response includes:

- A generated answer grounded in retrieved excerpts.
- Source chunk identifiers.
- PDF page references.
- Semantic similarity scores.

### Evaluation Results

The initial retrieval evaluation was conducted on nine manually labeled questions covering information from Apple's FY2025 Form 10-K.

| Metric | Result |
|---|---|
| Indexed document chunks | 367 |
| Embedding dimensions | 384 |
| Baseline Hit@5 | 0.889 |
| Baseline MRR@5 | 0.833 |

These metrics describe the initial retrieval evaluation, not the factual accuracy of generated answers.

**API Integration Testing**

The `/search` and `/ask` endpoints were successfully tested through FastAPI's Swagger UI and returned HTTP 200 responses.

The `/ask` test successfully generated a summary of Apple's major risk factors with retrieved document references.

### Key Engineering Features

- Containerized FastAPI backend connected to ChromaDB.
- Persistent vector database storage using Docker volumes.
- Reusable semantic retrieval pipeline.
- Gemini integration through an external API.
- Source metadata returned alongside generated answers.
- Environment-variable-based API key management.

### Known Limitations

- The current document corpus focuses on Apple FY2025.
- Financial table extraction remains challenging because PDF parsing can disrupt row and column relationships.
- Successful answer generation does not guarantee factual correctness or citation accuracy.
- Broader evaluation across companies and filing years is needed.

### Planned Improvements

- Structured extraction of financial metrics, including revenue, net income, and research and development expenses.
- More reliable retrieval of numerical financial information.
- Multi-company financial comparison.
- Expanded evaluation of answer correctness and source attribution.
- Docker image size optimization and improved deployment reproducibility.
