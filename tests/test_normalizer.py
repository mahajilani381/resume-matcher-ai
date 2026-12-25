
"""Unit tests for resume skill extraction and normalization."""

import pytest

from src.matcher.taxonomy.normalizer import (
    extract_skills,
    load_taxonomy,
)


def test_taxonomy_minimum_skills():
    assert len(load_taxonomy()) >= 60


def test_taxonomy_minimum_aliases():
    total = sum(len(v) for v in load_taxonomy().values())
    assert total >= 80


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Python3", ["python"]),
        ("NodeJS", ["nodejs"]),
        ("Node.js", ["nodejs"]),
        ("Vue 3", ["vuejs"]),
        ("sklearn", ["scikit-learn"]),
        ("scikit learn", ["scikit-learn"]),
        ("C++", ["cpp"]),
        ("C#", ["csharp"]),
        (".NET", ["dotnet"]),
        ("C", ["c"]),
        ("R", ["r"]),
        ("Go", ["go"]),
        ("Golang", ["go"]),
        ("AI", ["artificial-intelligence"]),
        ("PyThOn", ["python"]),
        ("K8s", ["kubernetes"]),
        ("CI/CD", ["cicd"]),
        ("Python.", ["python"]),
        ("(C++)", ["cpp"]),
        ("C#, .NET", ["csharp", "dotnet"]),
    ],
)
def test_skill_aliases(text, expected):
    assert extract_skills(text)["canonical_skills"] == expected


@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        "Google and good leadership",
        "Communication and teamwork",
        "I can go to work",
        "email and daily activities",
        "pythonista",
        "node.jsx",
    ],
)
def test_empty_and_false_positive_inputs(text):
    assert extract_skills(text) == {
        "canonical_skills": [],
        "matched_aliases": {},
    }


def test_react_does_not_match_r():
    result = extract_skills("React")
    assert result["canonical_skills"] == ["react"]
    assert "r" not in result["canonical_skills"]


def test_duplicate_skills():
    result = extract_skills("Python Python python3 PYTHON")
    assert result["canonical_skills"] == ["python"]
    assert result["matched_aliases"]["python"] == [
        "PYTHON", "Python", "python3"
    ]


def test_deterministic_ordering():
    result = extract_skills("Python, Docker, AWS, Java")
    assert result["canonical_skills"] == [
        "aws", "docker", "java", "python"
    ]


def test_messy_resume():
    text = (
        "NodeJS, Vue 3, C++, sklearn, Python3, "
        "Google Sheets & good leadership"
    )

    result = extract_skills(text)

    assert result["canonical_skills"] == [
        "cpp",
        "google-sheets",
        "nodejs",
        "python",
        "scikit-learn",
        "vuejs",
    ]

    assert "go" not in result["canonical_skills"]


def test_invalid_input():
    with pytest.raises(TypeError):
        extract_skills(None)
