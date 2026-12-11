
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


from rag import rag_answer


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=10)


@app.post("/ask")
def ask_financial_question(request: AskRequest):
    if not request.question.strip():
        raise HTTPException(
            status_code=422,
            detail="Question cannot be blank"
        )

    try:
        return rag_answer(
            question=request.question,
            top_k=request.top_k
        )
   
    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=503,
            detail="RAG service unavailable"
        )


from fastapi import Query
from sec_xbrl import get_sec_metrics, METRIC_TAGS, PERIODS


@app.get("/financial-metrics")
def financial_metrics_endpoint(
    company: str = Query(default="Apple"),
    metric: str = Query(
        default="research_and_development"
    ),
    year: int = Query(default=2025),
):
    if company != "Apple":
        raise HTTPException(
            status_code=400,
            detail="Only Apple is currently supported"
        )

    if metric not in METRIC_TAGS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported financial metric"
        )

    if year not in PERIODS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported fiscal year"
        )

    try:
        return get_sec_metrics(metric, year)
    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=503,
            detail="Financial data service unavailable"
        )


from pydantic import BaseModel, Field
from financial_analyst import generate_financial_analysis


class FinancialAnalysisRequest(BaseModel):
    metric: str = "research_and_development"
    year: int = 2025
    top_k: int = Field(default=5, ge=1, le=10)


@app.post("/financial-analysis")
def financial_analysis_endpoint(request: FinancialAnalysisRequest):
    try:
        return generate_financial_analysis(
            metric=request.metric,
            year=request.year,
            top_k=request.top_k,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )
    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=503,
            detail="Financial analysis service unavailable"
        )
