
from fastapi import FastAPI

app = FastAPI(
    title="Financial Document Intelligence API",
    description="Backend API for financial document analysis",
    version="0.1.0"
)

@app.get("/")
def home():
    return {
        "message": "Financial Document Intelligence API",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "financial-document-intelligence"
    }


from fastapi import HTTPException
from pydantic import BaseModel, Field

from retrieval import retrieve_evidence


class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


@app.post("/search")
def search_documents(request: SearchRequest):
    try:
        evidence = retrieve_evidence(
            request.query,
            request.top_k
        )
    except Exception as exc:
        print(f"Retrieval error: {exc}")
        raise HTTPException(
            status_code=503,
            detail="Retrieval service unavailable"
        )

    return {
        "query": request.query,
        "results": evidence,
        "total_results": len(evidence)
    }


from fastapi import HTTPException
from pydantic import BaseModel, Field
from retrieval import retrieve_evidence


class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


@app.post("/search")
def search_documents(request: SearchRequest):
    try:
        evidence = retrieve_evidence(
            request.query,
            request.top_k
        )
    except Exception as exc:
        print(f"Retrieval error: {exc}")
        raise HTTPException(
            status_code=503,
            detail="Retrieval service unavailable"
        )

    return {
        "query": request.query,
        "results": evidence,
        "total_results": len(evidence)
    }
