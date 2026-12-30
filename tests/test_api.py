"""Integration tests for the resume matching API."""

import pytest
from fastapi.testclient import TestClient

from matcher.api.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def valid_payload():
    return {
        "candidate_resume": (
            "BSCS grad skilled in Python, SQL, FastAPI, Git."
        ),
        "candidate_years_exp": 1.5,
        "job_title": "Junior AI Engineer",
        "required_skills": [
            "python",
            "fastapi",
            "sql",
            "docker",
        ],
        "preferred_skills": [
            "pytest",
            "redis",
        ],
    }


def test_health_endpoint(client):
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "model_version": "hybrid-v1.1.0",
    }


def test_successful_match(client, valid_payload):
    response = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    assert response.status_code == 200

    result = response.json()

    assert 0 <= result["score"] <= 100
    assert result["model_version"] == "hybrid-v1.1.0"
    assert result["latency_ms"] >= 0
    assert result["request_id"].startswith("req_")


def test_required_skill_attribution(client, valid_payload):
    response = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    assert response.status_code == 200

    result = response.json()

    assert result["matched_required"] == [
        "fastapi",
        "python",
        "sql",
    ]

    assert result["missing_required"] == ["docker"]


def test_unique_request_ids(client, valid_payload):
    first = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    second = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    assert first.status_code == 200
    assert second.status_code == 200

    assert (
        first.json()["request_id"]
        != second.json()["request_id"]
    )


@pytest.mark.parametrize(
    "field, invalid_value",
    [
        ("candidate_years_exp", "1.5"),
        ("candidate_years_exp", "two years"),
        ("candidate_years_exp", -1),
        ("candidate_years_exp", True),
        ("candidate_resume", ""),
        ("candidate_resume", "   "),
        ("candidate_resume", 123),
        ("job_title", ""),
        ("job_title", "   "),
        ("required_skills", "python"),
        ("required_skills", [123]),
        ("preferred_skills", [""]),
        ("preferred_skills", ["   "]),
    ],
)
def test_invalid_field(
    client,
    valid_payload,
    field,
    invalid_value,
):
    valid_payload[field] = invalid_value

    response = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    assert response.status_code == 422
    assert "detail" in response.json()


def test_missing_required_field(client, valid_payload):
    del valid_payload["candidate_resume"]

    response = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    assert response.status_code == 422


def test_unexpected_field(client, valid_payload):
    valid_payload["unknown_field"] = "unexpected"

    response = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "resume_text",
    [
        "a" * 51201,
        "é" * 25601,
    ],
    ids=["oversized_ascii", "oversized_utf8"],
)
def test_oversized_resume(
    client,
    valid_payload,
    resume_text,
):
    valid_payload["candidate_resume"] = resume_text

    response = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    assert response.status_code == 422


def test_resume_at_size_limit(client, valid_payload):
    valid_payload["candidate_resume"] = "a" * 51200

    response = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    "required_count, preferred_count",
    [
        (101, 0),
        (0, 101),
        (60, 41),
    ],
    ids=[
        "too_many_required",
        "too_many_preferred",
        "combined_limit_exceeded",
    ],
)
def test_oversized_skill_lists(
    client,
    valid_payload,
    required_count,
    preferred_count,
):
    valid_payload["required_skills"] = [
        f"required-{i}" for i in range(required_count)
    ]

    valid_payload["preferred_skills"] = [
        f"preferred-{i}" for i in range(preferred_count)
    ]

    response = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    assert response.status_code == 422


def test_skill_count_at_limit(client, valid_payload):
    valid_payload["required_skills"] = [
        f"required-{i}" for i in range(60)
    ]

    valid_payload["preferred_skills"] = [
        f"preferred-{i}" for i in range(40)
    ]

    response = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    assert response.status_code == 200
def test_startup_model_is_fitted(client):
    model = app.state.text_model

    assert model is not None
    assert model.is_fitted is True


def test_no_refit_during_requests(
    client,
    valid_payload,
    monkeypatch,
):
    from sklearn.feature_extraction.text import TfidfVectorizer

    original_model = app.state.text_model

    def prevent_refit(*args, **kwargs):
        raise AssertionError(
            "TF-IDF must not be refitted during requests."
        )

    monkeypatch.setattr(
        TfidfVectorizer,
        "fit",
        prevent_refit,
    )

    monkeypatch.setattr(
        TfidfVectorizer,
        "fit_transform",
        prevent_refit,
    )

    first = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    second = client.post(
        "/api/v1/match",
        json=valid_payload,
    )

    assert first.status_code == 200
    assert second.status_code == 200

    assert app.state.text_model is original_model

    assert first.json()["score"] == second.json()["score"]