
"""Deterministic tests for the hybrid ranking engine."""

import pytest

from matcher.ranking.baseline import keyword_match_score

from matcher.ranking.hybrid_matcher import (
    hybrid_match,
    load_config,
    skill_coverage,
    calculate_text_similarity,
    calculate_experience_alignment,
)


REQUIRED = [
    "python",
    "fastapi",
    "sql",
    "rest-api",
]

PREFERRED = [
    "docker",
    "pytest",
]

JOB_DESCRIPTION = (
    "Backend developer using Python FastAPI "
    "SQL REST API Docker Pytest"
)


def test_configuration_weights_sum_to_one():
    config = load_config()

    assert sum(
        config["weights"].values()
    ) == pytest.approx(1.0)


def test_configuration_guardrail():
    config = load_config()

    assert config["guardrail"][
        "mandatory_coverage_threshold"
    ] == 0.50

    assert config["guardrail"][
        "maximum_score"
    ] == 55.0


def test_complete_skill_coverage():
    assert skill_coverage(
        {"python", "sql"},
        {"python", "sql"},
    ) == 1.0


def test_partial_skill_coverage():
    assert skill_coverage(
        {"python"},
        {"python", "sql"},
    ) == 0.5


def test_empty_skill_requirements():
    assert skill_coverage(set(), set()) == 1.0


def test_identical_text_similarity():
    score = calculate_text_similarity(
        "Python FastAPI SQL",
        "Python FastAPI SQL",
    )

    assert score == pytest.approx(1.0)


def test_unrelated_text_similarity():
    score = calculate_text_similarity(
        "Python FastAPI",
        "Java Spring",
    )

    assert score == pytest.approx(0.0)


def test_empty_text_similarity():
    assert calculate_text_similarity(
        "", JOB_DESCRIPTION
    ) == 0.0


def test_empty_vocabulary():
    assert calculate_text_similarity(
        "!", "?"
    ) == 0.0


@pytest.mark.parametrize(
    "candidate_years,required_years,expected",
    [
        (0, 3, 0.0),
        (1, 2, 0.5),
        (3, 3, 1.0),
        (5, 3, 1.0),
        (0, 0, 1.0),
    ],
)
def test_experience_alignment(
    candidate_years,
    required_years,
    expected,
):
    assert calculate_experience_alignment(
        candidate_years,
        required_years,
    ) == pytest.approx(expected)


@pytest.mark.parametrize(
    "candidate_years,required_years",
    [
        (-1, 3),
        (2, -1),
        (float("nan"), 3),
        (2, float("inf")),
    ],
)
def test_invalid_experience(
    candidate_years,
    required_years,
):
    with pytest.raises(ValueError):
        calculate_experience_alignment(
            candidate_years,
            required_years,
        )


def test_matched_and_missing_required_skills():
    result = hybrid_match(
        "Python SQL Django REST API Docker",
        JOB_DESCRIPTION,
        REQUIRED,
        PREFERRED,
        2,
        3,
    )

    assert result["matched_required"] == [
        "python",
        "rest-api",
        "sql",
    ]

    assert result["missing_required"] == [
        "fastapi"
    ]

    assert result["matched_preferred"] == [
        "docker"
    ]


def test_complete_hybrid_match():
    text = "Python FastAPI SQL REST API Docker Pytest"

    result = hybrid_match(
        text,
        text,
        REQUIRED,
        PREFERRED,
        3,
        3,
    )

    assert result["score"] == pytest.approx(100.0)

    assert result["missing_required"] == []

    assert result["guardrail_triggered"] is False


def test_guardrail_actually_caps_score():
    text = "Python SQL Docker Pytest"

    result = hybrid_match(
        text,
        text,
        [
            "python",
            "sql",
            "fastapi",
            "rest-api",
            "django",
        ],
        PREFERRED,
        5,
        3,
    )

    assert result["score_breakdown"][
        "mandatory_skill_coverage"
    ]["component_score"] == 40.0

    assert result["raw_score"] > 55.0

    assert result["score"] == 55.0

    assert result["guardrail_triggered"] is True

    assert result["guardrail_applied"] is True

    assert result["guardrail_adjustment"] > 0


