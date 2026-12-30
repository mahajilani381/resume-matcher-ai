
"""Configurable hybrid resume-job matching engine."""

import json
import math
from functools import lru_cache
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from matcher.taxonomy.normalizer import extract_skills
from matcher.ranking.text_similarity import TextSimilarityModel


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = ROOT / "config/ranking_weights.json"

COMPONENTS = (
    "mandatory_skill_coverage",
    "preferred_skill_coverage",
    "text_similarity_cosine",
    "experience_alignment",
)


@lru_cache(maxsize=1)
def load_config() -> dict:
    """Load and validate external ranking configuration."""

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        config = json.load(file)

    weights = config["weights"]

    if set(weights) != set(COMPONENTS):
        raise ValueError("Invalid scoring components.")

    if any(
        not math.isfinite(value) or not 0 <= value <= 1
        for value in weights.values()
    ):
        raise ValueError("Weights must be between 0 and 1.")

    if not math.isclose(
        sum(weights.values()), 1.0, abs_tol=1e-9
    ):
        raise ValueError("Scoring weights must sum to 1.")

    guardrail = config["guardrail"]

    if not 0 <= guardrail[
        "mandatory_coverage_threshold"
    ] <= 1:
        raise ValueError("Invalid mandatory coverage threshold.")

    if not 0 <= guardrail["maximum_score"] <= 100:
        raise ValueError("Invalid guardrail maximum score.")

    return config


def skill_coverage(
    candidate_skills: set[str],
    requested_skills: set[str],
) -> float:
    """Calculate the proportion of requested skills matched."""

    if not requested_skills:
        return 1.0

    return (
        len(candidate_skills & requested_skills)
        / len(requested_skills)
    )


def calculate_text_similarity(
    resume_text: str,
    job_description: str,
) -> float:
    """Calculate pair-local TF-IDF cosine similarity."""

    if not resume_text.strip() or not job_description.strip():
        return 0.0

    settings = load_config()["tfidf"]

    vectorizer = TfidfVectorizer(
        sublinear_tf=settings["sublinear_tf"],
        lowercase=settings["lowercase"],
        ngram_range=tuple(settings["ngram_range"]),
    )

    try:
        vectors = vectorizer.fit_transform(
            [resume_text, job_description]
        )
    except ValueError as error:
        if "empty vocabulary" in str(error):
            return 0.0
        raise

    similarity = float(
        cosine_similarity(
            vectors[0:1], vectors[1:2]
        )[0, 0]
    )

    return max(0.0, min(1.0, similarity))


def calculate_experience_alignment(
    candidate_years: float,
    required_years: float,
) -> float:
    """Calculate experience alignment between zero and one."""

    if (
        not math.isfinite(candidate_years)
        or not math.isfinite(required_years)
        or candidate_years < 0
        or required_years < 0
    ):
        raise ValueError(
            "Experience must be finite and non-negative."
        )

    if required_years == 0:
        return 1.0

    return min(candidate_years / required_years, 1.0)


def hybrid_match(
    resume_text: str,
    job_description: str,
    required_skills: list[str],
    preferred_skills: list[str],
    candidate_years: float = 0,
    required_years: float = 0,
    *,
    text_model: TextSimilarityModel | None = None,
) -> dict:
    """Return an explainable hybrid match score."""

    config = load_config()
    weights = config["weights"]
    guardrail = config["guardrail"]

    candidate_skills = set(
        extract_skills(resume_text)["canonical_skills"]
    )

    required = set(required_skills)
    preferred = set(preferred_skills) - required

    matched_required = sorted(
        candidate_skills & required
    )

    missing_required = sorted(
        required - candidate_skills
    )

    matched_preferred = sorted(
        candidate_skills & preferred
    )

    components = {
        "mandatory_skill_coverage": skill_coverage(
            candidate_skills, required
        ),
        "preferred_skill_coverage": skill_coverage(
            candidate_skills, preferred
        ),
       "text_similarity_cosine": (
    text_model.similarity(resume_text, job_description)
    if text_model is not None
    else calculate_text_similarity(
        resume_text, job_description
    )
),
        "experience_alignment": calculate_experience_alignment(
            candidate_years, required_years
        ),
    }

    contributions = {
        name: value * weights[name] * 100
        for name, value in components.items()
    }

    raw_score = sum(contributions.values())
    final_score = raw_score

    guardrail_triggered = (
        components["mandatory_skill_coverage"]
        < guardrail["mandatory_coverage_threshold"]
    )

    if guardrail_triggered:
        final_score = min(
            final_score,
            guardrail["maximum_score"],
        )

    final_score = max(0.0, min(100.0, final_score))

    score_breakdown = {
        name: {
            "component_score": round(value * 100, 4),
            "weight": weights[name],
            "weighted_points": round(
                contributions[name], 4
            ),
        }
        for name, value in components.items()
    }

    return {
        "score": round(final_score, 4),
        "matched_required": matched_required,
        "missing_required": missing_required,
        "matched_preferred": matched_preferred,
        "score_breakdown": score_breakdown,
        "raw_score": round(raw_score, 4),
        "guardrail_triggered": guardrail_triggered,
        "guardrail_applied": final_score < raw_score - 1e-9,
        "guardrail_adjustment": round(
            max(0.0, raw_score - final_score), 4
        ),
"model_version": (
    "hybrid-v1.1.0"
    if text_model is not None
    else config["model_version"]
),    }
