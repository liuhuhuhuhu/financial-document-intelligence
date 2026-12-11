
import sys
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_financial_metrics_success():
    mock_data = {
        "company": "Apple",
        "metric": "research_and_development",
        "fiscal_year": 2025,
        "value": 34550,
        "previous_value": 31370,
        "unit": "USD millions",
        "yoy_growth_pct": 10.14,
        "source": "SEC XBRL",
    }

    with patch("main.get_sec_metrics", return_value=mock_data):
        response = client.get(
            "/financial-metrics",
            params={
                "company": "Apple",
                "metric": "research_and_development",
                "year": 2025,
            },
        )

    assert response.status_code == 200
    assert response.json()["value"] == 34550
    assert response.json()["yoy_growth_pct"] == 10.14


def test_invalid_company():
    response = client.get(
        "/financial-metrics",
        params={
            "company": "UnknownCompany",
            "metric": "revenue",
            "year": 2025,
        },
    )
    assert response.status_code == 400


def test_invalid_metric():
    response = client.get(
        "/financial-metrics",
        params={
            "company": "Apple",
            "metric": "invalid_metric",
            "year": 2025,
        },
    )
    assert response.status_code == 400


def test_invalid_year():
    response = client.get(
        "/financial-metrics",
        params={
            "company": "Apple",
            "metric": "revenue",
            "year": 2030,
        },
    )
    assert response.status_code == 400


def test_financial_analysis_success():
    mock_result = {
        "company": "Apple",
        "metric": "research_and_development",
        "fiscal_year": 2025,
        "financial_data": {
            "value": 34550,
            "yoy_growth_pct": 10.14,
        },
        "answer": "Apple's R&D spending increased.",
        "sources": [],
        "analysis_status": "generated",
    }

    with patch(
        "main.generate_financial_analysis",
        return_value=mock_result,
    ):
        response = client.post(
            "/financial-analysis",
            json={
                "metric": "research_and_development",
                "year": 2025,
                "top_k": 5,
            },
        )

    assert response.status_code == 200
    assert response.json()["analysis_status"] == "generated"
    assert response.json()["financial_data"]["value"] == 34550


def test_invalid_top_k():
    response = client.post(
        "/financial-analysis",
        json={
            "metric": "research_and_development",
            "year": 2025,
            "top_k": 0,
        },
    )
    assert response.status_code == 422


def test_financial_metrics_service_failure():
    with patch(
        "main.get_sec_metrics",
        side_effect=RuntimeError("SEC unavailable"),
    ):
        response = client.get(
            "/financial-metrics",
            params={
                "company": "Apple",
                "metric": "revenue",
                "year": 2025,
            },
        )

    assert response.status_code == 503