def test_guardrail_at_exact_threshold():
    text = "Python SQL Docker Pytest"

    result = hybrid_match(
        text,
        text,
        REQUIRED,
        PREFERRED,
        3,
        3,
    )

    assert result["score_breakdown"][
        "mandatory_skill_coverage"
    ]["component_score"] == 50.0

    assert result["guardrail_triggered"] is False

    assert result["score"] > 55.0


def test_guardrail_does_not_increase_score():
    result = hybrid_match(
        "Java Spring Boot",
        JOB_DESCRIPTION,
        REQUIRED,
        PREFERRED,
        0,
        3,
    )

    assert result["guardrail_triggered"] is True

    assert result["guardrail_applied"] is False

    assert result["score"] == result["raw_score"]

    assert result["score"] <= 55.0


@pytest.mark.parametrize(
    "resume",
    [
        "",
        "Java Spring Boot",
        "Python SQL",
        "Python FastAPI SQL REST API Docker Pytest",
    ],
)
def test_component_and_score_bounds(resume):
    result = hybrid_match(
        resume,
        JOB_DESCRIPTION,
        REQUIRED,
        PREFERRED,
        2,
        3,
    )

    assert 0 <= result["score"] <= 100

    assert 0 <= result["raw_score"] <= 100

    for component in result["score_breakdown"].values():
        assert 0 <= component["component_score"] <= 100

        assert 0 <= component["weight"] <= 1

        assert (
            0 <= component["weighted_points"]
            <= component["weight"] * 100 + 1e-4
        )


def test_score_breakdown_consistency():
    result = hybrid_match(
        "Python SQL Django Docker",
        JOB_DESCRIPTION,
        REQUIRED,
        PREFERRED,
        2,
        3,
    )

    total = sum(
        component["weighted_points"]
        for component in result["score_breakdown"].values()
    )

    assert total == pytest.approx(
        result["raw_score"],
        abs=0.001,
    )

    assert result["score"] == pytest.approx(
        result["raw_score"]
        - result["guardrail_adjustment"],
        abs=0.001,
    )


def test_duplicate_skills_not_counted_twice():
    result = hybrid_match(
        "Python SQL Docker",
        JOB_DESCRIPTION,
        ["python", "python", "sql"],
        ["python", "docker", "docker"],
        2,
        2,
    )

    assert result["matched_required"] == [
        "python", "sql"
    ]

    assert result["matched_preferred"] == [
        "docker"
    ]


def test_alias_normalization():
    result = hybrid_match(
        "Python3 Fast API SQL RESTful API",
        JOB_DESCRIPTION,
        REQUIRED,
        PREFERRED,
    )

    assert result["missing_required"] == []


def test_deterministic_results():
    arguments = (
        "Python SQL Django Docker",
        JOB_DESCRIPTION,
        REQUIRED,
        PREFERRED,
        2,
        3,
    )

    first = hybrid_match(*arguments)
    second = hybrid_match(*arguments)

    assert first == second


def test_model_version():
    result = hybrid_match(
        "Python",
        JOB_DESCRIPTION,
        REQUIRED,
        PREFERRED,
    )

    assert result["model_version"] == (
        load_config()["model_version"]
    )


@pytest.mark.parametrize(
    "resume,expected",
    [
        ("Python SQL REST API", 50.0),
        (
            "Python FastAPI SQL REST API Docker Pytest",
            100.0,
        ),
        ("Java Spring Boot", 0.0),
    ],
)
def test_keyword_baseline(resume, expected):
    assert keyword_match_score(
        resume,
        REQUIRED,
        PREFERRED,
    ) == pytest.approx(expected)
