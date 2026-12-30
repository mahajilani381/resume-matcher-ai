"""FastAPI service for explainable resume-job matching."""

from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI

from matcher.ranking.hybrid_matcher import (
    load_config,
    hybrid_match,
)
from matcher.ranking.text_similarity import TextSimilarityModel
from matcher.ranking.training_corpus import load_training_documents
from matcher.taxonomy.normalizer import build_patterns

from matcher.api.schemas import (
    MatchRequest,
    MatchResponse,
    HealthResponse,
)
MODEL_VERSION = "hybrid-v1.1.0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    config = load_config()

    build_patterns()

    documents = load_training_documents()

    text_model = TextSimilarityModel(config["tfidf"])
    text_model.fit(documents)

    app.state.text_model = text_model
    app.state.model_version = MODEL_VERSION

    try:
        yield
    finally:
        app.state.text_model = None


app = FastAPI(
    title="Resume Matcher AI",
    description="Explainable hybrid resume-job matching service.",
    version="1.0.0",
    lifespan=lifespan,
)
@app.get(
    "/healthz",
    response_model=HealthResponse,
    tags=["Health"],
)
def health_check():
    return HealthResponse(
        status="ok",
        model_version=app.state.model_version,
    )
@app.post(
    "/api/v1/match",
    response_model=MatchResponse,
    tags=["Matching"],
)
def match_candidate(payload: MatchRequest):
    started_at = perf_counter()
    request_id = f"req_{uuid4().hex}"

    required = [
        skill.lower()
        for skill in payload.required_skills
    ]

    preferred = [
        skill.lower()
        for skill in payload.preferred_skills
    ]

    job_text = " ".join([
        payload.job_title,
        *required,
        *preferred,
    ])

    result = hybrid_match(
        resume_text=payload.candidate_resume,
        job_description=job_text,
        required_skills=required,
        preferred_skills=preferred,
        candidate_years=payload.candidate_years_exp,
        required_years=0,
        text_model=app.state.text_model,
    )

    elapsed_ms = (
        perf_counter() - started_at
    ) * 1000

    return MatchResponse(
        score=result["score"],
        matched_required=result["matched_required"],
        missing_required=result["missing_required"],
        model_version=result["model_version"],
        latency_ms=round(elapsed_ms, 3),
        request_id=request_id,
    )